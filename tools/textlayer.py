#!/usr/bin/env python3
"""Exact on-screen text for vertical video: captions word by word + a 3-line headline, drawn with the real font FILES (no
font-name guessing), soft blurred drop shadows like the creator's own reels, placed with frame_map (never over eyes/mouth/
hands) and the Reels safe zone (safezone.py). Frames are piped as RGBA straight into ffmpeg's overlay.

Style (per brand, e.g. styles/brands/leadgetter.json — McKinlee, measured from her reels Dec 1):
{
 "caption":  {"font": "Montserrat-ExtraBold.ttf", "size": 70, "color": "#FFFFFF", "upper": false},
 "emphasis": {"font": "PlayfairDisplay-BlackItalic.ttf", "size": 84, "color": "#F9F6AF", "upper": true},
 "shadow":   {"dx": 0, "dy": 3, "blur": 5, "alpha": 0.5, "color": "#000000"},
 "headline": {"pre":  {"font": "Montserrat-Light.ttf", "size": 46, "color": "#FFFFFF", "shadow": false},
              "main": {"font": "PlayfairDisplay-BlackItalic.ttf", "size": 80, "color": "#F9F6AF", "upper": true, "fit": 0.86},
              "post": {"font": "Montserrat-Bold.ttf", "size": 50, "color": "#FFFFFF"}, "gap": 6, "y": "top"},
 "caption_y": "below_face" | "middle" | 0.62,   "pop": true
}
  from textlayer import Layer;  L = Layer(style, fm);  L.headline({...}, 0, 4);  L.captions(words, emph);  L.render_to(video, out, audio_args)
"""
import json, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOLS = Path(__file__).resolve().parent; FONTS = TOOLS / "fonts"; sys.path.insert(0, str(TOOLS))
import safezone

W, H, FPS = 1080, 1920, 30


def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=64)
def font(name, size): return ImageFont.truetype(str(FONTS / name), int(size))


@lru_cache(maxsize=2048)
def text_img(text, fname, size, color, shadow_json, max_w=0):
    """RGBA image of one line with its soft shadow (cached). Shrinks to max_w if given."""
    sh = json.loads(shadow_json) if shadow_json else None
    f = font(fname, size)
    if max_w:
        while size > 18 and ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f) > max_w: size -= 2; f = font(fname, size)
    l, t, r, b = f.getbbox(text); pad = (sh["blur"] * 3 + abs(sh["dx"]) + abs(sh["dy"]) + 4) if sh else 4
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if sh:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad - l + sh["dx"], pad - t + sh["dy"]), text, font=f, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(sh["blur"])).point(lambda v: int(v * sh["alpha"]))
        s = Image.new("RGBA", (w, h), rgb(sh.get("color", "#000000")) + (0,)); s.putalpha(m); im = Image.alpha_composite(im, s)
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=rgb(color) + (255,))
    return im, pad


class Layer:
    def __init__(self, style, fm=None, w=W, h=H, fps=FPS):
        self.st, self.fm, self.w, self.h, self.fps = style, fm, w, h, fps
        self.items = []      # (t0, t1, img, x, y, anim)
        self._ywin = {}
        self._reserved = []  # (t0, t1, box) text already placed (headline) that captions must not overlap

    def _shadow(self, spec):
        if spec.get("shadow") is False: return ""
        return json.dumps(spec.get("shadow") or self.st.get("shadow") or {"dx": 0, "dy": 3, "blur": 5, "alpha": 0.5})

    def line(self, text, spec, max_w=0):
        txt = text.upper() if spec.get("upper") else text
        return text_img(txt, spec["font"], spec["size"], spec.get("color", "#FFFFFF"), self._shadow(spec), max_w)

    def reserved(self, t0, t1):
        return [r for a, b, r in self._reserved if a < t1 and b > t0]

    def place_y(self, block_h, t0, t1, where):
        if isinstance(where, (int, float)): return int(self.h * where - block_h / 2)
        if self.fm:
            import frame_map
            return frame_map.place(self.fm, block_h, t0, t1, prefer={"top": "top", "middle": "middle", "below_face": "below_face"}.get(where, "top"),
                                   avoid=self.reserved(t0, t1))["box"][1]
        sx, sy, sw, sh = safezone.safe_rect("reels", self.w, self.h)
        return {"top": sy, "middle": sy + (sh - block_h) // 2, "below_face": int(self.h * 0.58)}.get(where, sy)

    def headline(self, hk, t0=0.0, t1=4.0, where=None):
        hs = self.st["headline"]; sx, sy, sw, sh = safezone.safe_rect("reels", self.w, self.h)
        lines = []
        for k in ("pre", "main", "post"):
            if hk.get(k): lines.append(self.line(hk[k], hs[k], int(sw * hs[k].get("fit", 0.96))))
        gap = hs.get("gap", 6); total = sum(im.height - 2 * p for im, p in lines) + gap * (len(lines) - 1)
        y = self.place_y(total + 24, t0, t1, where or hs.get("y", "top")) + 12      # 12 px breathing room inside the safe zone
        self._reserved.append((t0, t1, (sx, y - 40, sw, total + 110)))   # wide berth: captions never crowd the headline
        for im, p in lines:
            x = (self.w - im.width) // 2; self.items.append((t0, t1, im, x, y - p, "fade")); y += im.height - 2 * p + gap

    def captions(self, words, emph=frozenset(), where=None, min_dur=0.08):
        c, e = self.st["caption"], self.st.get("emphasis", self.st["caption"]); where = where or self.st.get("caption_y", "below_face")
        import re
        for i, wd in enumerate(words):
            end = min(words[i + 1]["s"], wd["e"] + 0.6) if i + 1 < len(words) else wd["e"] + 0.4
            if end - wd["s"] < min_dur: continue
            word = re.sub(r"[.,!?;:]+$", "", wd["w"].strip()); key = re.sub(r"[^a-z0-9']", "", word.lower())
            im, p = self.line(word, e if key in emph else c, int(self.w * 0.86))
            win = (int(wd["s"] // 3), bool(self.reserved(wd["s"], end)))   # one steady height per 3 s window (no jumping word to word)
            if win not in self._ywin: self._ywin[win] = self.place_y(int(max(c["size"], e["size"]) * 1.25), wd["s"], min(end + 3, wd["s"] + 3), where)
            y = self._ywin[win] + (int(max(c["size"], e["size"]) * 1.25) - (im.height - 2 * p)) // 2
            self.items.append((wd["s"], end, im, (self.w - im.width) // 2, y - p, "pop" if self.st.get("pop", True) else None))

    def add(self, t0, t1, im, x, y, anim=None): self.items.append((t0, t1, im, x, y, anim))

    def boxes(self):
        """Every placed item as {t0, t1, box} for frame_map.check / safezone.check."""
        out = []
        for a, b, im, x, y, _ in self.items:
            bb = im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox() or (0, 0, im.width, im.height)   # the letters, not the soft shadow
            out.append({"t0": a, "t1": b, "box": [x + bb[0], y + bb[1], bb[2] - bb[0], bb[3] - bb[1]], "what": "text"})
        return out

    def frame(self, t):
        fr = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0)); hit = False
        for t0, t1, im, x, y, anim in self.items:
            if not (t0 <= t < t1): continue
            hit = True; k = t - t0
            if anim == "pop" and k < 0.08:
                s = 0.86 + 0.14 * (k / 0.08); sm = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                fr.alpha_composite(sm, (x + (im.width - sm.width) // 2, y + (im.height - sm.height) // 2)); continue
            if anim == "fade" and (k < 0.15 or t1 - t < 0.15):
                a = min(1.0, k / 0.15, (t1 - t) / 0.15); im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            fr.alpha_composite(im, (x, y))
        return fr if hit else None

    def render_to(self, video, out, total, extra_inputs=(), filter_audio=None, vf_before="", crf=19):
        """Composite this layer over `video` (already 1080x1920) and write out. filter_audio: ffmpeg filter_complex audio part producing [a]."""
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{self.w}x{self.h}", "-r", str(self.fps), "-i", "-"]
        for x in extra_inputs: cmd += x
        v = f"[0:v]{vf_before + ',' if vf_before else ''}fps={self.fps},format=yuv420p[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
        fc = v + (";" + filter_audio if filter_audio else "")
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]" if filter_audio else "0:a?", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        blank = bytes(self.w * self.h * 4); n = int(total * self.fps) + 1
        for i in range(n):
            fr = self.frame(i / self.fps)
            try: p.stdin.write(fr.tobytes() if fr is not None else blank)
            except BrokenPipeError: break
        p.stdin.close(); p.wait()
        if p.returncode: raise SystemExit(f"ffmpeg failed for {out}")
        return out
