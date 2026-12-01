"""Andrewpreneurship carousels from the Andy Griffith (SoloLink) episode (Dec 1): slides → JPG → Drive → Approvals (cron addOutputs).
python3 carousels_pod1.py   (slides rendered by tools/carousel_formats.py into /dev/shm/car)"""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad'); import adrive, ycs_internal as y
import os; os.environ.update(DRIVE_UPLOAD_URL=adrive.c['url'], DRIVE_UPLOAD_SECRET=adrive.c['secret'])
H = Path('/home/user/content-management'); C = Path('/dev/shm/car'); U = Path('/dev/shm/car_up')
WS, BR, POD1 = 'da8aaa50-de96-4b7c-ac42-a8605d443c24', '4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca', '1o16B2yPjlANHRT6xhp6hvU0dh32pJefg'
END = "\n\nFrom my podcast with Andy Griffith (SoloLink). Full episode on my YouTube."
CAP = {
 'lessons': ("5 lessons from Andy Griffith", "5 things Andy Griffith (SoloLink) taught me about building a SaaS:\n\n1. Replace 5 to 8 tools with one system\n2. Your first customers come from people you already know\n3. Charge less at first. You're getting paid to learn.\n4. Sell the offer before you know every detail\n5. You can do anything. Not everything.\n\nWhich one do you need to hear today?"),
 'pod1-02': ("Stop selling every feature", "Most agencies oversell HighLevel. Custom apps, dashboards, a full overhaul.\n\nYour client just needs the simple stuff working."),
 'pod1-05': ("Charge less at first", "Andy's take: early on, charge less. You're getting paid to learn.\n\nRaise prices once you know how to deliver."),
 'pod1-08': ("Teach clients to find the answer", "Andy stopped handing clients the answer. He teaches them where to look.\n\nThey get better and they need you less for the small stuff."),
 'pod1-13': ("Stretch it: fluff. Shrink it: gold.", "Stretch a video and you add fluff. Shrink it too much and you cut the gold.\n\nSay what you came to say, then stop."),
}
KIND = {'convo': 'conversation', 'tweet': 'quotes', 'sticker': 'sticker story', 'headline': 'headline', 'textcards': 'text cards'}
SKIP = {('pod1-08', 'tweet'), ('pod1-08', 'textcards')}
sets = [('lessons', None, C / 'lessons')] + [(c, k, C / c / k) for c in ['pod1-02', 'pod1-05', 'pod1-08', 'pod1-13'] for k in KIND if (c, k) not in SKIP]
items = []
for clip, kind, d in sets:
    style = clip if not kind else f'{clip}-{kind}'; done = U / f'{style}.json'
    if done.exists(): items.append(json.loads(done.read_text())); continue
    media = []
    for f in sorted(d.glob('slide-*.png')):
        j = U / f'{style}-{f.stem}.jpg'; Image.open(f).convert('RGB').save(j, quality=93)
        out = subprocess.run(['python3', str(H / 'tools/drive_upload.py'), 'put', f'Andrewpreneurship carousels/2026-12-01/{style}', str(j)], capture_output=True, text=True)
        ids = re.findall(r'[A-Za-z0-9_-]{25,}', out.stdout)
        if not ids: raise SystemExit('upload failed ' + (out.stdout + out.stderr)[-300:])
        media.append({'driveId': ids[-1], 'name': j.name, 'mimeType': 'image/jpeg'})
    title, cap = CAP[clip]
    it = {'kind': 'carousel', 'title': title + (f' ({KIND[kind]})' if kind else ''), 'caption': cap + END, 'style': style, 'media': media,
          'platforms': ['instagram', 'facebook', 'linkedin', 'tiktok']}
    done.write_text(json.dumps(it)); items.append(it); print(style, len(media), 'slides')
r = y.cron({'task': 'addOutputs', 'workspaceId': WS, 'brandId': BR, 'sourceDriveId': POD1, 'sourceName': 'Pod1 (Andy Griffith, SoloLink)', 'items': items})
print(json.dumps(r)[:600])
