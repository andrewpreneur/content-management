#!/usr/bin/env python3
"""Listen check for narrated videos and voice clips: words, sentence endings (no question-like rise), clean ending.

  python3 tools/voice_qa.py words   FILE "expected script"         # transcribe (faster-whisper) and diff against the script
  python3 tools/voice_qa.py pitch   FILE [ALIGN.json]               # rising pitch at the end of each sentence
  python3 tools/voice_qa.py ending  FILE                            # last 3 s: no cut-off word, music fades, silence at the end
  python3 tools/voice_qa.py all     FILE "expected script" [--json OUT]
  python3 tools/voice_qa.py video   MP4 EXPLAINER_DIR h|v            # final video: words from cues + lines.json; exit 1 on fail

Rules (Andrew, Nov 30: "the voice ends phrases like a question", "the end sounds bad"):
- pitch: for each sentence, median F0 of the last 300 ms of voiced speech vs the rest of the sentence. FLAG when it is over 15 %
  higher AND the voice lands high (last 80 ms > 15 % up) AND it hasn't fallen >= 12 % from the tail's peak. A stressed last word
  that peaks then falls (a statement) passes.
- ending: the last spoken word must end at least 0.8 s before the file ends; the final 0.25 s must be near silent (< -50 dBFS RMS);
  after the last word the music must fade, not stop (no step down bigger than 18 dB between 100 ms windows while above -40 dBFS).
- words: word error rate after normalising (numbers, punctuation, case) must be <= 8 %, and the last 3 words must match.
Sentence times come from ALIGN.json (ElevenLabs alignment or our lines.json word lists) or, if not given, from the transcript.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

_WHISPER = None


def pcm(path, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32), sr


def transcribe(path):
    global _WHISPER
    if _WHISPER is None:
        from faster_whisper import WhisperModel
        _WHISPER = WhisperModel('small.en', device='cpu', compute_type='int8')
    segs, _ = _WHISPER.transcribe(pcm(path)[0], word_timestamps=True, beam_size=5, vad_filter=False)
    return [[w.word.strip(), float(w.start), float(w.end)] for s in segs for w in (s.words or [])]


NUM = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten'}


def norm(text):
    t = text.lower().replace('’', "'").replace('-', ' ').replace('—', ' ').replace('→', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    return [NUM.get(w, w) for w in t.split()]


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), dtype=int); d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1, -1] / max(1, len(r)), r, h


def words_check(path, script, words=None):
    words = words if words is not None else transcribe(path)
    hyp = ' '.join(w[0] for w in words)
    e, r, h = wer(script, hyp)
    tail_ok = r[-3:] == h[-3:]
    return {'ok': e <= 0.08 and tail_ok, 'wer': round(e, 3), 'tail_match': tail_ok, 'heard': hyp}


def f0_track(path):
    import parselmouth
    x, sr = pcm(path, 44100)
    snd = parselmouth.Sound(x.astype(np.float64), sampling_frequency=sr)
    p = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=500)
    t = p.xs(); f = p.selected_array['frequency']
    return t, f


def sentences_from_words(words):
    """[[w, s, e], ...] → [(text, start, end)] split after words ending in . ! ?"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?]["”\')]*$', w[0]):
            out.append((' '.join(x[0] for x in cur), cur[0][1], cur[-1][2])); cur = []
    if cur: out.append((' '.join(x[0] for x in cur), cur[0][1], cur[-1][2]))
    return out


def pitch_check(path, sents, tail=0.30, limit=0.15):
    t, f = f0_track(path)
    rows = []
    for text, s, e in sents:
        m = (t >= s) & (t <= e + 0.02) & (f > 0)
        # keep voiced runs of 50 ms or more (drops blips, breath and the next word's onset)
        idx = np.flatnonzero(m); runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if len(idx) else []
        idx = np.concatenate([r for r in runs if len(r) >= 5]) if any(len(r) >= 5 for r in runs) else np.array([], int)
        if len(idx) < 10:
            rows.append({'text': text, 'start': round(s, 2), 'end': round(e, 2), 'rise': None, 'ok': True}); continue
        tv, fv = t[idx], f[idx]
        med = np.median(fv); keep = (fv > med * 0.6) & (fv < med * 1.7)   # drop octave jumps / creak (tracker errors, not intonation)
        tv, fv = tv[keep], fv[keep]
        if len(fv) < 10:
            rows.append({'text': text, 'start': round(s, 2), 'end': round(e, 2), 'rise': None, 'ok': True}); continue
        last = fv[tv >= tv[-1] - tail]
        body = fv[tv < tv[-1] - tail] if (tv < tv[-1] - tail).sum() >= 5 else fv
        endp = float(np.median(fv[tv >= tv[-1] - 0.08]))          # where the voice lands (last 80 ms)
        rise = float(np.median(last) / np.median(body) - 1)       # tail vs the rest of the sentence
        land = endp / float(np.median(body)) - 1                  # final pitch vs the rest
        # A question-like ending finishes HIGH and stays there: the tail is up, the voice lands up, and it has not fallen at least
        # 12 % from the tail's peak. A stressed last word that peaks and then falls ("...and UnBOOKED.") is a statement and passes.
        bad = rise > limit and land > limit and endp > 0.88 * float(np.max(last))
        rows.append({'text': text, 'start': round(s, 2), 'end': round(e, 2), 'rise': round(rise, 3), 'land': round(land, 3), 'ok': not bad})
    return {'ok': all(r['ok'] for r in rows), 'sentences': rows}


def ending_check(path, words=None):
    x, sr = pcm(path)
    dur = len(x) / sr
    words = words if words is not None else transcribe(path)
    last_word_end = words[-1][2] if words else 0.0
    win = int(0.1 * sr)
    seg = x[max(0, len(x) - 3 * sr):]
    rms = [float(20 * np.log10(np.sqrt(np.mean(seg[i:i + win] ** 2)) + 1e-9)) for i in range(0, len(seg) - win + 1, win)]
    final = float(20 * np.log10(np.sqrt(np.mean(x[-int(0.25 * sr):] ** 2)) + 1e-9))
    t0 = dur - len(seg) / sr                                    # time of the first 100 ms window
    after = [i for i in range(len(rms) - 1) if t0 + i * 0.1 >= last_word_end + 0.3]   # only after the voice: the music's fade
    steps = [rms[i] - rms[i + 1] for i in after if rms[i] > -40]
    worst = max(steps) if steps else 0.0
    gap = dur - last_word_end
    ok = gap >= 0.8 and final < -50 and worst <= 18
    return {'ok': bool(ok), 'duration': round(dur, 2), 'last_word': words[-1][0] if words else '', 'last_word_end': round(last_word_end, 2),
            'gap_after_voice': round(gap, 2), 'final_250ms_dbfs': round(final, 1), 'biggest_drop_db': round(worst, 1),
            'last3s_rms': [round(v, 1) for v in rms]}


def all_checks(path, script, align_words=None):
    path = Path(path)
    if path.suffix == '.mp4':
        wav = Path(tempfile.mkdtemp()) / 'a.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-vn', '-ac', '1', '-ar', '44100', str(wav)], check=True)
    else:
        wav = path
    words = transcribe(wav)
    sents = sentences_from_words(align_words) if align_words else sentences_from_words(words)
    return {'file': path.name, 'words': words_check(wav, script, words), 'pitch': pitch_check(wav, sents), 'ending': ending_check(wav, words)}


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cmd, f = a[0], a[1]
    if cmd == 'words': r = words_check(f, a[2])
    elif cmd == 'pitch':
        ws = None
        if len(a) > 2:
            al = json.loads(Path(a[2]).read_text())
            from explainer_tts import words_from  # noqa
            ws = words_from(al) if 'characters' in al else al
        r = pitch_check(f, sentences_from_words(ws or transcribe(f)))
    elif cmd == 'ending': r = ending_check(f)
    elif cmd == 'video':                  # video MP4 DIR h|v → expected words from DIR/cues-<f>.json + DIR/audio/lines.json
        d = Path(a[2]); fmt = a[3]
        cues = json.loads((d / f'cues-{fmt}.json').read_text())['cues']; L = json.loads((d / 'audio/lines.json').read_text())
        # sentences from the SCRIPT (each line's own word timings placed at its cue), not from the transcript's punctuation
        aw = [[w, t + s, t + e] for k, t in cues for w, s, e in L[k]['words']]
        r = all_checks(f, ' '.join(L[k]['text'] for k, _ in cues), aw)
        r['ok'] = r['words']['ok'] and r['pitch']['ok'] and r['ending']['ok']
        (d / f'listen-{fmt}.json').write_text(json.dumps(r, indent=1))
        print(json.dumps({k: (v if k != 'words' else {x: y for x, y in v.items() if x != 'heard'}) for k, v in r.items() if k != 'pitch'}, indent=1))
        print('rising sentences:', [x['text'] for x in r['pitch']['sentences'] if not x['ok']] or 'none')
        print('LISTEN CHECK', 'PASSED' if r['ok'] else 'FAILED'); sys.exit(0 if r['ok'] else 1)
    elif cmd == 'all':
        r = all_checks(f, a[2])
        if '--json' in a: Path(a[a.index('--json') + 1]).write_text(json.dumps(r, indent=1))
    else: sys.exit(__doc__)
    print(json.dumps(r, indent=1))


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
