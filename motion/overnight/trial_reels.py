"""Andrewpreneurship trial reels (Dec 1): 4 Pod1 clips where Andrew talks → clean vertical cut → ~14 versions each
(tools/reel_variants.py) → Drive → the app's Approvals as a trial set (cron variantsImport). Restart-safe: a clip with
<clip>.imported.json is skipped.   python3 trial_reels.py
"""
import json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad'); import adrive, ycs_internal as y
H = Path('/home/user/content-management'); O = Path(__file__).parent; W = Path('/dev/shm/reels'); W.mkdir(exist_ok=True)
os.environ.update(DRIVE_UPLOAD_URL=adrive.c['url'], DRIVE_UPLOAD_SECRET=adrive.c['secret'])
WS, BR = 'da8aaa50-de96-4b7c-ac42-a8605d443c24', '4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca'
DAY = '2026-12-01'
CLIPS = {
    'pod1-02': ('Stop overselling HighLevel', ["Stop overselling HighLevel to your clients", "They just need the simple stuff", "Custom dashboards don't close deals"],
                "Most agencies oversell HighLevel. Custom apps, dashboards, a full overhaul.\n\nThe client just needs the simple stuff working.\n\nFrom my podcast with Andy Griffith (SoloLink)."),
    'pod1-09': ('AI will set up the business', ["Soon AI sets up the business for you", "Make me a million dollar business", "Your AI agent will run HighLevel"],
                "The old joke was \"ChatGPT, make me a million dollar business, no mistakes.\"\n\nWith the right skills and software, an agent that knows HighLevel will tell you what to set up and do it for you.\n\nFrom my podcast with Andy Griffith (SoloLink)."),
    'pod1-10': ('Set up contractors once', ["Set it up once. They stay 30 years.", "Why contractors never switch software", "The WordPress lesson for agencies"],
                "Roofers, electricians, contractors: get their system working and teach them to use it.\n\nThey'll stay on it for 30 years. Same reason people are still on WordPress.\n\nFrom my podcast with Andy Griffith (SoloLink)."),
    'pod1-14': ('A video popped, so I doubled down', ["My video popped. Here's what I did next.", "2,000 views to 10,000 in two days", "Find what works, then double down"],
                "One video did 2,000 views in a day, then 10,000.\n\nSo I made a short on it and another video a week later. Both did well.\n\nFind what works and do it again, fast.\n\nFrom my podcast with Andy Griffith (SoloLink)."),
}


def up(folder, f):
    out = subprocess.run(['python3', str(H / 'tools/drive_upload.py'), 'put', folder, str(f)], capture_output=True, text=True)
    ids = re.findall(r'[A-Za-z0-9_-]{25,}', out.stdout)
    if not ids: raise SystemExit('upload failed: ' + (out.stdout + out.stderr)[-300:])
    return ids[-1]


for cid, (title, hooks, caption) in CLIPS.items():
    done = O / f'{cid}.imported.json'
    if done.exists(): continue
    cut = W / f'{cid}.mp4'
    if not cut.exists():
        subprocess.run(['python3', str(H / 'tools/pod_clean_cut.py'), str(H / 'outputs/clip-bank/pod1.json'), cid, str(cut)], check=True)
    folder = f'Andrewpreneurship variants/{DAY}/{cid}'
    src_id = up(folder, cut)
    out = W / cid; vj = out / 'variants.json'
    if not vj.exists():
        args = ['python3', str(H / 'tools/reel_variants.py'), str(cut), str(out), '--transcript', str(cut.with_suffix('.transcript.json')), '--base', cid,
                '--drive-id', src_id, '--sheet', '--upload', folder]
        for h in hooks: args += ['--hook', h]
        subprocess.run(args, check=True)
    V = json.loads(vj.read_text())
    vs = [{'id': v['id'], 'driveId': v['driveId'], 'attrs': v['attrs'], 'hookText': v.get('hookText')} for v in V['variants'] if v.get('driveId')]
    r = y.cron({'task': 'variantsImport', 'workspaceId': WS, 'brandId': BR, 'sourceDrive': src_id, 'title': title, 'caption': caption, 'variants': vs})
    done.write_text(json.dumps({'clip': cid, 'source': src_id, 'versions': len(vs), 'result': r}, indent=1)); print(cid, len(vs), 'versions →', str(r)[:200])
print('trial reels done')
