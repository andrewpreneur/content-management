#!/usr/bin/env python3
"""1 → 50: one talking-head video → ~50 differently edited versions for trial reels (Dec 1, Andrew).

Dimensions (every version logs them as attrs for the trial engine / leaderboard):
  format   th | cards | inset | split | clips | anim | mix | story        (how it is EDITED, format_engine.py)
  zoom     none | slow_in | slow_out | punch | punch_multi
  open     start | question                                               (retention_pass.py cold open)
  hook     1..N headline (3-line brand headline, textlayer.py)
  music    track ids (made per video type: app music.make → ElevenLabs; or Mixkit ids)
Plus montage versions from montage_quote.py (brand text box) and carousels from carousel_styles.py are separate runs.

  python3 tools/one_to_fifty.py --base base.json --out DIR [--upload "Edited/<video>/1-to-50"] [--limit 48] [--only id,id]
base.json = format_engine job (video, transcript, retention, frame_map, style, broll, highlight, handle, core_line)
            + "hooks": [{pre, main, post}, ...] + "music": [{"id": "w0", "url"|"mixkit": ...}, ...]
Supercomputers: run `--slice k/N` on N machines (same base.json + prep files), each writes variants_kofN.json; the coordinator
merges them (tools/one_to_fifty.py --merge DIR/variants_*.json > variants.json) and reports data.variants once.
Writes DIR/variants.json ({base, variants:[{id, file, driveId?, hookText, attrs}]}) in the shape the app's variantsImport takes.
Each file is uploaded (tools/drive_upload.py, env DRIVE_UPLOAD_URL/SECRET) and deleted locally right after, so disk stays small.
"""
import argparse, itertools, json, os, subprocess, sys, urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))

FORMATS = [("th", ["slow_in", "punch", "punch_multi"]), ("cards", ["punch"]), ("inset", ["slow_in"]), ("split", ["none"]),
           ("clips", ["punch"]), ("anim", ["punch"]), ("mix", ["punch_multi"])]   # "story" (no talking head) only with real raw B-roll


def matrix(hooks, music):
    out = []
    for fi, (fmt, zooms) in enumerate(FORMATS):
        for hi, hk in enumerate(hooks):
            for mi, m in enumerate(music):
                zoom = zooms[(hi + mi) % len(zooms)]
                opn = "question" if (hi + fi) % 2 else "start"
                vid = f"{fmt}_h{hi + 1}_{m['id']}"
                out.append({"id": vid, "mode": fmt, "zoom": zoom, "open": opn, "hook": hk, "hold": 3.5, "seed": hi + mi,
                            "music": m, "musicDb": -12 if fmt != "story" else -9, "captions": True,
                            "attrs": {"format": fmt, "zoom": zoom, "open": opn, "hook": hi + 1, "track": m["id"], "music": True,
                                      "captions": "brand", "hookColor": "brand", "cta": "auto"}})
    return out


def music_spec(m, work):
    """format_engine takes {"mixkit": id}; a URL (app music library) is downloaded and passed as a file."""
    if m.get("file"): return {"file": str(Path(m["file"]).resolve())}
    if m.get("url"):
        p = work / f"music_{m['id']}.mp3"
        if not p.exists(): urllib.request.urlretrieve(m["url"], p)
        return {"file": str(p)}
    return {"mixkit": int(m["mixkit"])}


def merge(paths):
    out, seen = {"base": None, "variants": []}, set()
    for p in paths:
        d = json.loads(Path(p).read_text()); out["base"] = out["base"] or d.get("base")
        for v in d["variants"]:
            if v["id"] not in seen: seen.add(v["id"]); out["variants"].append(v)
    return out


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--merge": print(json.dumps(merge(sys.argv[2:]), indent=1)); return
    ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--upload"); ap.add_argument("--limit", type=int, default=60); ap.add_argument("--only")
    ap.add_argument("--slice", help="k/N: this machine renders versions k, k+N, k+2N ... (Supercomputers: one slice per machine)")
    ap.add_argument("--list", action="store_true", help="print the version ids and exit (to plan the slices)")
    a = ap.parse_args(); base = json.loads(Path(a.base).read_text()); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"; work.mkdir(exist_ok=True)
    vs = matrix(base["hooks"], base["music"])
    if not base.get("broll"): vs = [v for v in vs if v["mode"] not in ("inset", "split", "clips")]   # no clean B-roll → no B-roll formats
    vs = vs[: a.limit]
    if a.only: vs = [v for v in vs if v["id"] in a.only.split(",")]
    if a.slice:
        k, n = (int(x) for x in a.slice.split("/")); vs = vs[k - 1::n]; done_path_name = f"variants_{k}of{n}.json"
    else: done_path_name = "variants.json"
    if a.list: print(json.dumps([v["id"] for v in vs])); return
    done_path = out / done_path_name
    done = json.loads(done_path.read_text())["variants"] if done_path.exists() else []
    have = {d["id"] for d in done}
    import format_engine
    job = {k: v for k, v in base.items() if k not in ("hooks", "music")}
    eng = format_engine.Engine(job)
    for v in vs:
        if v["id"] in have: continue
        v2 = {**v, "music": music_spec(v["music"], work)}
        f = out / f"{base.get('base', 'reel')}__{v['id']}.mp4"
        info = eng.render(v2, f, work)
        row = {"id": v["id"], "file": f.name, "hookText": " / ".join(x for x in v["hook"].values() if x), "attrs": {**v["attrs"], "cta": info.get("cta")},
               "inserts": [i["kind"] for i in info["inserts"] if i["dur"] or i["kind"] == "zoom"], "problems": info["problems"], "info": info}
        if a.upload:
            r = subprocess.run([sys.executable, str(TOOLS / "drive_upload.py"), "put", a.upload, str(f)], capture_output=True, text=True)
            import re
            m = re.search(r"https://drive.google.com/file/d/([A-Za-z0-9_-]+)/view", r.stdout + r.stderr)
            if m: row["driveId"] = m.group(1); f.unlink(missing_ok=True)
            else: print("upload failed:", (r.stdout + r.stderr)[-400:], file=sys.stderr)
        done.append(row)
        done_path.write_text(json.dumps({"base": base.get("base", "reel"), "variants": done}, indent=1))
        print(v["id"], row.get("driveId", "local"), row["problems"][:1], flush=True)
        for p in work.glob("a_*.wav"): p.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
