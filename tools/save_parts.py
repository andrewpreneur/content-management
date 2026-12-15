#!/usr/bin/env python3
"""save_parts.py: keep an edit's parts so a revision changes one layer instead of rebuilding (Andrew, Dec 15).

  python3 ~/kit/tools/save_parts.py WORK_DIR --url '<report address>' --key '<x-ycs-run-key>' [--title T] [--dry-run] > project.json

The report address and key are the ones in your job brief (the curl that POSTs report.json); YCS_REPORT_URL / YCS_RUN_KEY
work too. It uploads every part it finds in WORK_DIR with POST <url>&file=<name> (≤50 MB each) and prints
{"project": {...}}: put that object in your report as data.project (or one per clip in data.projects).

Parts it looks for (flat names in WORK_DIR; see docs/skills/video-edit/SKILL.md "Save the parts"):
  clean.mp4 + words.json + joins.json (+ takes.json)  the clean talking cut and its timings
  base.mp4                                            caption-free, text-free render
  clip-*.mp4 / broll-*.mp4 (+ clips.json)             clips / B-roll used; clips.json = [{file, source, in, out, at, role}]
  captions.json, *.ass, *.srt, *.vtt                  caption files
  plan.json, text.json                                edit plan, on-screen text spec
  end*.png|jpg|mp4, logo*/overlay* images             end cards, overlays
  music.*, sfx-*.*                                    sound you added
  recipes.json                                        [{key, label, driveId, base, uses, changes}] one per finished version
  parts.json (optional)                               anything here wins (e.g. "clean": {"file": "drive:<id>"} for a part over 50 MB)
Content-hq `_shared/editpartspure.ts` is the source of truth for the format.
"""
import argparse, json, mimetypes, os, re, subprocess, sys
from pathlib import Path

MAX = 50 * 1024 * 1024
SAFE = re.compile(r'^[\w][\w.\-]{0,120}$')
VIDEO = ('.mp4', '.mov', '.webm')
IMAGE = ('.png', '.jpg', '.jpeg', '.webp')
AUDIO = ('.mp3', '.wav', '.m4a', '.ogg', '.aac')


def _load(d: Path, name: str):
    p = d / name
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def find_parts(d: Path) -> dict:
    """The parts manifest for a work folder (no network)."""
    names = sorted(p.name for p in d.iterdir() if p.is_file() and SAFE.match(p.name))
    has = set(names)
    parts: dict = {'clips': [], 'captions': [], 'endCards': [], 'images': [], 'audio': [], 'recipes': []}
    if 'clean.mp4' in has:
        parts['clean'] = {'file': 'clean.mp4', **{k: f'{k}.json' for k in ('words', 'joins', 'takes') if f'{k}.json' in has}}
    if 'base.mp4' in has:
        parts['base'] = 'base.mp4'
    for k in ('plan', 'text'):
        if f'{k}.json' in has:
            parts[k] = f'{k}.json'
    if 'captions.json' in has:
        parts['captions'].append({'file': 'captions.json', 'kind': 'words'})
    for n in names:
        ext = Path(n).suffix.lower()
        if ext in ('.ass', '.srt', '.vtt'):
            parts['captions'].append({'file': n, 'kind': ext[1:]})
    described = {c.get('file'): c for c in (_load(d, 'clips.json') or []) if isinstance(c, dict) and c.get('file')}
    for n in names:
        if re.match(r'^(clip|broll|b-roll)[-_]', n, re.I) and n.lower().endswith(VIDEO + IMAGE):
            c = {'file': n, **{k: v for k, v in described.get(n, {}).items() if k in ('source', 'in', 'out', 'at', 'role')}}
            c.setdefault('role', 'broll' if n.lower().startswith(('broll', 'b-roll')) else 'take')
            parts['clips'].append(c)
    for f, c in described.items():  # clips.json may name Drive files ("drive:<id>") that aren't in the folder
        if f not in has and str(f).startswith('drive:'):
            parts['clips'].append({k: v for k, v in c.items() if k in ('file', 'source', 'in', 'out', 'at', 'role')})
    for n in names:
        low = n.lower()
        if low.startswith('end') and low.endswith(IMAGE + VIDEO):
            parts['endCards'].append(n)
        elif low.startswith(('logo', 'overlay')) and low.endswith(IMAGE + ('.svg',)):
            parts['images'].append(n)
        elif (low.startswith('music') or low.startswith('sfx-')) and low.endswith(AUDIO):
            parts['audio'].append(n)
    rec = _load(d, 'recipes.json')
    if isinstance(rec, list):
        parts['recipes'] = [r for r in rec if isinstance(r, dict) and r.get('key')]
    extra = _load(d, 'parts.json')
    if isinstance(extra, dict):
        parts.update(extra)
    return parts


def part_files(parts: dict) -> list:
    """Every file a parts manifest names (Drive refs and links left out), once each."""
    out = []
    def add(f):
        if isinstance(f, str) and f and not f.startswith(('drive:', 'https:')) and f not in out:
            out.append(f)
    c = parts.get('clean') or {}
    for k in ('file', 'words', 'joins', 'takes'):
        add(c.get(k))
    for k in ('base', 'plan', 'text'):
        add(parts.get(k))
    for x in parts.get('clips', []): add(x.get('file'))
    for x in parts.get('captions', []): add(x.get('file') if isinstance(x, dict) else x)
    for k in ('endCards', 'images', 'audio'):
        for x in parts.get(k, []): add(x)
    for r in parts.get('recipes', []):
        add(r.get('base'))
        for x in r.get('uses', []) or []: add(x)
    return out


def probe(path: Path) -> dict:
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                            '-of', 'json', str(path)], capture_output=True, text=True, timeout=30)
        j = json.loads(r.stdout or '{}')
        s = (j.get('streams') or [{}])[0]
        return {'width': int(s.get('width') or 0) or None, 'height': int(s.get('height') or 0) or None,
                'duration': round(float((j.get('format') or {}).get('duration') or 0), 2) or None}
    except Exception:
        return {}


def build_project(d: Path, title: str | None = None, info: dict | None = None) -> dict:
    """data.project for the report: the parts + the picture the editor shows (base, else the clean cut)."""
    parts = find_parts(d)
    video = parts.get('base') or (parts.get('clean') or {}).get('file') or ''
    proj = {'v': 1, 'title': title or d.resolve().name, 'video': video, 'parts': parts}
    meta = info if info is not None else (probe(d / video) if video and not video.startswith('drive:') else {})
    proj.update({k: v for k, v in meta.items() if v})
    return proj


def job_url(url: str, name: str) -> str:
    from urllib.parse import quote
    return f"{url}{'&' if '?' in url else '?'}file={quote(name)}"


def upload(d: Path, files: list, url: str, key: str) -> tuple[list, list]:
    import requests
    done, skipped = [], []
    for n in files:
        p = d / n
        if not p.is_file():
            skipped.append((n, 'missing'))
            continue
        if p.stat().st_size > MAX:
            skipped.append((n, 'over 50 MB: upload it to Drive (tools/drive_upload.py) and list it in parts.json as "drive:<id>"'))
            continue
        r = requests.post(job_url(url, n), data=p.read_bytes(), timeout=600,
                          headers={'x-ycs-run-key': key, 'Content-Type': mimetypes.guess_type(n)[0] or 'application/octet-stream'})
        ok = r.ok and (r.json() if r.headers.get('content-type', '').startswith('application/json') else {}).get('ok', r.ok)
        (done if ok else skipped).append(n if ok else (n, f'upload answered {r.status_code}'))
    return done, skipped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('dir')
    ap.add_argument('--url', default=os.environ.get('YCS_REPORT_URL', ''))
    ap.add_argument('--key', default=os.environ.get('YCS_RUN_KEY', ''))
    ap.add_argument('--title')
    ap.add_argument('--dry-run', action='store_true', help='print data.project without uploading')
    a = ap.parse_args(argv)
    d = Path(a.dir)
    if not d.is_dir():
        sys.exit(f'{d} is not a folder')
    proj = build_project(d, a.title)
    files = part_files(proj['parts'])
    if not files and not proj['parts'].get('recipes'):
        sys.exit('No parts found (clean.mp4, base.mp4, captions…). See the docstring for the names.')
    if not a.dry_run:
        if not a.url or not a.key:
            sys.exit('Give --url and --key (the report address and x-ycs-run-key from your brief), or --dry-run.')
        done, skipped = upload(d, files, a.url, a.key)
        print(f'uploaded {len(done)} part(s)', file=sys.stderr)
        for n, why in skipped:
            print(f'NOT saved: {n}: {why}', file=sys.stderr)
    print(json.dumps({'project': proj}, indent=1))


if __name__ == '__main__':
    main()
