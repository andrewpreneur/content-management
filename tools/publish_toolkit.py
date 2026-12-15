#!/usr/bin/env python3
"""Pack the job toolkits and publish them to the app's private Storage bucket "toolkit". Each job gets a 24 h link, so any
runner (Your Software Agent's Supercomputers, a customer's Claude Code, their own computer) can do it without this repo.
  longform.tar.gz  : long-form editing scripts + fonts + sound effects + SOP 12 + SOP 15 (drive_fetch, yt_push)
  explainer.tar.gz : explainer render (split across machines) + setup + the three explainer skills + SOP 13
Run after changing any of these files:  python3 tools/publish_toolkit.py [pack.tar.gz ...]
"""
import importlib.util, io, tarfile, requests
from pathlib import Path
R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ycs', R / 'tools/ycs_sync.py'); ycs = importlib.util.module_from_spec(spec); spec.loader.exec_module(ycs)
FILES = ['docs/short-form-styles.md', 'docs/content-value.md', 'tools/carousel_formats.py', 'tools/story_ytpromo.py', 'tools/intro_story.py', 'tools/shot_style.py', 'tools/simple_variants.py', 'tools/shoot.js', 'docs/carousel-formats.md', 'research/brand/pfp_andrew.png', 'tools/recipe_run.py', 'tools/longform_layout.py', 'tools/montage_intro.py', 'tools/intro_edit.py', 'tools/remix.py', 'styles/saassuite/tokens.json', 'tools/drive_range_proxy.py', 'tools/drive_upload.py', 'tools/transcribe.py', 'tools/word_cut.py', 'tools/cut_check.py', 'tools/rep_check.py', 'tools/frame_sheet.py', 'docs/skills/video-edit/SKILL.md', 'tools/save_parts.py',
         'tools/sound_mix.py', 'tools/drive_fetch.py', 'tools/yt_push.py', 'tools/explainer_render.mjs', 'tools/explainer_setup.sh', 'docs/ai-video-rules.md',
         'docs/sops/12-longform-edits.md', 'docs/sops/14-video-projects.md', 'docs/sops/15-produce-for-youtube.md', 'docs/sops/16-engine-edit.md', 'docs/edit-style-lock.md', 'docs/brand-video/reference/instagram-basic.png', 'docs/templates.md',
         'docs/brand-video/reference/template-instagram-basic-ad.jpg', 'docs/brand-video/reference/template-podcast-montage.jpg', 'tools/house_captions.py', 'tools/style_check.py',
         'tools/fonts/InterDisplay-Bold.ttf', 'tools/thumb_compose.py', 'tools/thumb_grade.py', 'docs/thumbnail-grade-profile.json', 'docs/thumbnail-hosts.json',
         'docs/sops/02-multiplier-run.md', 'docs/brand.md', 'tools/reel.py', 'tools/variants.py', 'tools/brand_look.py', 'tools/prompts/text-pack.md', 'vendor/motion-graphics/skills/sound-effects/MUSIC.md', 'tools/reel_variants.py', 'tools/reel_multiply.py', 'docs/sops/20-winner-multiplier.md', 'tools/hmc_split.py', 'docs/sops/17-reel-variants.md', 'tools/longform_review.py', 'docs/sops/09-longform-review.md']
DIRS = ['vendor/favstash-skills', 'tools/fonts', 'tools/thumb_examples', 'styles/saassuite/fonts', 'vendor/motion-graphics/skills/sound-effects/sfx/kit']

PACKS = {
    'longform.tar.gz': (FILES, DIRS, b"Your Content System job toolkit. Follow docs/sops/12-longform-edits.md (intro/outro/montage) or docs/sops/15-produce-for-youtube.md (ready for YouTube) or docs/sops/16-engine-edit.md (drop-folder edits) or docs/sops/17-reel-variants.md (reel test versions) or docs/sops/20-winner-multiplier.md (variations of a winning trial reel). Background swaps need mediapipe (pip install mediapipe). Thumbnail face grade needs opencv-python-headless<5 (+ rembg[cpu] for flat images). Needs ffmpeg, python3, numpy, requests, faster-whisper.\n"),
    'explainer.tar.gz': (['tools/explainer_render.mjs', 'tools/explainer_setup.sh', 'tools/explainer_measure.py', 'tools/explainer_qa.mjs', 'tools/explainer_data.py', 'tools/explainer_selftest.sh', 'tools/drive_upload.py', 'docs/sops/13-explainer-from-zip.md', 'docs/sops/14-video-projects.md', 'tools/remix.py', 'styles/README.md'],
                         [], b"Your Content System explainer kit. Follow docs/sops/13-explainer-from-zip.md. Needs node 18+, ffmpeg, python3 + numpy/scipy/pillow (bash tools/explainer_setup.sh installs Playwright + Chromium).\n"),
}
# 1 → 50 kit (Dec 1, SOP 18): one talking-head video → ~50 differently edited versions + montage + carousels, split across machines.
O2F_FILES = ['tools/one_to_fifty.py', 'tools/one_to_fifty_setup.sh', 'tools/one_to_fifty_prep.sh', 'tools/one_to_fifty_render.sh', 'tools/format_engine.py', 'tools/textlayer.py', 'tools/frame_map.py', 'tools/safezone.py',
             'tools/retention_pass.py', 'tools/broll_scan.py', 'tools/flattery.py', 'tools/frame_picker.py', 'tools/ref_analyze.py', 'tools/montage_quote.py',
             'tools/carousel_styles.py', 'tools/carousel_compare.py', 'tools/recipe_run.py', 'tools/transcribe.py', 'tools/word_cut.py', 'tools/cut_check.py', 'tools/rep_check.py', 'tools/frame_sheet.py', 'docs/skills/video-edit/SKILL.md', 'tools/drive_fetch.py', 'tools/drive_upload.py',
             'docs/sops/18-one-to-fifty.md', 'docs/sops/19-make-clips.md', 'tools/clip_finder.py', 'vendor/instagram-agent-skill/skills/ig-reel/hookscore.py', 'tools/reel_variants.py', 'tools/house_captions.py', 'tools/style_check.py', 'tools/reel.py', 'docs/sops/14-video-projects.md', 'tools/project_push.py', 'tools/save_parts.py', 'docs/ai-video-rules.md', '.claude/skills/flattery/SKILL.md']
O2F_DIRS = ['tools/fonts', 'styles/brands', 'docs/carousel-styles', 'vendor/motion-graphics/skills/sound-effects/sfx/kit',
            'vendor/favstash-skills/skills/3-styles-characters/cartoon-character', 'vendor/favstash-skills/skills/3-styles-animated/animated-explainer',
            'vendor/favstash-skills/skills/3-styles-animated/film-styles/styles/13-3d-miniature', 'vendor/favstash-skills/skills/3-editing/edit-video']
PACKS['onetofifty.tar.gz'] = (O2F_FILES, O2F_DIRS, b"Your Content System 1 -> 50 kit. bash tools/one_to_fifty_setup.sh, then follow docs/sops/18-one-to-fifty.md (Supercomputers: one --slice k/N per machine).\n")
# Video skills kit (Nov 29): ghost-editor, claude-shorts, ffmpeg-skill, HyperFrames (+craft), catalog; setup.sh installs them + whisper/yt-dlp.
PACKS['video-skills.tar.gz'] = ([], ['vendor/video-skills'], b"Video skills kit. Run: bash vendor/video-skills/setup.sh, then read vendor/video-skills/ROUTING.md.\n")
# Style packs: one download each (styles/<id>/ -> style-<id>.tar.gz, unpacked as style/). Every video job links exactly one.
STYLES = sorted(p.name for p in (R / 'styles').iterdir() if p.is_dir()) if (R / 'styles').exists() else []
for _id in STYLES:
    PACKS[f'style-{_id}.tar.gz'] = ([], [], f"Style pack '{_id}'. Read STYLE.md, look at reference/, copy example/. See styles/README.md in the explainer kit.\n".encode())
SKILLS = ['explainer-default', 'explainer-engaging', 'explainer-high-energy']

def pack(name, files, dirs, readme):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        for f in files: t.add(R / f, arcname=f)
        for d in dirs: t.add(R / d, arcname=d)
        if name.startswith('style-'):
            t.add(R / 'styles' / name[len('style-'):-len('.tar.gz')], arcname='style')
        if name == 'explainer.tar.gz':
            for sk in SKILLS: t.add(R / 'vendor/motion-graphics/skills' / sk, arcname=f'skills/{sk}')
        ti = tarfile.TarInfo('README.txt'); ti.size = len(readme); t.addfile(ti, io.BytesIO(readme))
    return buf.getvalue()

if __name__ == '__main__':
    import sys
    only = sys.argv[1:] or list(PACKS)
    for name in only:
        data = pack(name, *PACKS[name])
        up = ycs.call('mutation', 'toolkitUploadUrl', {'name': name})
        r = requests.put(up['url'], data=data, headers={'Content-Type': 'application/gzip', 'x-upsert': 'true'}, timeout=300)
        r.raise_for_status()
        print(f'published {name} ({len(data) // 1024} KB)')
    # the list Chat shows (name + what it's for, from styles/README.md's table)
    import re, json
    rows = re.findall(r'^\| `([a-z0-9-]+)` \| ([^|]+) \| ([^|]+) \|', (R / 'styles' / 'README.md').read_text(), re.M)
    # preview frames (the Video styles page shows them) + the first line of STYLE.md as "about"
    def previews(i):
        out = []
        for k, img in enumerate(sorted((R / 'styles' / i / 'reference').glob('*.jpg'))[:3]):
            name = f'preview-{i}-{k}.jpg'
            up = ycs.call('mutation', 'toolkitUploadUrl', {'name': name})
            requests.put(up['url'], data=img.read_bytes(), headers={'Content-Type': 'image/jpeg', 'x-upsert': 'true'}, timeout=60).raise_for_status()
            out.append(name)
        return out
    def about(i):
        st = R / 'styles' / i / 'STYLE.md'
        lines = [l.strip() for l in st.read_text().splitlines() if l.strip() and not l.startswith('#')] if st.exists() else []
        return re.sub(r'[*_`]', '', lines[0])[:220] if lines else ''
    listing = json.dumps([{'id': i, 'name': n.strip(), 'useFor': u.strip(), 'file': f'style-{i}.tar.gz', 'preview': previews(i), 'about': about(i)} for i, n, u in rows if i in STYLES]).encode()
    up = ycs.call('mutation', 'toolkitUploadUrl', {'name': 'styles.json'})
    requests.put(up['url'], data=listing, headers={'Content-Type': 'application/json', 'x-upsert': 'true'}, timeout=60).raise_for_status()
    print('published styles.json:', ', '.join(i for i, _, _ in rows))
