#!/usr/bin/env python3
"""Format engine: one talking-head video → many differently EDITED versions (Dec 1, Andrew: "variety in the format itself, not just
the captions: zoom ins / outs, jump cuts, cut to a full tan / white / black screen with text, B-roll full or small in the middle,
short clips with sound effects, an animated explainer after the hook ... 30-50 versions of one video").

Pipeline per version:  retention_pass plan → timeline (as filmed, or cold-open on the question) → picture blocks at every
pattern-interrupt point → brand captions + headline (textlayer.py, placed with frame_map.py, inside safezone.py) → voice +
music (ducked, -12 dB under the voice by default) + whooshes on the changes → MP4 + attributes for the trial engine.

Modes (format variety):
  th          talking head only; zoom changes at every interrupt (slow push, punch-in jump cuts, pull-out)
  cards       talking head + full-screen brand cards (tan / white / black) with the line she is saying
  inset       talking head + B-roll in a rounded frame in the middle over a dimmed, blurred her
  split       talking head + split screen (B-roll top, her bottom)
  clips       talking head + bursts of 3 quick B-roll cuts with whooshes
  anim        talking head + a drawn animation (gift box) after the hook + cards
  mix         all of the above in rotation
  story       no talking head at all: her voice over B-roll + cards (dramatic music)
Zoom: none | slow_in | slow_out | punch (alternating 1.0 / 1.18 at each cut) | punch_multi (1.0 → 1.12 → 1.24 steps)

  python3 tools/format_engine.py --job job.json --out OUT_DIR      (job: see make_job() / tools/one_to_fifty.py)
Animated cutaways (cartoon character, claymation / paper / miniature looks, animated explainer) are made WITH CODE by the agent
using our skills (favstash cartoon-character + animated-explainer + film-styles, HyperFrames, GSAP; see SOP 18 step 6b), rendered
to 9:16 MP4 and passed as job "anim_clips": [mp4...]; they replace the drawn gift-box animation. Never a 100% AI version of a real person talking (docs/ai-video-rules.md).
"""
import argparse, json, math, re, subprocess, sys, urllib.request
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

TOOLS = Path(__file__).resolve().parent; FONTS = TOOLS / "fonts"; ROOT = TOOLS.parent; sys.path.insert(0, str(TOOLS))
import safezone
from textlayer import Layer, text_img, font, rgb

W, H, FPS = 1080, 1920, 30
WHOOSH = ROOT / "vendor/motion-graphics/skills/sound-effects/sfx/kit/whoosh.ogg"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])
    return r


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


class Reader:
    """Sequential frames of [s, e) of a video at FPS, scaled to cover w x h (or a crop band first)."""
    def __init__(self, path, s, e, w=W, h=H, band=None):
        vf = []
        if band: vf.append(f"crop=iw:ih*{band[1] - band[0]:.4f}:0:ih*{band[0]:.4f}")
        vf += [f"scale={w}:{h}:force_original_aspect_ratio=increase", f"crop={w}:{h}", f"fps={FPS}"]
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s:.3f}", "-i", str(path), "-t", f"{max(0.05, e - s):.3f}", "-an",
                                   "-vf", ",".join(vf), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.last = np.zeros((h, w, 3), np.uint8)

    def next(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3: self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3).copy()
        return self.last

    def close(self):
        try: self.p.stdout.close(); self.p.kill()
        except Exception: pass


class TrackedReader:
    """B-roll that FOLLOWS its subject: native frames, a w:h crop window centred on the tracked face/person every frame,
    kept inside the text-free band, zoom capped (never the 200% blow-ups). Uses broll_scan's track."""
    MAX_ZOOM = 1.35

    def __init__(self, clip, s, e, w, h):
        self.c, self.w, self.h, self.t, self.dt = clip, w, h, s, 1.0 / FPS
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s:.3f}", "-i", str(clip["path"]), "-t", f"{max(0.05, e - s):.3f}", "-an",
                                   "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.last = np.zeros((h, w, 3), np.uint8); self.off = []

    def at(self, t):
        tr = self.c.get("track") or []
        if not tr: return 0.5, (self.c["band"][0] + self.c["band"][1]) / 2
        i = min(range(len(tr)), key=lambda k: abs(tr[k][0] - t)); return tr[i][1], tr[i][2]

    def next(self):
        b = self.p.stdout.read(1080 * 1920 * 3)
        if len(b) == 1080 * 1920 * 3:
            fr = np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)
            y0b, y1b = int(self.c["band"][0] * 1920), int(self.c["band"][1] * 1920)
            bh = y1b - y0b; ar = self.w / self.h
            ch = min(bh, int(1080 / ar)); cw = int(ch * ar)                     # biggest window of the slot's shape inside the band
            if cw > 1080: cw = 1080; ch = int(cw / ar)
            minw = int(self.w / self.MAX_ZOOM)                                   # never blow up more than MAX_ZOOM
            if cw < minw: cw = minw; ch = int(cw / ar)
            cx, cy = self.at(self.t)
            x0 = int(min(max(cx * 1080 - cw / 2, 0), 1080 - cw)); y0 = int(min(max(cy * 1920 - ch / 2, y0b), max(y0b, y1b - ch)))
            self.off.append(abs((x0 + cw / 2) / 1080 - cx) + abs((y0 + ch / 2) / 1920 - cy)); self.zoom = max(getattr(self, "zoom", 0), self.w / cw)
            self.last = cv2.resize(np.ascontiguousarray(fr[y0:y0 + ch, x0:x0 + cw]), (self.w, self.h), interpolation=cv2.INTER_AREA if cw >= self.w else cv2.INTER_LINEAR)
        self.t += self.dt
        return self.last

    def close(self):
        try: self.p.stdout.close(); self.p.kill()
        except Exception: pass


def zoom_frame(fr, z, cx, cy):
    if z <= 1.001: return fr
    cw, ch = int(W / z), int(H / z)
    x0 = int(min(max(cx - cw / 2, 0), W - cw)); y0 = int(min(max(cy - ch * 0.42, 0), H - ch))
    return cv2.resize(fr[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)


def card_img(kind, words, st, now):
    """Full-screen brand card that SHOWS THE WORDS AS SHE SAYS THEM: every word appears on the frame it is spoken (word
    timings from the transcript), lands with a small rise, the word being said is in the brand accent. words = [{w, s, e}]
    on the output timeline for this card only; now = output time."""
    c = st.get("cards", {}).get(kind, {"bg": "#D8B48F", "ink": "#1C1816"})
    acc = st.get("emphasis", {}).get("color", "#F9F6AF") if kind == "black" else c["ink"]
    im = Image.new("RGBA", (W, H), rgb(c["bg"]) + (255,))
    toks = [re.sub(r"[^\w'’?!.,-]", "", w["w"]).upper() for w in words]
    lines, cur, idx = [], [], []
    for k, tok in enumerate(toks):                       # wrap the WHOLE card's text once, so words never jump when the next one lands
        if cur and len(" ".join(toks[i] for i in cur + [k])) > 13: lines.append(cur); cur = []
        cur.append(k)
    if cur: lines.append(cur)
    spec = st["emphasis"]; sz = 132
    probe = ImageDraw.Draw(im)
    while sz > 60 and (max(probe.textlength(" ".join(toks[i] for i in ln), font=font(spec["font"], sz)) for ln in lines) > W - 180 or len(lines) * sz * 1.18 > H * 0.5): sz -= 6
    f = font(spec["font"], sz); lh = int(sz * 1.18); y0 = (H - len(lines) * lh) // 2
    for li, ln in enumerate(lines):
        full = " ".join(toks[i] for i in ln); x = (W - probe.textlength(full, font=f)) / 2
        for i in ln:
            w = words[i]
            if now < w["s"]: x += probe.textlength(toks[i] + " ", font=f); continue
            k = min(1.0, (now - w["s"]) / 0.05); speaking = w["s"] <= now < w["e"] + 0.05
            col = acc if speaking and kind != "black" else (rgb(spec.get("color", "#F9F6AF")) if kind == "black" else c["ink"])
            col = rgb(col) if isinstance(col, str) else col
            tim, p = text_img(toks[i], spec["font"], sz, "#%02x%02x%02x" % tuple(col), "", 0)
            if k < 1: tim = tim.copy(); tim.putalpha(tim.getchannel("A").point(lambda v, k=k: int(v * k)))
            im.alpha_composite(tim, (int(x - p), int(y0 + li * lh - p + (1 - ease(k)) * 14)))
            x += probe.textlength(toks[i] + " ", font=f)
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)


def gift_anim(t, dur, st, phrase):
    """Drawn animation: a gift box on her tan, the lid lifts, light comes out, the line lands. (Code cartoon; AI clips can replace it.)"""
    c = st.get("cards", {}).get("tan", {"bg": "#D8B48F", "ink": "#1C1816"})
    im = Image.new("RGBA", (W, H), rgb(c["bg"]) + (255,)); d = ImageDraw.Draw(im)
    k = ease(t / max(0.1, dur * 0.55)); cx, cy = W // 2, int(H * 0.50)
    for r in range(14):                                          # rays
        a = r / 14 * 2 * math.pi + t * 0.6; L = 520 * k
        d.polygon([(cx, cy - 60), (cx + L * math.cos(a - 0.06), cy - 60 + L * math.sin(a - 0.06)), (cx + L * math.cos(a + 0.06), cy - 60 + L * math.sin(a + 0.06))], fill=(249, 246, 175, int(120 * k)))
    bw, bh = 360, 300; bx, by = cx - bw // 2, cy - 40
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 18, fill=(28, 24, 22, 255))
    d.rectangle([cx - 22, by, cx + 22, by + bh], fill=(249, 246, 175, 255))
    lift = 170 * k; tilt = -18 * k
    lid = Image.new("RGBA", (bw + 60, 90), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
    ld.rounded_rectangle([0, 0, bw + 60, 90], 16, fill=(28, 24, 22, 255)); ld.rectangle([(bw + 60) // 2 - 22, 0, (bw + 60) // 2 + 22, 90], fill=(249, 246, 175, 255))
    lid = lid.rotate(tilt, resample=Image.BICUBIC, expand=True); im.alpha_composite(lid, (cx - lid.width // 2, int(by - 80 - lift)))
    if t > dur * 0.45:
        a = ease((t - dur * 0.45) / 0.4)
        tim, p = text_img(phrase.upper(), st["emphasis"]["font"], 96, c["ink"], "", W - 160)
        tim = tim.copy(); tim.putalpha(tim.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(tim, ((W - tim.width) // 2, int(H * 0.72)))
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)


def outro_img(t, st, cta, handle):
    """Clean end card: the video's own CTA if it has one ("comment GIFT"), else "follow for more" + the handle."""
    c = st.get("cards", {}).get("tan", {"bg": "#D8B48F", "ink": "#1C1816"})
    im = Image.new("RGBA", (W, H), rgb(c["bg"]) + (255,)); a = ease(t / 0.35)
    main, sub = (cta or "follow for more"), (handle or "")
    t1, p1 = text_img(main.upper(), st["emphasis"]["font"], 108, c["ink"], "", W - 180)
    y = int(H * 0.44) + int(40 * (1 - a))
    t1 = t1.copy(); t1.putalpha(t1.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(t1, ((W - t1.width) // 2, y - p1))
    if sub:
        t2, p2 = text_img(sub, st["caption"]["font"], 56, c["ink"], "", W - 200)
        t2 = t2.copy(); t2.putalpha(t2.getchannel("A").point(lambda v: int(v * ease((t - 0.25) / 0.35)))); im.alpha_composite(t2, ((W - t2.width) // 2, y + t1.height - 2 * p1 + 30 - p2))
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)


def find_cta(words):
    """'comment GIFT', 'DM me X', 'link in bio' said in the video → the end card repeats it."""
    import re
    txt = " ".join(w["w"] for w in words[-60:]).lower()
    m = re.search(r"\b(comment|dm me|type)\s+[\"']?([a-z0-9]+)", txt)
    if m: return f"{'comment' if m.group(1) != 'dm me' else 'DM me'} {m.group(2).upper()}"
    if "link in" in txt and "bio" in txt: return "link in bio"
    return None


def rounded(fr, r=36):
    m = np.zeros(fr.shape[:2], np.uint8); h, w = m.shape
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for x, y in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (x, y), r, 255, -1)
    return m


class Engine:
    def __init__(self, job):
        self.j = job; self.st = json.loads(Path(job["style"]).read_text()); self.fm = json.loads(Path(job["frame_map"]).read_text())
        self.ret = json.loads(Path(job["retention"]).read_text()); self.tx = json.loads(Path(job["transcript"]).read_text())
        self.broll = job.get("broll", [])          # [{"path", "band": [y0, y1] (fraction, no burned-in text), "s", "e"}]
        fc = [f["faces"][0]["box"] for f in self.fm["frames"] if f["faces"]]
        self.face_c = (int(np.median([b[0] + b[2] / 2 for b in fc])), int(np.median([b[1] + b[3] / 2 for b in fc]))) if fc else (W // 2, H // 3)

    # ---------------------------------------------------------------- timeline
    def timeline(self, open_kind):
        rngs = self.ret["opens"].get(open_kind) or self.ret["opens"]["start"]
        segs, o = [], 0.0
        for s, e in rngs: segs.append((s, e, o)); o += e - s
        return segs, o

    def out_words(self, segs):
        words = [w for s in self.tx["segments"] for w in s["words"]]; out = []
        for s, e, o in segs:
            for w in words:
                if w["s"] >= s - 0.02 and w["e"] <= e + 0.05: out.append({"w": w["w"], "s": w["s"] - s + o, "e": w["e"] - s + o})
        return out

    def src_time(self, segs, t):
        for seg in segs:
            s, e, o = seg
            if o <= t < o + (e - s): return s + (t - o), seg
        s, e, o = segs[-1]; return min(e, s + t - o), segs[-1]

    # ---------------------------------------------------------------- inserts
    def inserts(self, segs, total, mode, seed):
        cuts = []
        if len(segs) > 1: cuts.append(segs[1][2])                                  # the jump from cold open into the start
        base = segs[-1][2]
        cuts += [c + base for c in self.ret["interrupts"]]
        cuts = sorted(c for c in cuts if 1.0 < c < total - 2.0)
        if not self.broll and mode in ("inset", "split", "clips"): mode = "cards"
        cycle = {"th": ["zoom"], "cards": ["card", "zoom"], "inset": ["inset", "zoom"], "split": ["split", "zoom"], "clips": ["clips", "zoom"],
                 "anim": ["anim", "card", "zoom", "card"], "mix": (["card", "inset", "zoom", "split", "clips", "anim", "card", "zoom"] if self.broll else ["card", "zoom", "anim", "card", "zoom"]),
                 "story": ["broll", "card"]}[mode]
        cards = ["tan", "white", "black"]; out = []
        sent = self.ret["sentences"]
        for k, c in enumerate(cuts):
            kind = cycle[(k + seed) % len(cycle)]
            if kind == "anim" and any(i["kind"] == "anim" for i in out): kind = "card"
            nxt = cuts[k + 1] if k + 1 < len(cuts) else total
            dur = min(2.6 if kind in ("card", "anim") else 3.0, nxt - c - 0.4) if kind != "zoom" else 0
            if mode == "story": dur = nxt - c
            st, _ = self.src_time(segs, c + 0.3)
            phrase = next((x["key"] for x in sent if x["s"] <= st + 0.5 <= x["e"] + 0.3 and x.get("key")), None) or next((x["key"] for x in sent if x["s"] >= st and x.get("key")), "")
            out.append({"t": c, "dur": max(0, dur), "kind": kind, "card": cards[(k + seed) % 3], "phrase": phrase, "broll": (k + seed) % max(1, len(self.broll))})
        # never open on B-roll: the first seconds are always her (the hook)
        return out

    def zoom_at(self, t, zoom, cuts, total):
        if zoom == "slow_in": return 1.0 + 0.16 * t / total
        if zoom == "slow_out": return 1.16 - 0.16 * t / total
        k = sum(1 for c in cuts if c <= t)
        if zoom == "punch": return 1.0 if k % 2 == 0 else 1.18
        if zoom == "punch_multi": return [1.0, 1.12, 1.24][k % 3]
        return 1.0

    # ---------------------------------------------------------------- render
    def render(self, v, out, work):
        segs, total = self.timeline(v.get("open", "start"))
        mode, zoom = v.get("mode", "th"), v.get("zoom", "none")
        ins = self.inserts(segs, total, mode, v.get("seed", 0)); cuts = [i["t"] for i in ins]
        words = self.out_words(segs)
        speech_end = total; out_len = float(v.get("outro_s", 2.2)) if v.get("outro", True) else 0.0
        cta = v.get("cta") or find_cta([w for s_ in self.tx["segments"] for w in s_["words"]]); handle = self.j.get("handle")
        total = speech_end + out_len
        import os
        if os.environ.get("FE_MAX_S"): total = min(total, float(os.environ["FE_MAX_S"]))
        # frame map on the OUTPUT timeline (faces only where her face is on screen, scaled by the zoom)
        fm = {"w": W, "h": H, "preset": "reels", "frames": []}
        src_frames = self.fm["frames"]
        for i in range(int(speech_end * 2)):
            t = i / 2; blk = next((x for x in ins if x["dur"] and x["t"] <= t < x["t"] + x["dur"]), None)
            if mode == "story" or (blk and blk["kind"] in ("card", "anim", "broll", "clips")): fm["frames"].append({"t": t, "faces": [], "hands": []}); continue
            st_, _ = self.src_time(segs, t); f = min(src_frames, key=lambda f: abs(f["t"] - st_))
            z = self.zoom_at(t, zoom, cuts, total); cx, cy = self.face_c
            sc = lambda b: [int((b[0] - cx) * z + W / 2), int((b[1] - cy) * z + H * 0.42 + (cy - H * 0.42) * 0), int(b[2] * z), int(b[3] * z)] if z > 1.001 else b
            faces = [{**fc, "box": sc(fc["box"]), "eyeL": sc(fc["eyeL"]), "eyeR": sc(fc["eyeR"]), "mouth": sc(fc["mouth"])} for fc in f["faces"][:1]]
            if blk and blk["kind"] == "split": faces = [{**fc, "box": [fc["box"][0], fc["box"][1] // 2 + H // 2, fc["box"][2] // 2, fc["box"][3] // 2], "eyeL": [0, 0, 0, 0], "eyeR": [0, 0, 0, 0], "mouth": [0, 0, 0, 0]} for fc in faces]
            fm["frames"].append({"t": t, "faces": faces, "hands": [{"box": sc(h["box"])} for h in f["hands"]] if not blk else []})
        fm["frames"] += [{"t": speech_end + k / 2, "faces": [], "hands": []} for k in range(int(out_len * 2) + 1)]
        L = Layer(self.st, fm)
        hk = v.get("hook")
        if hk: L.headline(hk, 0, speech_end if v.get("hold") == "all" else min(speech_end, float(v.get("hold", 3.5))))
        card_spans = [(x["t"], x["t"] + x["dur"]) for x in ins if x["kind"] in ("card", "anim") and x["dur"]]
        if v.get("captions", True):
            cw = []
            for w in words:
                if any(a - 0.05 <= w["s"] < b for a, b in card_spans): continue
                nxt = min([a for a, b in card_spans if a > w["s"]] + [speech_end])
                cw.append({**w, "e": min(w["e"], nxt - 0.02)})
            L.captions(cw, frozenset(h.lower() for h in self.j.get("highlight", [])))
        audio = self.audio(segs, total, ins, v, work, speech_end)
        # picture
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
               "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        main = None; cur_seg = None; extra = None; extra_key = None
        n = int(total * FPS)
        card_cache = {}
        for i in range(n):
            t = i / FPS
            if t >= speech_end:                                        # clean outro / CTA end card
                enc.stdin.write(np.ascontiguousarray(outro_img(t - speech_end, self.st, cta, handle)).tobytes()); continue
            st_, seg = self.src_time(segs, t)
            if seg is not cur_seg:
                if main: main.close()
                main = Reader(self.j["video"], st_, seg[1]); cur_seg = seg
            fr = main.next()
            blk = next((x for x in ins if x["dur"] and x["t"] <= t < x["t"] + x["dur"]), None)
            if mode == "story" and blk is None and t < (cuts[0] if cuts else 3.0): blk = None
            if blk and blk["kind"] == "anim" and self.j.get("anim_clips"):
                key = (id(blk), "anim")
                if extra_key != key:
                    if extra: extra.close()
                    clips = self.j["anim_clips"]; c = clips[(v.get("seed", 0) + int(blk["t"])) % len(clips)]
                    extra = Reader(c, 0, blk["dur"] + 0.2); extra.kind = "anim"; extra_key = key
            if blk and blk["kind"] in ("inset", "split", "clips", "broll"):
                key = (id(blk), blk["kind"])
                if extra_key != key:
                    if extra:
                        if getattr(extra, "blk", None) is not None: extra.blk["maxZoom"] = round(getattr(extra, "zoom", 1.0), 2)
                        extra.close()
                    b = self.broll[blk["broll"] % len(self.broll)] if self.broll else None
                    if b:
                        bw, bh = {"inset": (920, 700), "split": (W, H // 2), "clips": (W, 820), "broll": (W, H)}[blk["kind"]]
                        wins = [w_ for w_ in (b.get("windows") or [[b.get("s", 0.5), b.get("e", 6)]]) if w_[1] - w_[0] >= min(blk["dur"], 2.0)] or [[b.get("s", 0.5), b.get("e", 6)]]
                        w_ = wins[int(blk["t"]) % len(wins)]; start = w_[0] + max(0.0, ((w_[1] - w_[0]) - blk["dur"]) / 2)
                        extra = TrackedReader(b, start, start + blk["dur"] + 0.2, bw, bh) if b.get("track") else Reader(b["path"], start, start + blk["dur"] + 0.2, bw, bh, b.get("band"))
                        extra.kind = blk["kind"]; extra.blk = blk
                    else: extra = None
                    extra_key = key
            z = self.zoom_at(t, zoom, cuts, total)
            if mode != "story": fr = zoom_frame(fr, z, *self.face_c)
            pic = fr
            if blk:
                k = t - blk["t"]
                if blk["kind"] == "card":
                    cw = blk.setdefault("_words", [w for w in words if blk["t"] - 0.05 <= w["s"] < blk["t"] + blk["dur"]])
                    pic = card_img(blk["card"], cw, self.st, t) if cw else card_img(blk["card"], [{"w": blk["phrase"] or "", "s": blk["t"], "e": blk["t"] + blk["dur"]}], self.st, t)
                elif blk["kind"] == "anim" and extra and getattr(extra, "kind", "") == "anim": pic = extra.next()
                elif blk["kind"] == "anim": pic = gift_anim(k, blk["dur"], self.st, self.j.get("core_line") or self.ret["sentences"][0].get("key") or blk["phrase"])
                elif blk["kind"] == "inset" and extra:
                    bg = cv2.GaussianBlur(cv2.resize(fr, (W // 4, H // 4)), (0, 0), 6); bg = (cv2.resize(bg, (W, H)) * 0.55).astype(np.uint8)
                    e = extra.next(); s = 0.9 + 0.1 * ease(k / 0.25); ew, eh = int(e.shape[1] * s), int(e.shape[0] * s); e2 = cv2.resize(e, (ew, eh))
                    m = rounded(e2); x0, y0 = (W - ew) // 2, (H - eh) // 2 - 40
                    roi = bg[y0:y0 + eh, x0:x0 + ew]; roi[m > 0] = e2[m > 0]; pic = bg
                elif blk["kind"] == "split" and extra:
                    e = extra.next(); bottom = cv2.resize(fr, (W, H))[int(H * 0.18):int(H * 0.18) + H // 2]
                    pic = np.vstack([e, bottom]); cv2.line(pic, (0, H // 2), (W, H // 2), (249, 246, 175), 6)
                elif blk["kind"] == "clips" and extra:
                    e = extra.next(); bg = np.full((H, W, 3), 12, np.uint8); seg_i = int(k / 0.6)
                    if seg_i % 2: e = cv2.flip(e, 1)
                    y0 = (H - e.shape[0]) // 2; bg[y0:y0 + e.shape[0]] = e; pic = bg
                elif blk["kind"] == "broll" and extra:
                    pic = extra.next()

            ov = None if (blk and blk["kind"] in ("card", "anim")) else L.frame(t)
            if ov is not None:
                bb = ov.getchannel("A").getbbox()
                if bb:
                    x0, y0, x1, y1 = bb; o = np.asarray(ov.crop(bb)); a = o[:, :, 3:4].astype(np.float32) / 255.0
                    pic = pic.copy(); pic[y0:y1, x0:x1] = (pic[y0:y1, x0:x1].astype(np.float32) * (1 - a) + o[:, :, 2::-1].astype(np.float32) * a).astype(np.uint8)
            enc.stdin.write(np.ascontiguousarray(pic).tobytes())
        enc.stdin.close(); enc.wait()
        if main: main.close()
        if extra:
            if getattr(extra, "blk", None) is not None: extra.blk["maxZoom"] = round(getattr(extra, "zoom", 1.0), 2)
            extra.close()
        probs = []
        try:
            import frame_map; probs = frame_map.check(fm, L.boxes())
        except Exception as ex: probs = [{"problem": f"check failed: {ex}"}]
        return {"total": round(total, 2), "cta": cta or "follow for more", "inserts": [{**{k: x[k] for k in ("t", "dur", "kind", "card", "phrase")}, **({"maxZoom": x["maxZoom"]} if "maxZoom" in x else {})} for x in ins],
                "cards": [{"t": x["t"], "dur": x["dur"], "words": [{"w": w["w"], "s": round(w["s"], 2)} for w in x.get("_words", [])]} for x in ins if x["kind"] == "card"],
                "problems": probs[:5]}

    def audio(self, segs, total, ins, v, work, speech_end=None):
        out = work / f"a_{v['id']}.wav"; inputs, parts = [], []
        for k, (s, e, o) in enumerate(segs):
            inputs += ["-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(self.j["video"])]; parts.append(f"[{k}:a]")
        n = len(segs); fc = f"{''.join(parts)}concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5,apad=whole_dur={total:.3f},asplit=2[vo][sc]"
        mus = v.get("music"); idx = n
        if mus:
            if mus.get("file"): p = Path(mus["file"])
            else:
                p = work / f"mixkit_{mus['mixkit']}.mp3"
                if not p.exists(): urllib.request.urlretrieve(f"https://assets.mixkit.co/music/{mus['mixkit']}/{mus['mixkit']}.mp3", p)
            inputs += ["-stream_loop", "-1", "-i", str(p)]; db = float(v.get("musicDb", -12))
            fc += f";[{idx}:a]atrim=0:{total:.3f},loudnorm=I={-14 + db}:TP=-3,afade=t=in:d=0.5,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[mu];[mu][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[duck]"
            idx += 1; mix = ["[vo]", "[duck]"]
        else: fc += ";[sc]anullsink"; mix = ["[vo]"]
        wh = [x for x in ins if x["kind"] in ("card", "inset", "split", "clips", "anim", "broll") and x["dur"]] if v.get("sfx", True) else []
        if wh and WHOOSH.exists():
            for k, x in enumerate(wh):
                inputs += ["-i", str(WHOOSH)]; ms = max(0, int(x["t"] * 1000) - 120)
                fc += f";[{idx}:a]volume=0.35,adelay={ms}|{ms}[w{k}]"; mix.append(f"[w{k}]"); idx += 1
        fc += f";{''.join(mix)}amix=inputs={len(mix)}:duration=longest:normalize=0,alimiter=limit=0.79:level=false,atrim=0:{total:.3f}[a]"
        run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[a]", "-ar", "48000", str(out)])
        return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--job", required=True); ap.add_argument("--out", required=True); ap.add_argument("--only")
    a = ap.parse_args(); job = json.loads(Path(a.job).read_text()); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"; work.mkdir(exist_ok=True); eng = Engine(job); res = []
    for v in job["versions"]:
        if a.only and v["id"] not in a.only.split(","): continue
        f = out / f"{job.get('base', 'reel')}__{v['id']}.mp4"; info = eng.render(v, f, work)
        res.append({"id": v["id"], "file": f.name, "info": info}); print(f, json.dumps(info["problems"]), flush=True)
    (out / "render.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
