"""Check that the burned-in Chinese captions in a rendered clip match the phrase timings.

    python tools/zh_caption_qa.py <clip_dir> [--out caption_qa.png]

For every 词组 in timings.json: take the rendered frame at the middle of the phrase's caption window, compare the
white caption pixels in the caption band with the expected glyph mask of every phrase, and report the best match.
Also writes a strip image (one caption crop per phrase) so a person can eyeball the result.
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import post  # noqa: E402

clip = sys.argv[1]
out_png = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
tm = json.load(open(os.path.join(clip, "timings.json"), encoding="utf8"))
fps = 24
frames = sorted(glob.glob(os.path.join(clip, "frames", "*.png")))
W, H = Image.open(frames[0]).size
words, times = tm["words"], tm["times"]


def expected_mask(text):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    items, _ = post._layout(img, text, "word")
    d = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(d)
    for ln, x, y, font, track, sw in items:
        xs, _ = post._advances(font, ln, track)
        for ch, cx in zip(ln, xs):
            dr.text((x + cx, y), ch, font=font, anchor="ls", fill=(255, 255, 255, 255))
    return np.array(d)[:, :, 3] > 200


exp = {w: expected_mask(w) for w in set(words)}
y0, y1 = int(0.61 * H - 70), int(0.61 * H + 20)


def capmask(img):
    a = np.array(img.convert("RGB"))
    m = (a[:, :, 0] > 250) & (a[:, :, 1] > 250) & (a[:, :, 2] > 250)
    mm = np.zeros_like(m)
    mm[y0:y1] = m[y0:y1]
    return mm


ok, bad, picks = 0, [], []
for i, w in enumerate(words):
    t0 = times[i][0]
    t1 = times[i + 1][0] if i + 1 < len(words) else tm["duration"]
    fi = int(round((t0 + t1) / 2 * fps)) + 1
    if t1 - t0 < 0.2:                     # very short 词组: its first frames are still in the pop-in animation
        import math
        fi = int(math.ceil(t1 * fps - 1e-9))
    fi = min(max(fi, 1), len(frames))
    im = Image.open(os.path.join(clip, "frames", "%04d.png" % fi))
    cm = capmask(im)
    scores = {k: float((cm & v).sum()) / max(1, (cm | v).sum()) for k, v in exp.items()}
    best = max(scores, key=scores.get)
    if best == w:
        ok += 1
    else:
        bad.append((i, w, best, round(scores[w], 2), round(scores[best], 2)))
    picks.append((i, w, t0, t1, fi, im))
print("captions: %d/%d phrases matched their own frame (frames %d, %.2fs)" % (ok, len(words), len(frames), tm["duration"]))
for b in bad:
    print("  mismatch: w%d %r -> best %r (own %.2f, best %.2f)" % b)

if out_png:
    try:
        lf = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansSC-VF.ttf", 15)
        lf.set_variation_by_name("Bold")
    except Exception:
        lf = ImageFont.load_default()
    crop_h = int(120 * 0.5)
    lw = 130
    cols = 4
    rows = (len(picks) + cols - 1) // cols
    tw, th = W // 2, crop_h
    sheet = Image.new("RGB", (cols * (lw + tw), rows * (th + 4)), (22, 22, 26))
    for k, (i, w, t0, t1, fi, im) in enumerate(picks):
        tile = im.convert("RGB").crop((0, int(0.61 * H) - 85, W, int(0.61 * H) + 35)).resize((tw, th), Image.LANCZOS)
        x = (k % cols) * (lw + tw)
        y = (k // cols) * (th + 4)
        ImageDraw.Draw(sheet).text((x + 6, y + 10), "%s\n%.2fs" % (w, t0), font=lf, fill=(255, 220, 90))
        sheet.paste(tile, (x + lw, y))
    sheet.save(out_png)
    print("strip ->", out_png)
