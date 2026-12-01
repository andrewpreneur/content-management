"""Give every LinkedIn approval card without media a picture (tools/linkedin_image.py): hook line + a flattering photo of Andrew.
Restart-safe: cards that already have media are skipped."""
import json, os, re, subprocess, sys
sys.path.insert(0, '/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad'); import adrive
os.environ.update(DRIVE_UPLOAD_URL=adrive.c['url'], DRIVE_UPLOAD_SECRET=adrive.c['secret'])
H = '/home/user/content-management'; OUT = '/dev/shm/li/out'; os.makedirs(OUT, exist_ok=True)
BR = '4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca'
q = lambda s: "'" + str(s).replace("'", "''") + "'"
STILLS = [f'/dev/shm/li_stills/still_0{i}.jpg' for i in (2, 3, 4, 5, 1)]
rows = adrive.sql(f"select item_id, title, caption from plan_items where brand_id={q(BR)} and kind='linkedin_post' and stage='needs_approval' and (media is null or media='[]'::jsonb) order by created_at")
for i, r in enumerate(rows):
    lines = [l.strip() for l in str(r['caption'] or '').split('\n') if l.strip() and not l.strip().startswith('_')]
    hook = re.sub(r'\s+', ' ', lines[0] if lines else r['title'])[:140]
    slug = re.sub(r'[^a-z0-9]+', '-', r['item_id'].lower())[-60:].strip('-')
    f = f'{OUT}/linkedin-{slug}.jpg'
    subprocess.run(['python3', f'{H}/tools/linkedin_image.py', '--text', hook, '--photo', STILLS[i % len(STILLS)], '--out', f, '--crop', '0.12,0.0,0.72,0.80'], check=True)
    out = subprocess.run(['python3', f'{H}/tools/drive_upload.py', 'put', 'Andrewpreneurship LinkedIn', f], capture_output=True, text=True)
    did = re.findall(r'[A-Za-z0-9_-]{25,}', out.stdout)[-1]
    media = [{'name': os.path.basename(f), 'driveId': did, 'mimeType': 'image/jpeg'}]
    adrive.sql(f"update plan_items set media={q(json.dumps(media))}::jsonb, thumb={q(f'https://drive.google.com/thumbnail?id={did}&sz=w480')} where brand_id={q(BR)} and item_id={q(r['item_id'])}")
    print(i + 1, len(rows), r['item_id'], '→', did, '|', hook[:60])
