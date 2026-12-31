"""Custom named cast: characters whose face is a pasted picture (assets/generated/faces/<face>.png).

    python tools/cast_custom.py faces            # rebuild the face PNGs from my-notes/custom_faces_src (1024x1024)
    python tools/cast_custom.py thumbs [--res 1400] [--samples 32]
                                                 # studio portrait of every custom character -> bounce/out/thumbs/
                                                 #   custom_<id>_full.png / _close.png + custom_cast_lineup.png

The roster lives in my-notes/cast_custom.json: id -> {name (the word the user says), avatar (bundled body/clothes),
face (decal name), src (the picture the face was made from)}. In a plan.json use the id as the actor key
("cast": {"yule": "red"}) and give the character its face in every beat it appears:
    {"who": "yule", "do": "face", "face": "yule", "at": 0}
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES = os.path.join(ROOT, "assets", "generated", "faces")
HEADS = os.path.join(ROOT, "assets", "generated", "heads")
ROSTER = os.path.join(ROOT, "my-notes", "cast_custom.json")
OUT = os.path.join(ROOT, "bounce", "out", "thumbs")


def roster():
    return json.load(open(ROSTER, encoding="utf8"))["cast"]


def _round_mask(size, radius_frac):
    """Anti-aliased rounded-square alpha mask (the head front is a rounded block, not a sharp square)."""
    ss = 4
    m = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size * ss - 1, size * ss - 1],
                                        radius=int(round(radius_frac * size * ss)), fill=255)
    return m.resize((size, size), Image.LANCZOS)


# ---- facial demeanour (神态) for picture heads: the picture stays, an overlay is painted on top ---------------
# face name (the engine's expression that a beat asks for) -> overlay kind. Variants are written to
# assets/generated/heads/<id>__<expression>.png; the renderer uses them instead of the plain picture.
OVERLAYS = {
    "blushing": "blush",
    "love": "love",
    "happy": "blush_soft", "joy": "blush_soft", "grin": "blush_soft",
    "cry": "tears", "sob": "tears", "teary": "tears", "sad": "tears",
    "worried": "sweat", "sus": "sweat", "confused": "sweat",
    "shock": "pale", "terror": "pale", "scream": "pale",
    "angry": "anger", "furious": "anger", "evil": "anger",
    "pain": "pain",
}
PINK = (255, 92, 108)


def _blob(im, cx, cy, rx, ry, color, alpha):
    """Soft radial blush patch (normalised coords 0..1)."""
    W, H = im.size
    yy, xx = np.ogrid[:H, :W]
    d = ((xx - cx * W) / (rx * W)) ** 2 + ((yy - cy * H) / (ry * H)) ** 2
    a = np.clip(1.0 - d, 0.0, 1.0) ** 0.8 * alpha
    layer = np.zeros((H, W, 4), np.uint8)
    layer[..., 0], layer[..., 1], layer[..., 2] = color
    layer[..., 3] = (a * 255).astype(np.uint8)
    return Image.alpha_composite(im, Image.fromarray(layer, "RGBA"))


def _tint(im, color, alpha):
    return Image.alpha_composite(im, Image.new("RGBA", im.size, tuple(color) + (int(255 * alpha),)))


def _heart(d, cx, cy, s, color):
    pts = []
    for k in range(60):
        t = 2 * math.pi * k / 60
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16.0, cy - y * s / 16.0))
    d.polygon(pts, fill=color)


def _overlay(im, kind):
    """Paint a demeanour overlay on the picture (im is RGBA, 1024x1024)."""
    W, H = im.size
    im = im.copy()
    if kind in ("blush", "love", "blush_soft"):
        strong = kind != "blush_soft"
        for cx in (0.285, 0.715):
            im = _blob(im, cx, 0.63, 0.135, 0.085, PINK, 0.72 if strong else 0.42)
        d = ImageDraw.Draw(im, "RGBA")
        if strong:                                  # little anime blush strokes  ///
            for cx in (0.285, 0.715):
                for dx in (-0.032, 0.0, 0.032):
                    x, y = cx * W + dx * W, 0.63 * H
                    d.line([(x - 0.013 * W, y + 0.026 * H), (x + 0.013 * W, y - 0.026 * H)],
                           fill=(226, 44, 66, 215), width=int(0.011 * W))
        if kind == "love":
            _heart(d, 0.14 * W, 0.24 * H, 0.055 * W, (255, 70, 110, 235))
            _heart(d, 0.86 * W, 0.18 * H, 0.045 * W, (255, 70, 110, 235))
            _heart(d, 0.80 * W, 0.33 * H, 0.028 * W, (255, 110, 140, 225))
    elif kind == "tears":
        d = ImageDraw.Draw(im, "RGBA")
        for cx in (0.335, 0.665):
            x, y = cx * W, 0.60 * H
            d.ellipse([x - 0.026 * W, y, x + 0.026 * W, y + 0.085 * H], fill=(120, 190, 255, 215))
            d.ellipse([x - 0.030 * W, y + 0.085 * H, x + 0.030 * W, y + 0.14 * H], fill=(120, 190, 255, 215))
            d.ellipse([x - 0.012 * W, y + 0.02 * H, x + 0.004 * W, y + 0.055 * H], fill=(235, 248, 255, 200))
        im = _blob(im, 0.5, 0.52, 0.30, 0.055, (255, 120, 120), 0.35)     # red nose / eye rims
    elif kind == "sweat":
        d = ImageDraw.Draw(im, "RGBA")
        x, y = 0.77 * W, 0.78 * H
        d.polygon([(x, y - 0.13 * H), (x + 0.055 * W, y - 0.02 * H), (x, y + 0.05 * H), (x - 0.055 * W, y - 0.02 * H)],
                  fill=(150, 210, 255, 225))
        d.ellipse([x - 0.055 * W, y - 0.065 * H, x + 0.055 * W, y + 0.05 * H], fill=(150, 210, 255, 225))
        d.ellipse([x - 0.028 * W, y - 0.02 * H, x - 0.008 * W, y + 0.02 * H], fill=(240, 250, 255, 210))
    elif kind == "pale":
        im = _tint(im, (170, 195, 235), 0.26)
        d = ImageDraw.Draw(im, "RGBA")
        for cx in (0.33, 0.67):                     # dark lines under the eyes
            d.line([(cx * W - 0.05 * W, 0.60 * H), (cx * W + 0.05 * W, 0.60 * H)], fill=(60, 70, 110, 150), width=int(0.012 * W))
    elif kind == "anger":
        im = _tint(im, (230, 40, 40), 0.14)
        d = ImageDraw.Draw(im, "RGBA")
        cx, cy, r = 0.80 * W, 0.20 * H, 0.062 * W
        for (x0, y0, x1, y1, s, e) in ((cx - 2 * r, cy - 2 * r, cx, cy, 0, 90), (cx, cy - 2 * r, cx + 2 * r, cy, 90, 180),
                                       (cx - 2 * r, cy, cx, cy + 2 * r, 270, 360), (cx, cy, cx + 2 * r, cy + 2 * r, 180, 270)):
            d.arc([x0, y0, x1, y1], s, e, fill=(225, 30, 45, 235), width=int(0.014 * W))
    elif kind == "pain":
        im = _tint(im, (230, 60, 60), 0.10)
        d = ImageDraw.Draw(im, "RGBA")
        x, y = 0.76 * W, 0.76 * H
        d.polygon([(x, y - 0.12 * H), (x + 0.05 * W, y - 0.02 * H), (x, y + 0.045 * H), (x - 0.05 * W, y - 0.02 * H)],
                  fill=(150, 210, 255, 220))
        d.ellipse([x - 0.05 * W, y - 0.06 * H, x + 0.05 * W, y + 0.045 * H], fill=(150, 210, 255, 220))
    return im


def faces():
    os.makedirs(FACES, exist_ok=True)
    os.makedirs(HEADS, exist_ok=True)
    for pid, c in roster().items():
        src = os.path.join(ROOT, c["src"])
        im = Image.open(src).convert("RGB")
        crop = c.get("crop")
        if crop:                                             # frame the face so the picture fills the whole face
            im = im.crop(tuple(crop))
        if im.size != (1024, 1024):
            im = im.resize((1024, 1024), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        # whole-head picture: the renderer shows it as a cube head (all 6 sides), so it stays a full opaque square
        im.save(os.path.join(HEADS, pid + ".png"))
        # demeanour variants: same picture + a painted overlay (blush, tears, sweat, ...) per expression name
        for expr, kind in OVERLAYS.items():
            ov = _overlay(im.convert("RGBA"), kind).convert("RGB")
            ov.save(os.path.join(HEADS, "%s__%s.png" % (pid, expr)))
        # face decal (used only when heads/<id>.png is absent): alpha-blended on the blocky head, rounded corners
        dec = im.convert("RGBA")
        if c.get("radius", 0.1) > 0:
            dec.putalpha(_round_mask(1024, float(c.get("radius", 0.1))))
        dec.save(os.path.join(FACES, pid + ".png"))
        print("head picture %s + face decal %s (%s) <- %s crop=%s" % (
            os.path.join(HEADS, pid + ".png"), os.path.join(FACES, pid + ".png"), c["name"], c["src"], crop))


def thumbs(res=1400, samples=32):
    sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
    import thumb
    C = roster()
    specs = {pid: dict(avatar=c["avatar"], face=c["face"], pose="rest", yaw=0.0) for pid, c in C.items()}
    st, order = thumb.bake(specs)
    thumb.run_blender(dict(mode="render", chars=st, joint_order=order, out=OUT, res=res, samples=samples,
                           engine="eevee"))
    # one sheet: every custom character, name under the picture
    ims = []
    for pid, c in C.items():
        p = os.path.join(OUT, "%s_full.png" % pid)
        if os.path.exists(p):
            ims.append((c["name"], Image.open(p).convert("RGBA")))
    if ims:
        h = max(im.size[1] for _, im in ims)
        pad, lab = 30, 70
        w = sum(int(im.size[0] * h / im.size[1]) for _, im in ims) + pad * (len(ims) + 1)
        sheet = Image.new("RGBA", (w, h + lab + pad), (245, 246, 250, 255))
        d = ImageDraw.Draw(sheet)
        try:
            f = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansSC-VF.ttf", 44)
            f.set_variation_by_name("Bold")
        except Exception:
            f = ImageFont.load_default()
        x = pad
        for name, im in ims:
            nw = int(im.size[0] * h / im.size[1])
            sheet.alpha_composite(im.resize((nw, h), Image.LANCZOS), (x, pad))
            tw = d.textlength(name, font=f)
            d.text((x + (nw - tw) / 2, h + pad + 8), name, font=f, fill=(30, 34, 44, 255))
            x += nw + pad
        out = os.path.join(OUT, "custom_cast_lineup.png")
        sheet.convert("RGB").save(out)
        print("lineup ->", out)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "thumbs"
    if mode == "faces":
        faces()
    else:
        r = int(sys.argv[sys.argv.index("--res") + 1]) if "--res" in sys.argv else 1400
        s = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 32
        thumbs(r, s)
