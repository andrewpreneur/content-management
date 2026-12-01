"""Finished file → Drive → (pod2, fail) the app's library + a PRIVATE YouTube upload with its thumbnail and chapters.
  python3 publish.py pod2|fail|susan FILE        (writes <what>.result.json next to this script)"""
import json, os, re, subprocess, sys
sys.path.insert(0, '/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad'); import adrive, ycs_internal as y
HERE = os.path.dirname(os.path.abspath(__file__)); what, src = sys.argv[1], sys.argv[2]
q = lambda s: "'" + str(s).replace("'", "''") + "'"
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
WANT = {'pod2': 698.07, 'fail': 1642.96}
if what in WANT and abs(dur - WANT[what]) > 1.5: sys.exit(f'{what}: unexpected length {dur:.2f}s (want {WANT[what]})')
folder = {'pod2': 'Edited', 'fail': 'Edited', 'susan': 'Susan Gladstein'}[what]
out = subprocess.run(['python3', '/home/user/content-management/tools/drive_upload.py', 'put', folder, src], capture_output=True, text=True)
ids = re.findall(r'[A-Za-z0-9_-]{25,}', out.stdout)
if not ids: sys.exit('drive upload failed: ' + (out.stdout + out.stderr)[-400:])
did = ids[-1]; res = {'what': what, 'driveId': did, 'link': f'https://drive.google.com/file/d/{did}/view', 'seconds': round(dur, 2)}
if what in ('pod2', 'fail'):
    WS, BR, UID = 'da8aaa50-de96-4b7c-ac42-a8605d443c24', '4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca', '09a320ef-78a9-4a5c-8209-f74f9dde8e1c'
    name = os.path.basename(src)
    adrive.sql(f"insert into drive_videos (workspace_id, brand_id, drive_id, name, folder_label, created, url, status, source, duration_s, width, height) values ({q(WS)},{q(BR)},{q(did)},{q(name)},'Edited',now()::text,{q(res['link'])},'not_posted','edit',{dur:.1f},3840,2160)")
    if what == 'pod2':
        title = 'How Blake Coker Built Task Engine: Managing Tasks in HighLevel'
        desc = open(f'{HERE}/pod2_desc.txt').read(); thumb = open(f'{HERE}/pod2_thumb_url.txt').read().strip()
        tags = ['gohighlevel', 'highlevel', 'ghl', 'task management', 'task engine', 'blake coker', 'agency', 'client portal', 'project management', 'saas', 'andrew george', 'podcast']
        chan = ('040ee646-05a9-439c-99c2-97c169bfebe0', 'Andrew George')
    else:
        old = adrive.sql("select * from yt_uploads where id::text like '5efd3aa9%'")[0]
        title, thumb, tags, chan, UID = old['title'], old['thumb_url'], old['tags'], (old['channel_connector'], old['channel_title']), old['created_by']
        desc = open(f'{HERE}/fail_desc.txt').read()
    tg = 'array[' + ','.join(q(t) for t in tags) + ']'
    row = adrive.sql(f"insert into yt_uploads (workspace_id, brand_id, drive_id, file_name, title, description, tags, privacy, thumb_url, created_by, channel_connector, channel_title) values ({q(WS)},{q(BR)},{q(did)},{q(name)},{q(title)},{q(desc)},{tg},'private',{q(thumb)},{q(UID)},{q(chan[0])},{q(chan[1])}) returning id")[0]
    res['upload'] = row['id']; res['step'] = y.cron({'task': 'ytStep', 'id': row['id']})
json.dump(res, open(f'{HERE}/{what}.result.json', 'w'), indent=1); print(json.dumps(res)[:400])
