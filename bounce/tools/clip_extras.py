"""Per-clip finishing touches applied to the joined frames after captions are burned (called by story_render.py when
<clip>/extras.json exists). All times are seconds of the clip timeline.

extras.json = {"tail": 0.8 (optional, appended black end-card seconds),
               "music_offset": 0.0 (optional, where the BGM file starts in this clip),
               "ops": [ {"op": "card", "t0": .., "t1": .., "lines": [{"text": "第一局 · 云顶之弈", "size": 0.09,
                          "color": "#FFD21E", "y": 0.30}], "pop": 0.12, "fade": 0.12, "box": null},
                        {"op": "montage", "sources": [{"clip": "07_guaba_tft", "frame0": 123, "count": 22}, ...]},
                        {"op": "white_fade", "t0": .., "t1": .., "a0": 0.0, "a1": 0.85},
                        {"op": "pulse", "t0": .., "t1": .., "amount": 0.03} (small zoom punch, optional) ],
               "tail_card": {"text": "今天，你喊瓜巴了吗？", "color": "#FFFFFF", "size": 0.062}}
"""
import glob
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIPS = os.path.join(ROOT, "bounce", "clips")
WINF = os.environ.get("WINDIR", r"C:\Windows") + r"\Fonts"
_FONTS = {}


def _font(px):
    key = int(px)
    if key not in _FONTS:
        f = None
        for path, var in ((os.path.join(WINF, "NotoSansSC-VF.ttf"), "Black"),
                          (os.path.join(ROOT, "assets", "fonts", "NotoSansSC-VF.ttf"), "Black"),
                          (os.path.join(WINF, "msyhbd.ttc"), None), (os.path.join(WINF, "simhei.ttf"), None)):
            if not os.path.exists(path):
                continue
            try:
                f = ImageFont.truetype(path, key)
                if var:
                    try:
                        f.set_variation_by_name(var)
                    except Exception:
                        try:
                            f.set_variation_by_axes([900])
                        except Exception:
                            pass
                break
            except Exception:
                f = None
        _FONTS[key] = f
    return _FONTS[key]


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _text_layer(W, H, lines, scale=1.0):
    """-> RGBA layer with the lines centred on the frame (each line has text, size (of W), color, y (fraction of H))."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for ln in lines:
        px = max(8, int(round(ln.get("size", 0.08) * W * scale)))
        f = _font(px)
        if f is None:
            continue
        text = ln["text"]
        col = _hex(ln.get("color", "#FFFFFF"))
        stroke = max(2, int(round(px * ln.get("stroke", 0.11))))
        y = ln.get("y", 0.3) * H
        x = ln.get("x", 0.5) * W
        # shadow
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        ds.text((x + stroke * 0.5, y + stroke * 1.1), text, font=f, anchor="mm", fill=(0, 0, 0, 150),
                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        layer = Image.alpha_composite(layer, sh.filter(ImageFilter.GaussianBlur(max(1.5, stroke * 0.9))))
        d = ImageDraw.Draw(layer)
        d.text((x, y), text, font=f, anchor="mm", fill=col + (255,), stroke_width=stroke,
               stroke_fill=(0, 0, 0, 255))
    return layer


def _draw_card(img, op, t):
    W, H = img.size
    dur = max(1e-6, op["t1"] - op["t0"])
    lt = t - op["t0"]
    scale = 1.0
    pop = op.get("pop", 0.0)
    if pop and lt < pop:
        u = max(0.0, lt / pop)
        scale = 0.72 + 0.36 * (1 - (1 - u) ** 2)          # overshoot to ~1.08
        if u > 0.75:
            scale = 1.08 - 0.08 * (u - 0.75) / 0.25
    fade = op.get("fade", 0.0)
    alpha = 1.0
    if fade:
        alpha = min(1.0, lt / fade, (op["t1"] - t) / fade)
        alpha = max(0.0, min(1.0, alpha))
    layer = _text_layer(W, H, op["lines"], scale)
    if op.get("box"):
        bx = op["box"]
        # bounding box of the rendered text + padding -> rounded translucent plate behind it
        bb = layer.getchannel("A").getbbox()
        if bb:
            pad = int(0.035 * W)
            x0, y0, x1, y1 = bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad
            plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(plate).rounded_rectangle([x0, y0, x1, y1], radius=int(0.035 * W),
                                                    fill=_hex(bx.get("color", "#000000")) + (int(255 * bx.get("alpha", 0.72)),),
                                                    outline=_hex(bx.get("outline", "#FFD21E")) + (230,) if bx.get("outline") else None,
                                                    width=max(2, int(0.006 * W)))
            layer = Image.alpha_composite(plate, layer)
    if op.get("shake"):
        dx = int(round(op["shake"] * W * math.sin(lt * 70.0) * max(0.0, 1 - lt / max(0.2, dur * 0.6))))
        if dx:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sh.paste(layer, (dx, 0))
            layer = sh
    if alpha < 0.999:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    return Image.alpha_composite(img, layer)


def _load_frame(path, size):
    im = Image.open(path).convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return im


def apply(fdir, clip, spec, fps):
    """Modify the frames in fdir in place; returns the appended tail length in seconds."""
    W, H = Image.open(sorted(glob.glob(os.path.join(fdir, "*.png")))[0]).size
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    ops = spec.get("ops", [])
    cards = [o for o in ops if o["op"] == "card"]
    fades = [o for o in ops if o["op"] == "white_fade"]
    monts = [o for o in ops if o["op"] == "montage"]
    blacks = [o for o in ops if o["op"] == "black"]
    # montage: sequential target frames starting at t0
    mont_src = {}
    for m in monts:
        n = int(round(m.get("t0", 0.0) * fps)) + 1          # file numbers are 1-based (0001 = t 0)
        for src in m["sources"]:
            sdir = os.path.join(CLIPS, src["clip"], "frames")
            for k in range(src["count"]):
                mont_src[n] = os.path.join(sdir, "%04d.png" % (src["frame0"] + k))
                n += 1
    # append tail frames first (numbering continues)
    tail = float(spec.get("tail", 0.0))
    tail_n = int(round(tail * fps))
    if tail_n > 0:
        last = int(os.path.basename(files[-1])[:-4])
        tc = spec.get("tail_card", {"text": "", "color": "#FFFFFF", "size": 0.06})
        base = Image.new("RGB", (W, H), (0, 0, 0))
        if tc.get("text"):
            layer = _text_layer(W, H, [dict(text=tc["text"], size=tc.get("size", 0.06), color=tc.get("color", "#FFFFFF"), y=0.47, stroke=0.06)])
            base = Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")
            if tc.get("sub"):
                base = Image.alpha_composite(base.convert("RGBA"), _text_layer(W, H, [dict(text=tc["sub"], size=tc.get("sub_size", 0.03), color=tc.get("sub_color", "#9CA3AF"), y=0.56, stroke=0.04)])).convert("RGB")
        for k in range(tail_n):
            base.save(os.path.join(fdir, "%04d.png" % (last + 1 + k)))
    changed = 0
    for path in files:
        n = int(os.path.basename(path)[:-4])
        t = (n - 1) / fps
        is_m = n in mont_src
        live_c = [c for c in cards if c["t0"] - 1e-6 <= t < c["t1"]]
        live_f = []
        for f in fades:
            if f["t0"] - 1e-6 <= t < f["t1"]:
                u = (t - f["t0"]) / max(1e-6, f["t1"] - f["t0"])
                live_f.append(f.get("a0", 0.0) + (f.get("a1", 0.0) - f.get("a0", 0.0)) * u)
        live_b = any(b["t0"] - 1e-6 <= t < b["t1"] for b in blacks)
        if not (is_m or live_c or live_f or live_b):
            continue
        if live_b:
            img = Image.new("RGB", (W, H), (0, 0, 0))
        else:
            img = _load_frame(mont_src[n], (W, H)) if is_m else Image.open(path).convert("RGB")
        base = img.convert("RGBA")
        for c in live_c:
            base = _draw_card(base, c, t)
        img = base.convert("RGB")
        if live_f:
            a = max(0.0, min(1.0, sum(live_f)))
            if a > 0.001:
                img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), a)
        img.save(path)
        changed += 1
    print("extras: %d frames touched, %d montage frames, tail %d frames" % (changed, len(mont_src), tail_n), flush=True)
    return tail
