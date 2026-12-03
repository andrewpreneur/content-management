#!/usr/bin/env python3
"""A 9:16 Instagram Story promo from a long video's edited intro (Andrew, Dec 3: "a short form story version that's just the
intro, with a headline caption in the regular Instagram style (white background, black text), the intro, and the blurred
background of it… for any video we do an edited intro for, on standby").

  python3 tools/intro_story.py intro.mp4 out.mp4 --headline "How Blake built a task manager inside GoHighLevel" [--max 59]

Layout (1080x1920): the intro, full width, a little below centre; behind it the same video scaled to fill, blurred and dimmed;
above it the headline in Instagram's native "text with background" look (each line on its own white rounded box, black bold
text, centred). The bottom third stays clear for the link sticker, which is added in the Instagram app (no API can add it).
Stories cap each video at 60 s, so the intro is cut at --max seconds with a short fade out."""
import argparse, json, re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONTS = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font(size):
    for f in FONTS:
        if Path(f).exists(): return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def wrap(text, fnt, maxw, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def caption_png(text, path, video_top):
    """Instagram's 'classic + background' text: one white rounded box per line, black text, centred."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    size = 66
    while True:
        f = font(size); lines = wrap(text, f, 860, d)
        # balance the lines (no lone word on the last line): the narrowest width that keeps the same number of lines
        lo = 300
        while lo < 860 and len(wrap(text, f, lo, d)) > len(lines): lo += 20
        lines = wrap(text, f, lo, d)
        if len(lines) <= 4 or size <= 44: break
        size -= 4
    asc, desc = f.getmetrics(); lh = asc + desc; padx, pady, r = 26, 14, 22
    block = len(lines) * (lh + pady * 2) - (len(lines) - 1) * 6
    y = max(120, video_top - 56 - block)
    for ln in lines:
        tw = d.textlength(ln, font=f); x0 = (W - tw) / 2 - padx; x1 = (W + tw) / 2 + padx
        d.rounded_rectangle([x0, y, x1, y + lh + pady * 2], radius=r, fill=(255, 255, 255, 255))
        d.text(((W - tw) / 2, y + pady), ln, font=f, fill=(0, 0, 0, 255))
        y += lh + pady * 2 - 6   # lines touch, like Instagram's joined boxes
    img.save(path)


def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type", "-of", "json", p]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return float(j["format"]["duration"]), v["width"], v["height"], any(s["codec_type"] == "audio" for s in j["streams"])


def bars(src, dur):
    """Letterbox / pillarbox bars baked into the intro (cinematic montages often have them): crop=w:h:x:y, or None."""
    seen = Counter()
    for t in (min(3, dur * 0.1), dur * 0.4, dur * 0.7):
        r = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{t:.2f}", "-t", "2", "-i", src, "-vf", "cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"],
                           capture_output=True, text=True)
        seen.update(re.findall(r"crop=(\d+:\d+:\d+:\d+)", r.stderr)[-3:])
    if not seen: return None
    cw, ch, cx, cy = map(int, seen.most_common(1)[0][0].split(":"))
    return (cw, ch, cx, cy)


def main():
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("out"); a.add_argument("--headline", required=True)
    a.add_argument("--start", type=float, default=0); a.add_argument("--max", type=float, default=59)
    o = a.parse_args()
    dur, w, h, audio = probe(o.src)
    length = max(1.0, min(o.max, dur - o.start))
    b = bars(o.src, dur)
    crop = ""
    if b and (b[0] < w - 8 or b[1] < h - 8) and b[0] > w * 0.5 and b[1] > h * 0.4:
        crop = f"crop={b[0]}:{b[1]}:{b[2]}:{b[3]},"; w, h = b[0], b[1]
    fg_h = round(W * h / w / 2) * 2
    top = (H - fg_h) // 2 + 40          # a little below centre: headline above, sticker room below
    with tempfile.TemporaryDirectory() as t:
        cap = f"{t}/cap.png"; caption_png(o.headline.strip(), cap, top)
        fade = max(0.0, length - 0.6)
        fc = (f"[0:v]{crop}split[a][b];[a]scale=-2:{H},crop={W}:{H},gblur=sigma=38,eq=brightness=-0.12:saturation=1.1[bg];"
              f"[b]scale={W}:{fg_h}[fg];[bg][fg]overlay=0:{top}[v1];[v1][1:v]overlay=0:0,format=yuv420p,"
              f"fade=t=out:st={fade:.2f}:d=0.6[v]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(o.start), "-t", f"{length:.2f}", "-i", o.src, "-i", cap, "-filter_complex", fc, "-map", "[v]"]
        if audio: cmd += ["-map", "0:a", "-af", f"afade=t=out:st={fade:.2f}:d=0.6", "-c:a", "aac", "-b:a", "160k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30", "-movflags", "+faststart", o.out]
        subprocess.run(cmd, check=True)
    print(json.dumps({"out": o.out, "seconds": round(length, 2), "videoTop": top, "videoHeight": fg_h, "cropped": crop.strip(",") or None}))


if __name__ == "__main__":
    sys.exit(main())
