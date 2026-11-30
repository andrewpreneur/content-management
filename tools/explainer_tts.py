#!/usr/bin/env python3
"""Voice an explainer's lines with ElevenLabs as ONE continuous take, split by word timings → audio/<key>.mp3 + audio/lines.json.

  python3 tools/explainer_tts.py LINES_IN.json AUDIO_DIR [--voice ID] [--model ID] [--speed 1.0] [--stability 0.6] [--force]

LINES_IN.json = {"intro": "...", "why": "...", "s1": "...", "s1m": "...", ..., "outro": "..."}  ("<key>m" = the phone version of <key>).
Writes AUDIO_DIR/<key>.mp3 and AUDIO_DIR/lines.json = {key: {text, dur, file_dur, words: [[w, start, end], ...]}}
(the format tools/explainer_data.py reads). `dur` is the real speech end from the alignment (+0.05 s), not the file length.

Why one take (Andrew, Nov 30: "the voice ends a lot of phrases like a question"): a line voiced on its own has no context, so the
model often ends it on a rising, list-like pitch. Voicing the whole narration in one request gives every sentence its real
neighbours, so statements fall at the end. Then:
  1. Every line ends with a period (added if missing; "?" and "!" are kept).
  2. Take A = the desktop order (intro, why, s1, s2, ..., outro). Take B = the phone order (s1m instead of s1, ...), used only for
     the "m" lines. Each take is split at the middle of the pause between lines (short fades, no clicks).
  3. Listen check per line (tools/voice_qa.py pitch rule: last 300 ms vs the sentence, a rise > 15 % = flag). Up to 6 takes with
     different seeds; the take with the fewest flagged lines is the base and each flagged line is swapped for the same line from
     a take where it falls. A line still flagged is re-voiced alone with previous_text /
     next_text request stitching (up to 10 tries) and kept only if it passes. Remaining flags are printed and saved in voice.json.
Key: ELEVENLABS_API_KEY (env, or a network secret the proxy injects; a dummy works then).
Defaults (Med Spa EMR explainers, Nov 30): voice "Claire - Ultra Real & Natural" (7A85ufQZSEaTbZ5eQ4f4, female, American), model
eleven_v4 (Claire speaks ≈ 2.5 words a second, the pack's pace). NOTE: eleven_v4 ignores voice_settings (speed, stability: tested
Nov 30, identical audio) — only the seed changes a take, which is why we try several seeds. Andrew's own clone is "Andrew VoiceMail" Om3UwRqy6aVx0QxEw9Dg (use --model eleven_multilingual_v2
--speed 0.82 for it). See docs/voices.md.
"""
import argparse, base64, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

VOICE, MODEL = '7A85ufQZSEaTbZ5eQ4f4', 'eleven_v4'
SEEDS = [11, 23, 37, 51, 67, 79, 97, 113]


def words_from(al, t0=0.0, i0=0, i1=None):
    chars = al['characters'][i0:i1]; st = al['character_start_times_seconds'][i0:i1]; en = al['character_end_times_seconds'][i0:i1]
    words, cur, s0, pe = [], '', None, None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur: words.append([cur, round(s0 - t0, 3), round(pe - t0, 3)]); cur = ''
            continue
        if not cur: s0 = s
        cur += c; pe = e
    if cur: words.append([cur, round(s0 - t0, 3), round(pe - t0, 3)])
    return words


def period(text):
    t = text.strip()
    return t if re.search(r'[.!?]["”\')]*$', t) else t.rstrip(',;:') + '.'


def tts(text, o, seed=None, prev=None, nxt=None):
    body = {'text': text, 'model_id': o.model,
            'voice_settings': {'stability': o.stability, 'similarity_boost': 0.8, 'use_speaker_boost': True, 'speed': o.speed}}
    if o.model == 'eleven_multilingual_v2': body['voice_settings']['style'] = 0.15
    if seed is not None: body['seed'] = seed
    if prev and not o.model.startswith('eleven_v3'): body['previous_text'] = prev
    if nxt and not o.model.startswith('eleven_v3'): body['next_text'] = nxt
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{o.voice}/with-timestamps?output_format=mp3_44100_128',
                               data=json.dumps(body).encode(),
                               headers={'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'dummy'), 'Content-Type': 'application/json'})
    try:
        d = json.load(urllib.request.urlopen(r, timeout=300))
    except urllib.error.HTTPError as e:
        msg = e.read()[:300].decode('utf8', 'replace')
        if 'invalid_api_key' in msg or e.code == 401: sys.exit('ElevenLabs says the API key is invalid (401). Fix the key, then re-run.')
        raise RuntimeError(f'ElevenLabs {e.code}: {msg}')
    return base64.b64decode(d['audio_base64']), d['alignment']


def dur_of(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True).stdout.strip() or 0)


def cut(src, dst, a, b):
    d = b - a
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', str(src), '-t', f'{d:.3f}',
                    '-af', f'afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.06):.3f}:d=0.06', '-c:a', 'libmp3lame', '-b:a', '160k', str(dst)], check=True)


def split_take(mp3, al, keys, texts, out, wanted):
    """Cut one take into per-line clips. Returns {key: entry} for keys in `wanted`."""
    joined, spans = '', []
    for t in texts:
        if joined: joined += ' '
        spans.append((len(joined), len(joined) + len(t) - 1)); joined += t
    st, en = al['character_start_times_seconds'], al['character_end_times_seconds']
    assert ''.join(al['characters']) == joined, 'alignment text differs from the request'
    fd = dur_of(mp3); res = {}
    for i, (k, (a, b)) in enumerate(zip(keys, spans)):
        s_start, s_end = st[a], en[b]
        lo = 0.0 if i == 0 else (en[spans[i - 1][1]] + s_start) / 2
        hi = fd if i == len(keys) - 1 else (s_end + st[spans[i + 1][0]]) / 2
        c0 = max(lo, s_start - 0.06); c1 = min(hi, s_end + 0.30)
        if k not in wanted: continue
        cut(mp3, out / f'{k}.mp3', c0, c1)
        res[k] = {'text': texts[i], 'dur': round(s_end - c0 + 0.05, 3), 'file_dur': round(dur_of(out / f'{k}.mp3'), 3),
                  'words': words_from(al, c0, a, b + 1)}
    return res


def line_flags(out, entry, key):
    import voice_qa as q
    r = q.pitch_check(out / f'{key}.mp3', q.sentences_from_words(entry['words']))
    # Stricter than the final video check: music under the voice shifts the reading a little, so a line that is only just
    # passing here (tail up > 10 % or the last word landing > 25 % up) can fail the listen check later. Treat it as rising.
    return [s for s in r['sentences'] if not s['ok'] or (s['rise'] or 0) > 0.10 or (s.get('land') or 0) > 0.25]


def voice_take(keys, texts, wanted, out, o, tag):
    """Voice up to o.takes full takes (different seeds). The take with the fewest rising lines is the base; each of its rising
    lines is swapped for the same line from another take where it falls (same voice, model and context, so it matches)."""
    takes = []
    for n, seed in enumerate(SEEDS[:o.takes]):
        tmp = Path(tempfile.mkdtemp()); audio, al = tts(' '.join(texts), o, seed=seed); (tmp / 'take.mp3').write_bytes(audio)
        res = split_take(tmp / 'take.mp3', al, keys, texts, tmp, wanted)
        bad = [k for k, v in res.items() if line_flags(tmp, v, k)]
        print(f'  take {tag}#{n + 1} (seed {seed}): {len(res)} lines, rising endings in: {bad or "none"}')
        takes.append((tmp, res, bad))
        if not bad: break
        if n >= 1 and all(any(k not in t[2] for t in takes) for k in wanted): break   # every line has a falling version
    base = min(takes, key=lambda t: len(t[2]))
    pick, bad = {}, []
    for k in wanted:
        src = base if k not in base[2] else next((t for t in takes if k not in t[2]), base)
        if src is not base: print(f'  {k}: using take seed {SEEDS[takes.index(src)]} (falls there)')
        if k in src[2]: bad.append(k)
        (out / f'{k}.mp3').write_bytes((src[0] / f'{k}.mp3').read_bytes()); pick[k] = src[1][k]
    return pick, bad


def fix_line(k, i, keys, texts, out, o):
    prev = ' '.join(texts[max(0, i - 2):i]) or None; nxt = ' '.join(texts[i + 1:i + 2]) or None
    for seed in (101, 202, 303, 404, 505, 606, 707, 808, 909, 1001):
        audio, al = tts(texts[i], o, seed=seed, prev=prev, nxt=nxt)
        tmp = Path(tempfile.mkdtemp()) / 'l.mp3'; tmp.write_bytes(audio)
        e = split_take(tmp, al, [k], [texts[i]], out, {k})[k]
        if not line_flags(out, e, k):
            print(f'  {k}: re-voiced with stitching (seed {seed}), ending now falls'); return e
    return None


def main():
    a = argparse.ArgumentParser()
    a.add_argument('lines'); a.add_argument('out')
    a.add_argument('--voice', default=VOICE); a.add_argument('--model', default=MODEL)
    a.add_argument('--speed', type=float, default=1.0); a.add_argument('--stability', type=float, default=0.85)
    a.add_argument('--takes', type=int, default=6); a.add_argument('--force', action='store_true')
    o = a.parse_args()
    src = {k: period(v) for k, v in json.loads(Path(o.lines).read_text()).items()}
    out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
    lj = out / 'lines.json'; have = json.loads(lj.read_text()) if lj.exists() else {}
    vj = out / 'voice.json'; meta = json.loads(vj.read_text()) if vj.exists() else {}
    sig = {'voice': o.voice, 'model': o.model, 'speed': o.speed, 'stability': o.stability}
    if (not o.force and meta.get('voice') == sig and all(k in have and have[k]['text'] == t and (out / f'{k}.mp3').exists() for k, t in src.items())):
        print('all lines already voiced with this voice; --force to redo'); return
    desk = [k for k in src if not (k.endswith('m') and k[:-1] in src)]
    phone = [k + 'm' if k + 'm' in src else k for k in desk]
    res, bad = voice_take(desk, [src[k] for k in desk], set(desk), out, o, 'desktop')
    if phone != desk:
        pm = {k for k in phone if k not in desk}
        r2, b2 = voice_take(phone, [src[k] for k in phone], pm, out, o, 'phone'); res.update(r2); bad += b2
    for k in list(bad):
        order = phone if k in phone and k not in desk else desk
        e = fix_line(k, order.index(k), order, [src[x] for x in order], out, o)
        if e: res[k] = e; bad.remove(k)
    lines = {k: res[k] for k in src}
    for k, v in lines.items(): print(f'{k:6s} {v["dur"]:5.2f}s  {v["text"]}')
    if bad: print('STILL RISING (listen to these):', bad)
    lj.write_text(json.dumps(lines, indent=1))
    vj.write_text(json.dumps({'voice': sig, 'still_rising': bad}, indent=1))
    print('wrote', lj, f'({sum(v["dur"] for v in lines.values()):.1f} s of speech)')


if __name__ == '__main__':
    main()
