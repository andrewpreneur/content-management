#!/usr/bin/env python3
"""Winner multiplier (Andrew, Dec 2: the "trial reel variance" play). When a reel wins (or slightly wins) as a trial, split it
into as many visibly DIFFERENT versions as possible, so Instagram doesn't tag them as the same reel, and post them as trials
again and again. The six levers (docs/sops/20-winner-multiplier.md):
  1 flip        mirror the picture (captions/hook drawn after, so text still reads)
  2 bg          change the background, the person stays real (segmentation matte → new backdrop)
  3 capColor    caption colour: white | yellow | amber | green | pink
  4 lens        lens distance: 1 (as filmed) | 1.15 | 1.3 | "cuts" (alternate close / medium on every sentence)
  5 hook        a different hook text on top (on a validated winner the hook is the cheapest thing to change)
  6 mix         any combination of the above

  python3 tools/reel_multiply.py CLEAN.mp4 OUT_DIR --spec spec.json [--transcript t.json] [--bg-image a.jpg ...] [--upload FOLDER] [--sheet]
  python3 tools/reel_multiply.py CLEAN.mp4 OUT_DIR --count 24 --hook "..." --hook "..."      # auto matrix (singles first, then mixes)

CLEAN.mp4 = the winner's clean cut: vertical, NO burned-in captions or text (reel_variants' input). spec.json =
[{id, flip, bg, capColor, lens, hook}] (hook = index into --hook, 0 = the winner's own hook, null = none). bg = "none" | a
backdrop name (studio-warm, studio-cool, night-bokeh, cream-glow, office-blur) | "img:<n>" (the n-th --bg-image, e.g. an AI
generated scene). Writes OUT_DIR/<base>__<id>.mp4 and multiply.json {variants:[{id, file, attrs, hookText, driveId?}]}.
Voice at -14 LUFS (reel_variants.make_audio). Never makes a face or a person: the human in every version is the real footage.
"""
import argparse, itertools, json, math, os, random, re, subprocess, sys, time
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from reel_variants import (probe, load_words, hook_seconds, auto_hooks, clean_hook, face_box, zoom_crop, hook_png,  # noqa: E402
                           make_audio, mux, upload, sheet_frames, contact_sheet, run, FONTS)
from house_captions import captions_ass, words_to_phrases  # noqa: E402

CAP_COLORS = {'white': 'FFFFFF', 'yellow': 'FFD43B', 'amber': 'F5A524', 'green': '7CFC9A', 'pink': 'FF8FD8'}
BACKDROPS = ['studio-warm', 'studio-cool', 'night-bokeh', 'cream-glow', 'office-blur']
LENSES = [1, 1.15, 1.3, 'cuts']


def hex_ass(h):
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


# ---------------------------------------------------------------- matrix
def matrix(count, hooks=1, images=0, seed=7, allow_bg=False):
    """Singles first (each lever alone, the most different values first), then pairs, then mixes of 3-4, all unique, ≤ count."""
    # Dec 7 (Andrew): never swap the background by default (the person points at real things in the room) and keep
    # zoom ≤ 1.15x so nothing pointed at is cropped out. --allow-bg turns backgrounds back on for a deliberate test.
    bgs = (BACKDROPS[:3] + [f'img:{i}' for i in range(images)]) if allow_bg else []
    levers = {
        'flip': [True],
        'capColor': ['yellow', 'amber', 'green', 'pink'],
        'lens': ['cuts', 1.15],
        'hook': list(range(1, hooks)),
    }
    if bgs: levers['bg'] = bgs
    base = dict(flip=False, bg='none', capColor='white', lens=1, hook=0)
    out, seen = [], set()

    def add(ch):
        v = {**base, **ch}
        k = json.dumps(v, sort_keys=True)
        if k in seen or ch == {}: return
        seen.add(k); out.append(v)
    for name, vals in levers.items():          # 1 lever at a time
        for x in vals: add({name: x})
    rnd = random.Random(seed)
    for r in (2, 3, 4):                        # mix and match
        combos = []
        for names in itertools.combinations([n for n in levers if levers[n]], r):
            for vals in itertools.product(*[levers[n] for n in names]): combos.append(dict(zip(names, vals)))
        rnd.shuffle(combos)
        for c in combos: add(c)
        if len(out) >= count: break
    out = out[:count]
    for v in out: v['id'] = vid(v)
    return out


def vid(v):
    p = []
    if v.get('flip'): p.append('flip')
    if v.get('bg', 'none') != 'none': p.append('bg-' + str(v['bg']).replace(':', ''))
    if v.get('capColor', 'white') != 'white': p.append('cap-' + v['capColor'])
    if v.get('lens', 1) != 1: p.append('lens-' + str(v['lens']).replace('.', ''))
    if v.get('hook'): p.append(f"hook{v['hook'] + 1}")
    return '_'.join(p) or 'same'


# ---------------------------------------------------------------- backdrops
def backdrop(name, W, H, images):
    from PIL import Image, ImageDraw, ImageFilter
    if name.startswith('img:'):
        im = Image.open(images[int(name[4:])]).convert('RGB')
        s = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        return np.asarray(im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    def radial(cx, cy, r): return np.clip(1 - np.hypot(xx - cx * W, yy - cy * H) / (r * H), 0, 1)[..., None]
    pal = {
        'studio-warm': ((38, 26, 18), (226, 150, 70), (0.5, 0.35, 0.75)),
        'studio-cool': ((14, 20, 34), (80, 140, 230), (0.5, 0.3, 0.8)),
        'cream-glow': ((248, 240, 228), (245, 170, 70), (0.5, 1.05, 0.9)),
        'night-bokeh': ((8, 8, 14), (40, 50, 90), (0.5, 0.4, 0.9)),
        'office-blur': ((70, 74, 80), (190, 196, 200), (0.3, 0.3, 0.9)),
    }[name]
    lo, hi, (cx, cy, r) = np.array(pal[0], np.float32), np.array(pal[1], np.float32), pal[2]
    img = lo + (hi - lo) * radial(cx, cy, r) ** 1.6
    if name in ('night-bokeh', 'office-blur'):
        rnd = random.Random(3); layer = Image.new('RGB', (W, H)); d = ImageDraw.Draw(layer)
        cols = [(255, 190, 110), (120, 170, 255), (255, 120, 160), (255, 255, 230)] if name == 'night-bokeh' else [(235, 238, 240), (200, 210, 220)]
        for _ in range(38 if name == 'night-bokeh' else 14):
            rr = rnd.randint(W // 30, W // 9); x, y = rnd.randint(0, W), rnd.randint(0, H)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rnd.choice(cols))
        b = np.asarray(layer.filter(ImageFilter.GaussianBlur(W // 60)), np.float32)
        img = np.clip(img + b * (0.55 if name == 'night-bokeh' else 0.25), 0, 255)
    return img.astype(np.float32)


class Matte:
    """Person matte per frame: MediaPipe selfie segmenter (fast), else rembg u2net_human_seg; smoothed over time, feathered."""
    def __init__(self, W, H):
        self.W, self.H, self.prev, self.kind = W, H, None, None
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
            model = Path.home() / '.cache' / 'selfie_multiclass_256x256.tflite'
            if not model.exists():
                model.parent.mkdir(parents=True, exist_ok=True)
                run(['curl', '-sSLf', '-o', str(model),
                     'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite'])
            self.mp = mp
            self.seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=str(model)), output_confidence_masks=True))
            self.kind = 'mediapipe'
        except Exception as e:
            print('mediapipe unavailable, using rembg:', e, file=sys.stderr)
            from rembg import new_session
            self.sess = new_session('u2net_human_seg'); self.kind = 'rembg'

    def __call__(self, rgb):
        import cv2
        small = cv2.resize(rgb, (self.W // 4 // 2 * 2, self.H // 4 // 2 * 2), interpolation=cv2.INTER_AREA)
        if self.kind == 'mediapipe':
            r = self.seg.segment(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(small)))
            m = 1.0 - r.confidence_masks[0].numpy_view()            # class 0 = background
        else:
            from rembg import remove
            m = remove(small, session=self.sess, only_mask=True).astype(np.float32) / 255
        m = cv2.resize(m.astype(np.float32), (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        self.prev = m if self.prev is None else self.prev * 0.35 + m * 0.65        # no flicker
        a = cv2.GaussianBlur(np.clip((self.prev - 0.35) / 0.4, 0, 1), (0, 0), 3)    # tight edge, soft feather
        return a[..., None]


def swap_background(src, out, info, bg_img):
    W, H, fps = info['width'], info['height'], info['fps']
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', str(out)], stdin=subprocess.PIPE)
    matte, n = Matte(W, H), W * H * 3
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n: break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        a = matte(f.astype(np.uint8))
        enc.stdin.write((f * a + bg_img * (1 - a)).astype(np.uint8).tobytes())
    enc.stdin.close(); dec.wait(); enc.wait()
    if enc.returncode: sys.exit('background encode failed')
    return matte.kind


# ---------------------------------------------------------------- picture
def picture(src, out, info, v, words, hooks, hs, face, images, work):
    W, H = info['width'], info['height']
    pre = src
    if v.get('bg', 'none') != 'none':                       # 1) new background on the untouched frame
        pre = work / f"_bg_{v['bg'].replace(':', '')}.mp4"
        if not pre.exists(): swap_background(src, pre, info, backdrop(v['bg'], W, H, images))
    f, chain = [], '[0:v]'
    lens = v.get('lens', 1)
    if lens == 'cuts':                                       # 2) close / medium alternating on sentence boundaries
        cw, ch, X, Y = zoom_crop(info, face, 1.28)
        ends = [0.0] + [w['t1'] for i, w in enumerate(words) if re.search(r'[.!?]$', w['w']) and i < len(words) - 1]
        close = '+'.join(f"between(t,{ends[i]:.2f},{ends[i + 1]:.2f})" for i in range(1, len(ends) - 1, 2)) or '0'
        f.append(f"[0:v]split[a][b];[b]crop={cw}:{ch}:{X}:{Y},scale={W}:{H}:flags=lanczos[z];[a][z]overlay=0:0:enable='{close}'[l]"); chain = '[l]'
    elif lens != 1:
        cw, ch, X, Y = zoom_crop(info, face, float(lens))
        f.append(f"{chain}crop={cw}:{ch}:{X}:{Y},scale={W}:{H}:flags=lanczos,setsar=1[l]"); chain = '[l]'
    if v.get('flip'):                                        # 3) mirror the picture, before any text
        f.append(f"{chain}hflip[fl]"); chain = '[fl]'
    ass = work / f"_cap_{v.get('capColor', 'white')}.ass"     # 4) captions in the chosen colour
    if not ass.exists():
        txt = captions_ass(words_to_phrases(words), W, H, out_y_frac=0.80)
        col = hex_ass(CAP_COLORS.get(v.get('capColor', 'white'), 'FFFFFF'))
        txt = re.sub(r'^(Style: Cap,[^,]+,\d+,)&H00FFFFFF,&H00FFFFFF', rf'\1{col},{col}', txt, flags=re.M)
        ass.write_text(txt)
    f.append(f"{chain}ass={ass}:fontsdir={FONTS}[c]"); chain = '[c]'
    ins = ['-i', str(pre)]
    if v.get('hook') is not None and hooks:                  # 5) hook on top
        png = work / f"_hook{v['hook']}.png"
        if not png.exists():
            ff = dict(face) if face else None
            if ff and v.get('flip'): x0, y0, x1, y1 = ff['box']; ff['box'] = (W - x1, y0, W - x0, y1)
            hook_png(png, hooks[v['hook']], 'white', info, ff)
        ins += ['-loop', '1', '-t', f'{hs + 0.1:.2f}', '-i', str(png)]
        f.append(f"[1:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={hs - 0.25:.2f}:d=0.25:alpha=1[h]")
        f.append(f"{chain}[h]overlay=0:0:eof_action=pass:enable='lt(t,{hs:.2f})'[o]"); chain = '[o]'
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', chain, '-an', '-c:v', 'libx264',
         '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(info['fps']), str(out)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel'); ap.add_argument('out')
    ap.add_argument('--spec'); ap.add_argument('--count', type=int, default=24)
    ap.add_argument('--transcript'); ap.add_argument('--hook', action='append', default=[])
    ap.add_argument('--bg-image', action='append', default=[])
    ap.add_argument('--allow-bg', action='store_true', help='allow background swaps (off by default, Dec 7)')
    ap.add_argument('--base'); ap.add_argument('--upload'); ap.add_argument('--keep', action='store_true'); ap.add_argument('--sheet', action='store_true')
    ap.add_argument('--plan-only', action='store_true', help='print the matrix and stop')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); work = out / '_work'; work.mkdir(exist_ok=True)
    hooks = [clean_hook(h) for h in a.hook if h.strip()]
    spec = json.loads(Path(a.spec).read_text()) if a.spec else matrix(a.count, max(1, len(hooks)), len(a.bg_image) if a.allow_bg else 0, allow_bg=a.allow_bg)
    for v in spec: v.setdefault('id', vid(v))
    if a.plan_only:
        print(json.dumps(spec, indent=1)); return
    info = probe(a.reel); base = a.base or re.sub(r'[^\w\- ]+', '', Path(a.reel).stem).strip()
    tpath = a.transcript
    if not tpath:
        run([sys.executable, str(TOOLS / 'transcribe.py'), a.reel, str(work / 't')]); tpath = work / 't' / 'transcript.json'
    words = load_words(json.loads(Path(tpath).read_text()))
    if not hooks: hooks = auto_hooks(words)[:3]
    hs, face = hook_seconds(words), face_box(a.reel, info)
    aud = work / '_voice.m4a'; gain = make_audio(a.reel, aud, info)
    res, rows = [], []
    for v in spec:
        t0 = time.time(); pic = work / f"_pic_{v['id']}.mp4"
        picture(a.reel, pic, info, v, words, hooks, hs, face, a.bg_image, work)
        f = out / f"{base}__{v['id']}.mp4"; mux(pic, aud, f)
        if a.sheet: rows.append((v['id'], sheet_frames(f, info)))
        pic.unlink(missing_ok=True)
        attrs = dict(captions=True, flip=bool(v.get('flip')), bg=v.get('bg', 'none'), capColor=v.get('capColor', 'white'),
                     lens=v.get('lens', 1), zoom=1.2 if v.get('lens', 1) != 1 else 1, hook=(v['hook'] + 1) if v.get('hook') is not None else None,
                     hookColor='white' if v.get('hook') is not None else None, music=False, format='multiply')
        r = dict(id=v['id'], file=f.name, attrs=attrs, hookText=hooks[v['hook']] if v.get('hook') is not None and hooks else None,
                 lufs=gain['lufs'], renderSeconds=round(time.time() - t0, 1))
        if a.upload:
            r['driveId'] = upload(a.upload, f)
            if not a.keep: f.unlink()
        res.append(r); print(f"{v['id']:34s} {r['renderSeconds']} s" + (f"  {r.get('driveId')}" if a.upload else ''), flush=True)
    if a.sheet: contact_sheet(rows, out / 'contact.jpg', info)
    for p in work.glob('_bg_*.mp4'): p.unlink()
    (out / 'multiply.json').write_text(json.dumps(dict(base=base, hooks=hooks, variants=res), indent=1))
    print(out / 'multiply.json')


if __name__ == '__main__':
    main()
