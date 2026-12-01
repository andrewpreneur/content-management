#!/usr/bin/env python3
"""Variant testing for short-form talking-head reels (Andrew, Nov 30): one finished reel → ~14 versions, so the platform can
learn per account what works (captions, hook text, hook colour, punch-in, music).

  python3 tools/reel_variants.py REEL.mp4 OUT_DIR [--transcript transcript.json] [--hook "Line 1" --hook "Line 2" --hook "Line 3"]
      [--base NAME] [--music track.mp3 | --mixkit 634] [--no-music] [--only plain,cap,...] [--sheet] [--check] [--drive-id ID]

Input: a FINISHED vertical reel with NO burned-in captions or text (the clean cut, e.g. `reel.py --clean`). Its voice is
never denoised or compressed; every file is brought to -14 LUFS (one gain; a transparent peak limiter only when a few peaks would stop it, true peak under -1 dBTP).
Transcript = tools/transcribe.py JSON (segments[].words[] {w, s, e}); made automatically when not given.
Hooks: on-screen text, <= 8 words, no em dashes. Pass them (the job writes them in Andrew's voice); if missing they are cut
from the transcript's opening sentences and variants.json says "hookSource": "auto".

Variants (each also as "+music": a quiet bed, ducked under the voice):
  plain      no captions, no text                         cap        house captions (tools/house_captions.py, white, no box)
  cap_hookW  captions + hook 1 in WHITE (top, first ~3 s) cap_hookB  captions + hook 1 BLACK text on a white rounded card
  cap_hook2  captions + hook 2 (white)                     cap_hook3  captions + hook 3 (white)
  cap_zoom   captions + 1.2x punch-in held on the face (OpenCV face detector; centre if no face)
Writes OUT_DIR/<base>__<id>.mp4, <base>__<id>+music.mp4 and variants.json:
  {base, source:{...}, hooks, hookSource, hookSeconds, music:{...}|null, loudness:{target, truePeakMax},
   variants:[{id, file, attrs:{captions, hook, hookColor, zoom, music}, hookText, lufs, truePeak, gainDb, renderSeconds, styleCheck?, driveId?}]}
  renderSeconds = encode time of the picture (the +music twin shares it; its own remux takes < 1 s).
--sheet writes contact.jpg (first 3 s of every picture variant); --check runs tools/style_check.py on each (vs plain).
--upload "<folder>" sends every file to Drive as soon as it is made (tools/drive_upload.py) and adds `driveId`; the local mp4
is then deleted unless --keep (a cloud container's disk stays small).
Each picture is encoded once (h264 crf 20, input size and fps); the +music file reuses that picture (stream copy).
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
FONTS = TOOLS / 'fonts'
sys.path.insert(0, str(TOOLS))
from house_captions import captions_ass, words_to_phrases, ass_time  # noqa: E402

TARGET_LUFS, TP_MAX = -14.0, -1.0
DEFAULT_MIXKIT = 634   # "Your Breath" (Eugenio Mininni), corporate/positive, Mixkit Stock Music Free License (MUSIC.md)
PICTURES = [  # id, captions, hook, hookColor, zoom
    ('plain', False, None, None, 1),
    ('cap', True, None, None, 1),
    ('cap_hookW', True, 1, 'white', 1),
    ('cap_hookB', True, 1, 'black', 1),
    ('cap_hook2', True, 2, 'white', 1),
    ('cap_hook3', True, 3, 'white', 1),
    ('cap_zoom', True, None, None, 1.2),
]


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-1500:]}")
    return r


def probe(src):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', src]).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    n, d = v['r_frame_rate'].split('/')
    return dict(width=int(v['width']), height=int(v['height']), fps=round(float(n) / float(d), 3),
                duration=float(j['format']['duration']), audio=bool(a))


def loudness(src):
    """Integrated LUFS and true peak (dBTP) of a file, measured by ffmpeg ebur128."""
    o = subprocess.run(['ffmpeg', '-nostats', '-i', str(src), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    tail = o[o.rfind('Summary:'):]
    def grab(k):
        m = re.search(rf'^\s*{k}:\s*(-?[\d.]+|-inf)', tail, re.M)
        return float(m.group(1)) if m and m.group(1) != '-inf' else None
    return grab('I'), grab('Peak')


def linear_gain(lufs, tp):
    """One gain for the whole file: reach -14 LUFS unless that would push the true peak past -1 dBTP (never a limiter)."""
    g = TARGET_LUFS - lufs
    return round(min(g, TP_MAX - 0.4 - tp) if tp is not None else g, 2)   # 0.4 dB spare: AAC encoding adds a little peak


# ---------- words, hooks
def load_words(tj):
    words = []
    for i, s in enumerate(tj['segments']):
        for w in s.get('words') or []:
            if w['w'].strip():
                words.append({'w': w['w'].strip(), 't0': float(w['s']), 't1': float(w['e']), 'seg': i})
    return words


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?]["”]?$', w['w']):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def clean_hook(t, n=8):
    t = t.replace('—', ', ').replace('–', ', ').replace(' - ', ', ')
    t = re.sub(r'\s+', ' ', re.sub(r'^(and|so|but|like|um|uh|yeah|okay|well),?\s+', '', t.strip(), flags=re.I))
    w = t.split()
    if len(w) > n: t = ' '.join(w[:n])
    t = t.rstrip(',;:')
    return t[:1].upper() + t[1:]


def auto_hooks(words):
    """Fallback only: the job should write the three hooks. Takes the opening sentences, trimmed to <= 8 words."""
    units, cur = [], []      # sentences, also broken at pauses >= 0.3 s and at transcript segment edges (Whisper drops full stops in fast talk)
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]['t0'] - w['t1'] if i + 1 < len(words) else 9
        new_seg = i + 1 < len(words) and words[i + 1].get('seg') != w.get('seg')
        if re.search(r'[.!?]["”]?$', w['w']) or gap >= 0.3 or new_seg: units.append(' '.join(x['w'] for x in cur)); cur = []
    cands = []
    for u in units[:10]:
        h = clean_hook(u)
        if len(h.split()) >= 3 and h not in cands: cands.append(h)
    cands = cands or [clean_hook(' '.join(w['w'] for w in words[:8]))]
    while len(cands) < 3: cands.append(cands[-1])
    return cands[:3]


def hook_seconds(words):
    """~3 s, or until the first sentence ends (kept between 2.5 and 4.5 s)."""
    ss = sentences(words)
    end = ss[0][-1]['t1'] if ss else 3.0
    return round(min(4.5, max(2.5, end + 0.15 if end <= 4.5 else 3.0)), 2)


# ---------- face
YUNET_URL = 'https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx'


def _detector(w, h):
    """OpenCV YuNet face detector (model downloaded once to ~/.cache/reel_variants, 230 KB); Haar cascade on OpenCV 4
    builds that have it; else None (the zoom then holds the centre)."""
    import cv2
    m = Path.home() / '.cache/reel_variants/yunet.onnx'
    try:
        if not m.exists() or m.stat().st_size < 100000:
            m.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve(YUNET_URL, m)
        d = cv2.FaceDetectorYN.create(str(m), '', (w, h), 0.7)
        def yunet(g):
            r = d.detect(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR))[1]
            return [] if r is None else [tuple(int(v) for v in x[:4]) for x in r]
        return yunet
    except Exception as e:
        print('face detector (YuNet) unavailable:', str(e)[:120], file=sys.stderr)
    if hasattr(cv2, 'CascadeClassifier'):
        c = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        return lambda g: list(c.detectMultiScale(g, 1.1, 5, minSize=(int(w * 0.08), int(w * 0.08))))
    return None


def face_box(src, info, every=0.5):
    """Median box of the biggest face over frames every `every` s, in source pixels; None if no detector or no face."""
    try:
        import cv2  # noqa: F401
    except ImportError:
        return None
    W, H = info['width'], info['height']; s = 640 / H; w, h = int(W * s) // 2 * 2, int(H * s) // 2 * 2
    det = _detector(w, h)
    if not det: return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={1 / every},scale={w}:{h},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    boxes = []
    for i in range(len(raw) // (w * h)):
        g = np.frombuffer(raw[i * w * h:(i + 1) * w * h], np.uint8).reshape(h, w)
        f = det(g)
        if len(f):
            x, y, fw, fh = max(f, key=lambda b: b[2] * b[3])
            boxes.append([x / s, y / s, (x + fw) / s, (y + fh) / s])
    if len(boxes) < 3:
        return None
    b = np.median(np.array(boxes), axis=0)
    return dict(box=[round(float(v)) for v in b], frames=len(boxes))


def zoom_crop(info, face, z=1.2):
    """Crop rect for a z punch-in: face centred left/right, face at ~1/3 height (head room kept), clamped to the frame."""
    W, H = info['width'], info['height']; cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    if face:
        x0, y0, x1, y1 = face['box']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rel = min(0.42, max(0.25, cy / H))       # keep the face roughly where it was
        X, Y = cx - cw / 2, cy - rel * ch
    else:
        X, Y = (W - cw) / 2, (H - ch) / 2
    X = int(min(max(0, X), W - cw)) // 2 * 2; Y = int(min(max(0, Y), H - ch)) // 2 * 2
    return cw, ch, X, Y


# ---------- hook card (PNG overlay)
def hook_png(path, text, color, info, face):
    """White: Inter Display Bold, soft shadow, straight on the video (house look). Black: same font/size/place, ink text on
    a white rounded card (the one allowed box, top of frame). Sits in the top third, above the face when we know where it is."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = info['width'], info['height']
    size = round(W * 0.078); maxw = W * 0.80
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    words = text.split()
    while True:   # one line if it fits, else the most even 2-line split (no orphans); shrink until the longer line fits
        f = ImageFont.truetype(str(FONTS / 'InterDisplay-Bold.ttf'), size)
        if d.textlength(text, font=f) <= maxw or len(words) == 1:
            lines = [text]
        else:
            width = lambda k: max(d.textlength(' '.join(words[:k]), font=f), d.textlength(' '.join(words[k:]), font=f))
            k = min(range(1, len(words)), key=width)
            at_comma = [j for j in range(1, len(words)) if re.search(r'[,;:]$', words[j - 1]) and width(j) <= maxw]
            if at_comma: k = min(at_comma, key=width)      # break after a comma when it fits: reads as two thoughts
            lines = [' '.join(words[:k]), ' '.join(words[k:])]
        if max(d.textlength(l, font=f) for l in lines) <= maxw or size <= W * 0.05: break
        size -= 4
    asc, desc = f.getmetrics(); lh = round((asc + desc) * 1.02)
    tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    pad_x, pad_y = round(size * 0.55), round(size * 0.32)
    top = round(H * 0.11)                                  # under the platform's top bar
    if face:                                               # keep the block above the head if there is room
        head_top = face['box'][1] - (face['box'][3] - face['box'][1]) * 0.45
        top = int(max(H * 0.08, min(top, head_top - th - 2 * pad_y - H * 0.015)))
    y0 = top + pad_y
    if color == 'black':
        bw, bh = tw + 2 * pad_x, th + 2 * pad_y; bx = (W - bw) / 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([bx, top + 6, bx + bw, top + 6 + bh], radius=round(size * 0.45), fill=(0, 0, 0, 70))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([bx, top, bx + bw, top + bh], radius=round(size * 0.45), fill=(255, 255, 255, 255))
        for i, l in enumerate(lines):
            d.text(((W - d.textlength(l, font=f)) / 2, y0 + i * lh - round(desc * 0.2)), l, font=f, fill=(14, 14, 16, 255))
    else:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for i, l in enumerate(lines):
            sd.text(((W - d.textlength(l, font=f)) / 2, y0 + i * lh + 4), l, font=f, fill=(0, 0, 0, 170),
                    stroke_width=max(2, size // 16), stroke_fill=(0, 0, 0, 170))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(6, size // 9))))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            d.text(((W - d.textlength(l, font=f)) / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255),
                   stroke_width=max(1, size // 40), stroke_fill=(0, 0, 0, 90))
    im.save(path)


# ---------- render
def render_picture(src, out, info, *, ass=None, png=None, hook_s=3.0, crop=None):
    """Picture variant with the source audio stream copied (voice untouched; gain is applied in the audio pass)."""
    W, H = info['width'], info['height']
    chain = '[0:v]'
    f = []
    if crop:
        cw, ch, X, Y = crop
        f.append(f'[0:v]crop={cw}:{ch}:{X}:{Y},scale={W}:{H}:flags=lanczos,setsar=1[z]'); chain = '[z]'
    if ass:
        f.append(f"{chain}ass={ass}:fontsdir={FONTS}[c]"); chain = '[c]'
    ins = ['-i', src]
    if png:
        ins += ['-loop', '1', '-t', f'{hook_s + 0.1:.2f}', '-i', png]
        f.append(f"[1:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={hook_s - 0.25:.2f}:d=0.25:alpha=1[h]")
        f.append(f"{chain}[h]overlay=0:0:eof_action=pass:enable='lt(t,{hook_s:.2f})'[o]"); chain = '[o]'
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins]
    if f:
        cmd += ['-filter_complex', ';'.join(f), '-map', chain]
    else:
        cmd += ['-map', '0:v']
    cmd += ['-map', '0:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
            '-r', str(info['fps']), '-c:a', 'copy', '-movflags', '+faststart', str(out)]
    run(cmd)


def _pcm(path, dur=None, loop=False):
    cmd = ['ffmpeg', '-v', 'error'] + (['-stream_loop', '-1'] if loop else []) + ['-i', str(path)]
    cmd += (['-t', f'{dur:.3f}'] if dur else []) + ['-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def _write_wav(path, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', str(path)],
                   input=x.astype(np.float32).tobytes(), check=True)


def make_audio(src, out_m4a, info, music=None, music_db=-12.0, duck_db=6.0, words=None):
    """Voice (the reel's own audio, untouched) [+ music bed] → one linear gain to -14 LUFS (capped at -1 dBTP) → AAC.
    Music: the part of the track we use is set to music_db LU under the voice, then dips a further duck_db while words
    are spoken (envelope from the transcript's word timings, 150 ms ramps). Only the music is shaped; the voice is not."""
    dur = info['duration']; tmp = str(out_m4a) + '.wav'
    if music:
        sr = 48000; v = _pcm(src); n = len(v)
        if n / sr < dur - 0.25:   # Dec 2026: a short voice file once cut her last line on every music version
            raise SystemExit(f'voice is {n / sr:.2f}s but the video is {dur:.2f}s: refusing a soundtrack that ends early')
        m = _pcm(music, dur + 0.1, loop=True)[:n]
        if len(m) < n: m = np.vstack([m, np.zeros((n - len(m), 2), np.float32)])
        _write_wav(tmp, m); mI, _ = loudness(tmp); vI, _ = loudness(src)
        g = 10 ** (((vI - mI) + music_db) / 20) if (vI is not None and mI is not None) else 10 ** (-24 / 20)
        env = np.ones(n, np.float32)
        lo = 10 ** (-duck_db / 20); r = int(0.15 * sr)
        for w in (words or []):
            env[max(0, int((w['t0'] - 0.08) * sr)):min(n, int((w['t1'] + 0.12) * sr))] = lo
        if words:   # smooth the steps into ramps
            env = np.convolve(env, np.ones(r, np.float32) / r, mode='same')
        fi, fo = int(0.4 * sr), int(1.5 * sr)
        env[:fi] *= np.linspace(0, 1, fi); env[-fo:] *= np.linspace(1, 0, fo)
        _write_wav(tmp, v + m * (g * env)[:, None])
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_f32le', tmp])
    I, tp = loudness(tmp); g = linear_gain(I, tp)
    af = f'volume={g}dB'; limited = False
    if I is not None and abs((I + g) - TARGET_LUFS) > 0.5:
        # Dec 1 (Andrew: every edit came out at -19): a few loud peaks stopped the linear gain short. Bring the whole voice up to
        # -14 and catch only those peaks with a fast, transparent true-peak limiter (5 ms attack, 50 ms release, -2 dBFS so true peak stays under -1).
        g = round(TARGET_LUFS - I, 2); limited = True
        af = f'volume={g}dB,alimiter=limit={10 ** (-2.0 / 20):.4f}:attack=5:release=50:level=disabled'
    lim = f'alimiter=limit={10 ** (-2.0 / 20):.4f}:attack=5:release=50:level=disabled'
    for _ in range(3 if limited else 1):   # the limiter costs a little loudness: measure and make up the rest (≤ 3 passes)
        run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', '48000', '-c:a', 'pcm_f32le', tmp + '.l.wav'])
        fI, fTP = loudness(tmp + '.l.wav')
        if not limited or fI is None or abs(fI - TARGET_LUFS) <= 0.5: break
        g = round(g + (TARGET_LUFS - fI), 2); af = f'volume={g}dB,{lim}'
    run(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '.l.wav', '-c:a', 'aac', '-b:a', '192k', str(out_m4a)])
    os.remove(tmp); os.remove(tmp + '.l.wav')
    fI, fTP = loudness(out_m4a)
    return dict(gainDb=g, limiter=limited, lufs=fI, truePeak=fTP, reached=fI is not None and abs(fI - TARGET_LUFS) <= 0.7)


def mux(picture, audio, out):
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(picture), '-i', str(audio), '-map', '0:v', '-map', '1:a', '-c', 'copy',
         '-shortest', '-movflags', '+faststart', str(out)])


SHEET_W, SHEET_T = 240, (0.4, 1.4, 2.6)


def sheet_frames(path, info):
    """Frames at SHEET_T seconds (the first ~3 s, where hooks live), small, for the contact sheet."""
    tw = SHEET_W; th = round(tw * info['height'] / info['width']); out = []
    for t in SHEET_T:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(path), '-frames:v', '1', '-vf', f'scale={tw}:{th}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        out.append(raw if len(raw) == tw * th * 3 else None)
    return out


def contact_sheet(rows, out, info):
    """rows = [(label, frames)] → one labelled row per picture variant."""
    from PIL import Image, ImageDraw, ImageFont
    tw = SHEET_W; th = round(tw * info['height'] / info['width']); lab = 230
    sheet = Image.new('RGB', (lab + tw * len(SHEET_T), th * len(rows)), (245, 245, 245)); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(FONTS / 'InterDisplay-Bold.ttf'), 22)
    for r, (vid, frames) in enumerate(rows):
        d.text((14, r * th + th // 2 - 12), vid, font=f, fill=(10, 10, 10))
        for c, raw in enumerate(frames):
            if raw: sheet.paste(Image.frombytes('RGB', (tw, th), raw), (lab + c * tw, r * th))
    sheet.save(out, quality=88)


def upload(folder, path):
    """tools/drive_upload.py put (a name already there gets " (2)"); returns the Drive file id."""
    import importlib.util
    sp = importlib.util.spec_from_file_location('du', TOOLS / 'drive_upload.py'); du = importlib.util.module_from_spec(sp); sp.loader.exec_module(du)
    url = du.put(folder, str(path), unique=True)
    m = re.search(r'/d/([\w-]+)', url or '')
    return m.group(1) if m else url


def mixkit(track_id, dest):
    urllib.request.urlretrieve(f'https://assets.mixkit.co/music/{int(track_id)}/{int(track_id)}.mp3', dest)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel'); ap.add_argument('out')
    ap.add_argument('--transcript'); ap.add_argument('--hook', action='append', default=[])
    ap.add_argument('--base'); ap.add_argument('--drive-id')
    ap.add_argument('--music'); ap.add_argument('--mixkit', type=int); ap.add_argument('--no-music', action='store_true')
    ap.add_argument('--music-db', type=float, default=-12.0, help='bed level vs the voice, LU (it dips 6 dB more under words)')
    ap.add_argument('--only', help='comma list of picture ids (plain,cap,cap_hookW,cap_hookB,cap_hook2,cap_hook3,cap_zoom)')
    ap.add_argument('--sheet', action='store_true'); ap.add_argument('--check', action='store_true')
    ap.add_argument('--upload', metavar='FOLDER', help='upload each file to this Drive folder (inside _ENGINE/02-review) as it is made; adds driveId')
    ap.add_argument('--keep', action='store_true', help='with --upload: keep the local mp4s (default: delete after upload, saves disk)')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    base = a.base or re.sub(r'[^\w\- ]+', '', Path(a.reel).stem).strip()
    info = probe(a.reel)
    if not info['audio']: sys.exit('the reel has no audio stream')
    if info['height'] <= info['width']: print('warning: input is not vertical', file=sys.stderr)

    tpath = a.transcript
    if not tpath:
        tdir = out / '_transcript'
        run([sys.executable, str(TOOLS / 'transcribe.py'), a.reel, str(tdir)]); tpath = tdir / 'transcript.json'
    words = load_words(json.loads(Path(tpath).read_text()))
    if not words: sys.exit('transcript has no word timings')

    hooks = [clean_hook(h) for h in a.hook if h.strip()]
    hook_source = 'given'
    if len(hooks) < 3:
        hook_source = 'auto' if not hooks else 'given+auto'
        for h in auto_hooks(words):
            if len(hooks) >= 3: break
            if h not in hooks: hooks.append(h)
        while len(hooks) < 3: hooks.append(hooks[-1])
    for h in hooks:
        if len(h.split()) > 8: sys.exit(f'hook over 8 words: {h}')
    hs = hook_seconds(words)

    music = None
    if not a.no_music:
        if a.music: music = dict(file=a.music, source=Path(a.music).name, license=None)
        else:
            tid = a.mixkit or DEFAULT_MIXKIT
            p = mixkit(tid, str(out / f'_mixkit_{tid}.mp3'))
            music = dict(file=p, source=f'Mixkit #{tid}', license='Mixkit Stock Music Free License')

    face = face_box(a.reel, info)
    ass = out / '_captions.ass'
    ass.write_text(captions_ass(words_to_phrases(words), info['width'], info['height'], out_y_frac=0.80))
    only = set(a.only.split(',')) if a.only else None

    # audio once per kind (same audio for every picture): voice-only and voice+music
    t0 = time.time()
    aud = {False: out / '_voice.m4a'}
    gains = {False: make_audio(a.reel, aud[False], info)}
    if music:
        aud[True] = out / '_music.m4a'; gains[True] = make_audio(a.reel, aud[True], info, music['file'], a.music_db, words=words)
    audio_s = time.time() - t0

    variants, rows, plain_pic = [], [], None
    for vid, caps, hk, color, z in PICTURES:
        if only and vid not in only: continue
        t0 = time.time()
        pic = out / f'_pic_{vid}.mp4'; png = None
        if hk:
            png = out / f'_hook_{vid}.png'; hook_png(png, hooks[hk - 1], color, info, face)
        render_picture(a.reel, pic, info, ass=ass if caps else None, png=png, hook_s=hs,
                       crop=zoom_crop(info, face, z) if z != 1 else None)
        pic_s = time.time() - t0
        check = None
        if a.check and vid != 'plain' and plain_pic:
            r = subprocess.run([sys.executable, str(TOOLS / 'style_check.py'), str(pic), '--baseline', str(plain_pic),
                                '--out', str(out / f'_check_{vid}.jpg')], capture_output=True, text=True)
            try: check = json.loads(r.stdout.strip().splitlines()[-1])
            except Exception: check = {'pass': r.returncode == 0, 'raw': r.stdout[-300:]}
        if a.sheet: rows.append((vid, sheet_frames(pic, info)))
        for m in ([False, True] if music else [False]):
            t1 = time.time()
            vname = vid + ('+music' if m else ''); f = out / f'{base}__{vname}.mp4'
            mux(pic, aud[m], f)   # audio is stream-copied, so its loudness is the one measured on the audio pass
            v = dict(id=vname, file=f.name, attrs=dict(captions=caps, hook=hk, hookColor=color, zoom=z, music=m),
                     hookText=hooks[hk - 1] if hk else None, lufs=gains[m]['lufs'], truePeak=gains[m]['truePeak'],
                     gainDb=gains[m]['gainDb'], renderSeconds=round(pic_s + time.time() - t1, 1))
            if check is not None: v['styleCheck'] = check
            if a.upload:
                v['driveId'] = upload(a.upload, f)
                if not a.keep: f.unlink()
            variants.append(v)
            print(f"{vname:22s} {v['lufs']} LUFS  TP {v['truePeak']}  {v['renderSeconds']} s" + (f"  {v['driveId']}" if a.upload else ''), flush=True)
        if vid == 'plain': plain_pic = pic
        else: pic.unlink()
        if png: png.unlink(missing_ok=True)
    if plain_pic: plain_pic.unlink(missing_ok=True)
    if a.sheet:
        contact_sheet(rows, out / 'contact.jpg', info)

    man = dict(base=base, created=time.strftime('%Y-%m-%dT%H:%M:%S'),
               source=dict(file=Path(a.reel).name, driveId=a.drive_id, **{k: info[k] for k in ('width', 'height', 'fps', 'duration')},
                           transcript=str(tpath), face=face),
               hooks=hooks, hookSource=hook_source, hookSeconds=hs,
               music=dict(source=music['source'], license=music['license'], bedDb=a.music_db) if music else None,
               loudness=dict(target=TARGET_LUFS, truePeakMax=TP_MAX, method='one linear gain per file, voice never compressed',
                             reached=all(g['reached'] for g in gains.values()),
                             note=None if all(g['reached'] for g in gains.values()) else
                             'a transparent true-peak limiter catches the few peaks that would stop the gain short of -14 LUFS; every variant has the same level'),
               audioSeconds=round(audio_s, 1), variants=variants)
    (out / 'variants.json').write_text(json.dumps(man, indent=1))
    if a.upload:
        for p in ('variants.json', 'contact.jpg'):
            if (out / p).exists(): man.setdefault('files', {})[p] = upload(a.upload, out / p)
        (out / 'variants.json').write_text(json.dumps(man, indent=1))
    for p in (ass, *aud.values()): Path(p).unlink(missing_ok=True)
    if music and not a.music: Path(music['file']).unlink(missing_ok=True)
    print(f'{len(variants)} files → {out}/variants.json')


if __name__ == '__main__':
    main()
