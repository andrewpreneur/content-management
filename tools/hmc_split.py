#!/usr/bin/env python3
"""Hook / meat / CTA for talking-head reels: mark the parts, then mix parts from different clips into new reels.

Split (one clip):
  python3 tools/hmc_split.py split CLIP.mp4 [--transcript transcript.json] [--out split.json] [--hook-max 6]
  → {clip, duration, sentences:[{i,start,end,text}], hook:{start,end,text}, meat:{...}, cta:{...}|null, cuts:[...]}
  hook = the opening line (first sentence; the next one is added while the hook is under 1.5 s). cta = the closing ask
  (last 1-2 sentences in the final ~12 s that ask for something: comment, follow, link, DM, save, share, subscribe...),
  else null. meat = everything between. Cut points sit in the quietest 10 ms inside the gap between two sentences.

Mix (new reels from parts of several clips):
  python3 tools/hmc_split.py mix OUT_DIR --hook A.mp4 --meat B.mp4 [--cta C.mp4] [--transcripts a.json,b.json,c.json] [--name NAME]
  python3 tools/hmc_split.py mix OUT_DIR --all A.mp4 B.mp4 C.mp4 ...   # every hook_i + meat_j (i != j), CTA = clip j's own
  Each part is cut at sentence boundaries, scaled to the first clip's size/fps, brought to the SAME loudness with one linear gain
  each (-14 LUFS, or lower if a part's peaks stop it at -1 dBTP; voice never compressed), 5 ms fades at every join, concatenated. Writes <name>.mp4 + <name>.transcript.json (words
  retimed, so tools/reel_variants.py can caption the mix without a new transcription) and OUT_DIR/mixes.json:
  [{id, file, transcript, attrs:{hookFrom, meatFrom, ctaFrom}, parts:[{part, clip, start, end}], duration}]
Transcripts are tools/transcribe.py JSON; made automatically (next to OUT_DIR / the clip) when not given.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
CTA_RX = re.compile(r"\b(comment|follow|subscribe|link in|link below|in (the|my) bio|dm me|send me|message me|type|save (this|it)|"
                    r"share (this|it)|check out|click|download|grab|join|sign up|book a|go to|head to|tap)\b", re.I)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'{cmd[0]}: {r.stderr[-1200:]}')
    return r


def probe(src):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', src]).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video'); n, d = v['r_frame_rate'].split('/')
    return dict(width=int(v['width']), height=int(v['height']), fps=float(n) / float(d), duration=float(j['format']['duration']))


def transcript_for(clip, given=None, cache_dir=None):
    if given: return json.loads(Path(given).read_text())
    d = Path(cache_dir or Path(clip).parent) / f'_t_{Path(clip).stem}'
    if not (d / 'transcript.json').exists():
        run([sys.executable, str(TOOLS / 'transcribe.py'), clip, str(d)])
    return json.loads((d / 'transcript.json').read_text())


def words_of(tj):
    return [{'w': w['w'].strip(), 's': float(w['s']), 'e': float(w['e']), 'seg': i}
            for i, s in enumerate(tj['segments']) for w in (s.get('words') or []) if w['w'].strip()]


def _break_long(sent, max_len):
    """Whisper often drops full stops in fast talk. A 'sentence' longer than max_len seconds is split at its best break:
    the longest pause between words, helped by a transcript segment edge, a comma, or a next word like and/so/but."""
    if sent[-1]['e'] - sent[0]['s'] <= max_len or len(sent) < 6:
        return [sent]
    best, bk = -1.0, None
    for k in range(2, len(sent) - 2):
        a, b = sent[k - 1], sent[k]
        sc = (b['s'] - a['e']) + 0.25 * (a.get('seg') != b.get('seg')) + 0.15 * bool(re.search(r'[,;:]$', a['w'])) \
            + 0.1 * bool(re.match(r'(and|so|but|because|now|then)$', b['w'].lower()))
        if sc > best: best, bk = sc, k
    if bk is None or best < 0.08:
        return [sent]
    return _break_long(sent[:bk], max_len) + _break_long(sent[bk:], max_len)


def sentence_list(words, max_len=7.0):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?]["”]?$', w['w']): out.append(cur); cur = []
    if cur: out.append(cur)
    return [p for s in out for p in _break_long(s, max_len)]


def quiet_point(pcm, sr, a, b):
    """Quietest 10 ms window between a and b (seconds) → its centre. Falls back to the middle of the gap."""
    i0, i1 = int(a * sr), int(b * sr); w = sr // 100
    if i1 - i0 < 2 * w: return round((a + b) / 2, 3)
    seg = pcm[i0:i1]; n = len(seg) // w
    e = (seg[:n * w].reshape(n, w) ** 2).mean(1); k = int(np.argmin(e))
    return round(a + (k + 0.5) * w / sr, 3)


def split(clip, tj, hook_max=6.0):
    info = probe(clip); dur = info['duration']
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                                       capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    ss = sentence_list(words_of(tj))
    if not ss: raise SystemExit(f'{clip}: no words in transcript')
    cuts = [quiet_point(pcm, 16000, a[-1]['e'], b[0]['s']) if b[0]['s'] > a[-1]['e'] else round(a[-1]['e'], 3)
            for a, b in zip(ss, ss[1:])]
    bounds = [0.0] + cuts + [round(dur, 3)]
    sents = [dict(i=i, start=bounds[i], end=bounds[i + 1], text=' '.join(w['w'] for w in s)) for i, s in enumerate(ss)]
    h = 1
    while h < len(sents) - 1 and sents[h - 1]['end'] - sents[0]['start'] < 1.5 and sents[h]['end'] <= hook_max + 2:
        h += 1
    c = len(sents)
    for k in range(len(sents) - 1, max(h, len(sents) - 2) - 1, -1):   # last 1-2 sentences, inside the last ~12 s
        if CTA_RX.search(sents[k]['text']) and dur - sents[k]['start'] <= 12: c = k
    def part(a, b):
        if a >= b: return None
        return dict(start=sents[a]['start'], end=sents[b - 1]['end'], text=' '.join(s['text'] for s in sents[a:b]), sentences=[a, b - 1])
    return dict(clip=str(clip), duration=round(dur, 3), sentences=sents, cuts=cuts,
                hook=part(0, h), meat=part(h, c), cta=part(c, len(sents)))


def loud(path):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    t = o[o.rfind('Summary:'):]
    g = lambda k: (lambda m: float(m.group(1)) if m and m.group(1) != '-inf' else None)(re.search(rf'^\s*{k}:\s*(-?[\d.]+|-inf)', t, re.M))
    return g('I'), g('Peak')


def mix(out_dir, name, parts, info, words_by_clip):
    """parts = [(label, clip, start, end)] in order. One encode; each part gets its own linear gain to -14 LUFS."""
    out_dir.mkdir(parents=True, exist_ok=True)
    W, H, fps = info['width'], info['height'], info['fps']
    # loudness match: every part to the same LUFS = -14, or lower if one part's peaks stop it (one linear gain each)
    meas = []
    for k, (lab, clip, a, b) in enumerate(parts):
        tmp = out_dir / f'_m{k}.wav'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', clip, '-vn', '-ac', '2', '-ar', '48000', str(tmp)])
        meas.append(loud(tmp)); tmp.unlink()
    target = min([-14.0] + [I + (-1 - tp) for I, tp in meas if I is not None and tp is not None])
    ins, fc, labels, words, t = [], [], [], [], 0.0
    for k, (lab, clip, a, b) in enumerate(parts):
        I = meas[k][0]; g = target - I if I is not None else 0
        d = b - a
        ins += ['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', clip]
        fc.append(f'[{k}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},setsar=1,setpts=PTS-STARTPTS[v{k}]')
        fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,volume={g:.2f}dB,'
                  f'afade=t=in:d=0.005,afade=t=out:st={max(0, d - 0.005):.3f}:d=0.005[a{k}]')
        labels.append(f'[v{k}][a{k}]')
        for w in words_by_clip[clip]:
            if w['s'] >= a - 0.02 and w['e'] <= b + 0.05:
                words.append({'w': w['w'], 's': round(t + w['s'] - a, 3), 'e': round(t + min(w['e'], b) - a, 3)})
        t += d
    fc.append(''.join(labels) + f'concat=n={len(parts)}:v=1:a=1[v][a]')
    f = out_dir / f'{name}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
         '-movflags', '+faststart', str(f)])
    tj = dict(source=str(f), language='en', segments=[dict(start=words[0]['s'] if words else 0, end=round(t, 3),
              text=' '.join(w['w'] for w in words), words=words)])
    (out_dir / f'{name}.transcript.json').write_text(json.dumps(tj, indent=1))
    return f, round(t, 3), round(target, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('split'); s.add_argument('clip'); s.add_argument('--transcript'); s.add_argument('--out'); s.add_argument('--hook-max', type=float, default=6.0)
    m = sub.add_parser('mix'); m.add_argument('out')
    m.add_argument('--hook'); m.add_argument('--meat'); m.add_argument('--cta'); m.add_argument('--all', nargs='+')
    m.add_argument('--transcripts', help='comma list, same order as the clips (hook,meat,cta or --all order)'); m.add_argument('--name')
    a = ap.parse_args()

    if a.cmd == 'split':
        r = split(a.clip, transcript_for(a.clip, a.transcript))
        txt = json.dumps(r, indent=1)
        if a.out: Path(a.out).write_text(txt)
        print(json.dumps({k: r[k] for k in ('hook', 'meat', 'cta')}, indent=1))
        return

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    clips = a.all or [c for c in (a.hook, a.meat, a.cta) if c]
    if not a.all and not (a.hook and a.meat): sys.exit('mix needs --hook and --meat (or --all)')
    tl = a.transcripts.split(',') if a.transcripts else [None] * len(clips)
    uniq, splits, wbc = {}, {}, {}
    for c, t in zip(clips, tl):
        if c in uniq: continue
        uniq[c] = transcript_for(c, t, out); splits[c] = split(c, uniq[c]); wbc[c] = words_of(uniq[c])
    info = probe(clips[0])
    stem = lambda c: re.sub(r'[^\w\-]+', '_', Path(c).stem)[:40]
    plans = []
    if a.all:
        for i, hc in enumerate(a.all):
            for j, mc in enumerate(a.all):
                if i != j: plans.append((hc, mc, mc if splits[mc]['cta'] else None))
    else:
        plans.append((a.hook, a.meat, a.cta))
    man = []
    for k, (hc, mc, cc) in enumerate(plans):
        parts = [('hook', hc, splits[hc]['hook']['start'], splits[hc]['hook']['end'])]
        meat = splits[mc]['meat'] or splits[mc]['hook']
        parts.append(('meat', mc, meat['start'], meat['end']))
        if cc:
            if not splits[cc]['cta']: print(f'note: {cc} has no CTA, mix has none', file=sys.stderr); cc = None
            else: parts.append(('cta', cc, splits[cc]['cta']['start'], splits[cc]['cta']['end']))
        name = a.name if (a.name and len(plans) == 1) else f'mix_h-{stem(hc)}__m-{stem(mc)}' + (f'__c-{stem(cc)}' if cc else '')
        f, dur, lufs = mix(out, name, parts, info, wbc)
        man.append(dict(id=name, file=f.name, transcript=f'{name}.transcript.json',
                        attrs=dict(hookFrom=Path(hc).name, meatFrom=Path(mc).name, ctaFrom=Path(cc).name if cc else None),
                        parts=[dict(part=p, clip=Path(c).name, start=s_, end=e_) for p, c, s_, e_ in parts], duration=dur, partLufs=lufs))
        print(f'{name}: {dur} s')
    (out / 'mixes.json').write_text(json.dumps(dict(splits={Path(c).name: {k: splits[c][k] for k in ('hook', 'meat', 'cta')} for c in splits},
                                                    mixes=man), indent=1))
    print(f'{len(man)} mixes → {out}/mixes.json')


if __name__ == '__main__':
    main()
