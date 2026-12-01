"""Fail V+S → 6 vertical clips (screen + face cam as one 16:9 frame over a blurred copy) → ~14 trial versions each → Approvals.
Restart-safe (<id>.imported.json)."""
import json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad'); import adrive, ycs_internal as y
H = Path('/home/user/content-management'); O = Path(__file__).parent; F = Path('/dev/shm/fail'); W = F / 'reels'; W.mkdir(exist_ok=True)
os.environ.update(DRIVE_UPLOAD_URL=adrive.c['url'], DRIVE_UPLOAD_SECRET=adrive.c['secret'])
WS, BR = 'da8aaa50-de96-4b7c-ac42-a8605d443c24', '4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca'
END = "\n\nFrom my video: The #1 Reason People Fail Selling GoHighLevel (full video on my YouTube)."
CL = {  # id: (start, end, title, hooks, caption)
 'fail-c1': (38.27, 60.31, '99% of you won\'t change anything', ["99% of you won't do anything with this", "Only 1% will act on this", "Are you in the 1%?"],
             "Quick disclaimer: most people who watch this won't change a thing.\n\nThe 1% who do are the ones who win."),
 'fail-c2': (428.29, None, 'Customers who pay $700 a month', ["$97 clients vs $700 clients", "Go niche or keep getting $97 clients", "How to get $700/month clients"],
             "Generic offers get $97 a month customers.\n\nGo niche, put your all into it, and you get customers paying $500 to $700 a month."),
 'fail-c3': (485.07, 512.31, 'You actually have to try', ["News flash: you have to actually try", "10 hours a week won't make millions", "What you put in is what you get out"],
             "Put your own spin on it. Put real effort in.\n\n10 to 20 hours a week won't build a million dollar business. What you put in is what you get out."),
 'fail-c4': (981.85, 1009.95, 'Too scared to spend $100', ["Scared to spend $100 a month?", "The risk-averse agency never grows", "This mindset is killing your agency"],
             "A lot of people won't spend $100 a month on the tools they need to sell.\n\nIf you avoid every risk, you avoid the growth too."),
 'fail-c5': (1081.19, 1111.81, 'I hired before I had a client', ["I hired someone before my first client", "100 messages a day for 30 days", "My first business started like this"],
             "My first business was a video editing agency. I was a teenager with barely any money.\n\nI hired an editor before I had a single client, then reached out to 100 people a day for 30 days."),
 'fail-c6': (1209.97, 1238.37, 'Most people stop at the first roadblock', ["Most people quit at the first roadblock", "Block 8 hours and learn it", "Don't know how? Learn it today."],
             "Most people hit a roadblock, say \"I don't know how to do this\" and stop.\n\nThe ones who win block out a full day and learn it."),
}
t = json.load(open(F / 'tx/transcript.json')); WD = [(w.get('w', w.get('word')).strip(), w.get('s', w.get('start')), w.get('e', w.get('end'))) for s in t['segments'] for w in s['words']]
def up(folder, f):
    out = subprocess.run(['python3', str(H / 'tools/drive_upload.py'), 'put', folder, str(f)], capture_output=True, text=True)
    ids = re.findall(r'[A-Za-z0-9_-]{25,}', out.stdout)
    if not ids: raise SystemExit('upload failed: ' + (out.stdout + out.stderr)[-300:])
    return ids[-1]
for cid, (a, b, title, hooks, cap) in CL.items():
    if (O / f'{cid}.imported.json').exists(): continue
    if b is None: b = next(e for w, s, e in WD if s > a and w.lower().startswith('fail.')) + 0.25
    cut = W / f'{cid}.mp4'
    if not cut.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', str(F / 'fail.mp4'), '-filter_complex',
            '[0:v]scale=1080:-2,split[f][g];[g]scale=-2:1920,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];[f]scale=1188:-2,crop=1080:ih[fg];[bg][fg]overlay=0:(H-h)/2,fps=30,format=yuv420p[v]',
            '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(cut)], check=True)
        ws = [{'w': w, 's': round(s - a, 3), 'e': round(e - a, 3)} for w, s, e in WD if s >= a - 0.05 and e <= b + 0.05]
        cut.with_suffix('.transcript.json').write_text(json.dumps({'segments': [{'start': ws[0]['s'], 'end': ws[-1]['e'], 'text': ' '.join(x['w'] for x in ws), 'words': ws}]}))
    folder = f'Andrewpreneurship variants/2026-12-01/{cid}'; src = up(folder, cut); out = W / cid
    if not (out / 'variants.json').exists():
        args = ['python3', str(H / 'tools/reel_variants.py'), str(cut), str(out), '--transcript', str(cut.with_suffix('.transcript.json')), '--base', cid, '--drive-id', src, '--sheet', '--upload', folder]
        for h in hooks: args += ['--hook', h]
        subprocess.run(args, check=True)
    V = json.loads((out / 'variants.json').read_text())
    vs = [{'id': v['id'], 'driveId': v['driveId'], 'attrs': v['attrs'], 'hookText': v.get('hookText')} for v in V['variants'] if v.get('driveId')]
    r = y.cron({'task': 'variantsImport', 'workspaceId': WS, 'brandId': BR, 'sourceDrive': src, 'title': title, 'caption': cap + END, 'variants': vs})
    (O / f'{cid}.imported.json').write_text(json.dumps({'clip': cid, 'a': a, 'b': b, 'source': src, 'versions': len(vs), 'result': r}, indent=1)); print(cid, len(vs), 'versions')
print('fail reels done')
