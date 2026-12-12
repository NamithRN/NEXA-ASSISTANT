#!/usr/bin/env python3
"""
NEXA — README animation generator.

Builds the two animated GIFs used by the README:

    assets/nexa-hero.gif      drifting neural network + gradient wordmark
    assets/install-demo.gif   a beginner-friendly "typing" install terminal

Why GIFs? GitHub strips animation out of SVGs, but it plays GIFs everywhere,
including the mobile app. So the README animations are generated, not recorded.

Usage:
    pip install Pillow
    python assets/generate_animations.py

Everything is drawn deterministically, so re-running produces the same output.
"""

from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --------------------------------------------------------------------------
# Brand palette (kept in sync with nexa.py)
# --------------------------------------------------------------------------
BG        = (11, 15, 25)      # #0B0F19
PANEL     = (17, 24, 39)      # #111827
PANEL_2   = (13, 18, 32)
STROKE    = (31, 41, 55)      # #1F2937
TEXT      = (243, 244, 246)   # #F3F4F6
MUTED     = (156, 163, 175)   # #9CA3AF
DIM       = (107, 114, 128)
BLUE      = (96, 165, 250)    # #60A5FA
INDIGO    = (129, 140, 248)   # #818CF8
PURPLE    = (167, 139, 250)   # #A78BFA
PINK      = (244, 114, 182)   # #F472B6
GREEN     = (126, 231, 135)   # #7EE787
GRADIENT  = [BLUE, INDIGO, PURPLE, PINK]

HERE = Path(__file__).resolve().parent

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts",
    "/System/Library/Fonts/Supplemental",
    "C:/Windows/Fonts",
]


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a TTF by file name, searching a few common font directories."""
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError(
        f"{name} not found. Install the DejaVu fonts (e.g. `apt install "
        "fonts-dejavu-core`) or edit FONT_DIRS in this script."
    )


MONO   = "DejaVuSansMono.ttf"
MONO_B = "DejaVuSansMono-Bold.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS   = "DejaVuSans.ttf"


# --------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------
def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def gradient_color(t, stops=GRADIENT):
    """Sample a multi-stop gradient at position t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    if len(stops) == 1:
        return stops[0]
    scaled = t * (len(stops) - 1)
    i = min(int(scaled), len(stops) - 2)
    return mix(stops[i], stops[i + 1], scaled - i)


def radial_glow(size, center, radius, color, strength=1.0):
    """Soft radial light, drawn as cheap concentric rings."""
    w, h = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 40
    for i in range(steps, 0, -1):
        t = i / steps
        r = radius * t
        a = int(strength * 26 * (1 - t) ** 1.6)
        if a <= 0:
            continue
        d.ellipse([center[0] - r, center[1] - r, center[0] + r, center[1] + r],
                  fill=color + (a,))
    return layer


def vignette(size, strength=0.65):
    """Darkened corners; returns an RGBA layer to composite over the scene."""
    mask = Image.radial_gradient("L").resize(size, Image.Resampling.BILINEAR)
    alpha = mask.point(lambda v: int(v * 0.55 * strength))
    layer = Image.new("RGBA", size, (0, 0, 0, 255))
    layer.putalpha(alpha)
    return layer


def gradient_text(img, xy, text, fnt, stops=GRADIENT, anchor="la", tracking=0):
    """Draw text filled with a gradient that spans the glyphs' own bounding box."""
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)

    if tracking:
        total = sum(md.textlength(ch, font=fnt) + tracking for ch in text) - tracking
        x = (w - total) / 2 if anchor.startswith("m") else xy[0]
        for ch in text:
            md.text((x, xy[1]), ch, font=fnt, fill=255, anchor="l" + anchor[1])
            x += md.textlength(ch, font=fnt) + tracking
    else:
        md.text(xy, text, font=fnt, fill=255, anchor=anchor)

    bbox = mask.getbbox() or (0, 0, w, h)
    x0, x1 = bbox[0], max(bbox[0] + 1, bbox[2])
    grad = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(grad)
    for x in range(w):
        t = (x - x0) / (x1 - x0)
        gd.line([(x, 0), (x, h)], fill=gradient_color(t, stops))
    img.paste(grad, (0, 0), mask)


def pill(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def dot(draw, xy, r, fill):
    draw.ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=fill)


def fade(layer, alpha):
    out = layer.copy()
    out.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    return out


def base_scene(size, glows, grid_spacing=0, vignette_strength=0.6):
    """Dark canvas + glow blobs + optional dot matrix + vignette."""
    img = Image.new("RGB", size, BG).convert("RGBA")
    for center, radius, color, strength in glows:
        img = Image.alpha_composite(img, radial_glow(size, center, radius, color, strength))

    if grid_spacing:
        d = ImageDraw.Draw(img)
        for y in range(grid_spacing // 2, size[1], grid_spacing):
            for x in range(grid_spacing // 2, size[0], grid_spacing):
                d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(255, 255, 255, 8))

    img = Image.alpha_composite(img, vignette(size, vignette_strength))
    return img.convert("RGB")


# --------------------------------------------------------------------------
# 1. HERO — drifting neural network + gradient wordmark
# --------------------------------------------------------------------------
def build_hero(path: Path) -> None:
    W, H = 880, 280
    FRAMES = 36
    DURATION = 100  # ms -> 3.6 s seamless loop

    base = base_scene(
        (W, H),
        glows=[
            ((W * 0.28, H * 0.58), 360, BLUE, 1.0),
            ((W * 0.52, H * 0.34), 330, PURPLE, 0.95),
            ((W * 0.80, H * 0.66), 300, PINK, 0.7),
        ],
        grid_spacing=26,
        vignette_strength=0.75,
    )

    # Deterministic layout; every particle completes one cycle per loop,
    # which makes the GIF loop seamlessly.
    nodes = []
    for i in range(34):
        ang = i * 2.399963  # golden angle
        rad = 40 + (i * 47) % 290
        nodes.append(dict(
            cx=W / 2 + math.cos(ang) * rad * 1.5,
            cy=H / 2 + math.sin(ang) * rad * 0.6,
            ax=5 + (i % 5) * 2.0,
            ay=3.5 + (i % 4) * 1.8,
            phase=i * 0.7,
            r=1.3 + (i % 3) * 0.55,
            hue=i / 34,
        ))

    ty = 50
    f_title = font(SANS_B, 88)
    title_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gradient_text(title_layer, (0, ty), "NEXA", f_title, GRADIENT, anchor="ma", tracking=13)
    glow = title_layer.filter(ImageFilter.GaussianBlur(16))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.38)))

    # halo behind the wordmark
    halo = radial_glow((W, H), (W / 2, ty + 52), 250, PURPLE, 0.45).filter(
        ImageFilter.GaussianBlur(8)
    )

    under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(under).rounded_rectangle(
        [W / 2 - 30, ty + 116, W / 2 + 30, ty + 119], 2, fill=(255, 255, 255, 70)
    )

    sub_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sub_layer).text(
        (W / 2, ty + 132), "Autonomous Python & Systems Intelligence",
        font=font(SANS, 19), fill=MUTED + (255,), anchor="ma",
    )

    badge_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge_layer)
    btxt = "✦  Powered by Namith   •   Built with Love"
    bf = font(SANS, 15)
    bw = bd.textlength(btxt, font=bf)
    bx0 = (W - bw) / 2 - 18
    pill(bd, [bx0, ty + 162, bx0 + bw + 36, ty + 195], 16,
         fill=PURPLE + (26,), outline=PURPLE + (95,), width=1)
    bd.text((W / 2, ty + 170), btxt, font=bf, fill=(221, 214, 254, 255), anchor="ma")

    corner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(corner)
    cf = font(MONO, 11)
    cd.text((18, 14), "<nexa/>", font=cf, fill=DIM + (255,))
    cd.text((W - 18, 14), "v2 · Omni", font=cf, fill=DIM + (255,), anchor="ra")

    frames = []
    for idx in range(FRAMES):
        t = idx / FRAMES
        frame = base.convert("RGBA")
        frame = Image.alpha_composite(frame, fade(halo, 0.7 + 0.3 * math.sin(2 * math.pi * t)))

        # neural net: nodes + proximity links
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        pts = []
        for n in nodes:
            x = n["cx"] + math.cos(2 * math.pi * t + n["phase"]) * n["ax"]
            y = n["cy"] + math.sin(2 * math.pi * t + n["phase"]) * n["ay"]
            pts.append((x, y, n))
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                x1, y1, _ = pts[i]
                x2, y2, _ = pts[j]
                dist = math.hypot(x1 - x2, y1 - y2)
                if dist < 112:
                    ld.line([(x1, y1), (x2, y2)],
                            fill=PURPLE + (int(52 * (1 - dist / 112)),), width=1)
        for x, y, n in pts:
            col = gradient_color(n["hue"])
            pulse = 0.55 + 0.45 * math.sin(2 * math.pi * t * 2 + n["phase"])
            dot(ld, (x, y), n["r"] * 2.6, col + (int(20 * pulse),))
            dot(ld, (x, y), n["r"], col + (int(130 + 90 * pulse),))
        frame = Image.alpha_composite(frame, layer)

        frame = Image.alpha_composite(frame, fade(glow, 0.55 + 0.12 * math.sin(2 * math.pi * t)))
        frame = Image.alpha_composite(frame, title_layer)
        frame = Image.alpha_composite(frame, under)

        # one shimmer sweep per loop, clipped to the glyphs
        sx = -170 + t * (W + 340)
        shimmer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shimmer).polygon(
            [(sx, 0), (sx + 66, 0), (sx + 6, H), (sx - 60, H)],
            fill=(255, 255, 255, 55),
        )
        shimmer = Image.composite(
            shimmer, Image.new("RGBA", (W, H), (0, 0, 0, 0)), title_layer.getchannel("A")
        )
        frame = Image.alpha_composite(frame, shimmer)

        frame = Image.alpha_composite(frame, fade(sub_layer, min(1, max(0, (t - 0.10) / 0.22))))
        frame = Image.alpha_composite(frame, fade(badge_layer, min(1, max(0, (t - 0.28) / 0.22))))
        frame = Image.alpha_composite(frame, fade(corner, min(1, max(0, (t - 0.02) / 0.30))))

        frames.append(frame.convert("RGB"))

    save_gif(frames, path, DURATION, colors=128)
    print(f"  {path.name}: {W}x{H}, {len(frames)} frames, "
          f"{path.stat().st_size / 1024:.0f} KB")


# --------------------------------------------------------------------------
# 2. INSTALL DEMO — a terminal that types the whole install for you
# --------------------------------------------------------------------------
def build_install(path: Path) -> None:
    W, H = 900, 500
    OUTER = (26, 20, 874, 480)
    BAR_H = 46
    RADIUS = 16

    base = base_scene(
        (W, H),
        glows=[
            ((W * 0.5, H * 0.02), 500, PURPLE, 0.6),
            ((W * 0.12, H * 0.98), 340, BLUE, 0.45),
        ],
        vignette_strength=0.7,
    )
    d0 = ImageDraw.Draw(base)

    # window shadow + chrome
    for i in range(16, 0, -2):
        d0.rounded_rectangle(
            [OUTER[0] - i, OUTER[1] - i + 8, OUTER[2] + i, OUTER[3] + i + 10],
            RADIUS + i, fill=mix(BG, (0, 0, 0), 0.4),
        )
    d0.rounded_rectangle(OUTER, radius=RADIUS, fill=PANEL_2, outline=STROKE, width=1)
    d0.rounded_rectangle([OUTER[0], OUTER[1], OUTER[2], OUTER[1] + BAR_H],
                         radius=RADIUS, fill=PANEL)
    d0.rectangle([OUTER[0] + 1, OUTER[1] + BAR_H - RADIUS, OUTER[2] - 1, OUTER[1] + BAR_H],
                 fill=PANEL)
    d0.line([(OUTER[0] + 1, OUTER[1] + BAR_H), (OUTER[2] - 1, OUTER[1] + BAR_H)], fill=STROKE)

    for i, col in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        dot(d0, (OUTER[0] + 26 + i * 22, OUTER[1] + BAR_H / 2), 6, col)
    d0.text((W / 2, OUTER[1] + BAR_H / 2), "NEXA-ASSISTANT — install demo",
            font=font(MONO, 12), fill=DIM, anchor="mm")

    # terminal typography / layout
    f_cmd = font(MONO_B, 16)
    f_out = font(MONO, 15)
    f_small = font(MONO, 12)
    f_pill = font(SANS_B, 12)
    f_band = font(SANS_B, 16)
    f_band2 = font(SANS, 13)
    LH = 31
    X = OUTER[0] + 32
    CMD_X = X + 30
    Y0 = OUTER[1] + BAR_H + 38
    OUT_COLOR = (139, 148, 158)

    # (name, command, output rows)
    # row kinds: ("text", str) | ("ok", str) | "PROGRESS" sentinel
    steps = [
        ("CLONE", "git clone https://github.com/NamithRN/NEXA-ASSISTANT.git",
         [("text", "  Cloning into 'NEXA-ASSISTANT'..."),
          ("ok", "Cloned into NEXA-ASSISTANT/")]),
        ("ENTER", "cd NEXA-ASSISTANT", []),
        ("INSTALL", "pip install -r requirements.txt", "PROGRESS"),
        ("RUN", "streamlit run nexa.py",
         [("text", "  You can now view NEXA in your browser."),
          ("text", "  Local URL: http://localhost:8501")]),
    ]

    def snapshot(rows, cursor_on, step_idx, progress=0.0, final=False):
        img = base.copy()
        d = ImageDraw.Draw(img)

        # step chip
        label = "DONE ✓" if final else f"STEP {step_idx + 1}/4 · {steps[step_idx][0]}"
        pw = d.textlength(label, font=f_pill)
        bx1 = OUTER[2] - 28
        chip = [bx1 - pw - 26, OUTER[1] + BAR_H + 18, bx1, OUTER[1] + BAR_H + 42]
        pill(d, chip, 12,
             fill=(20, 83, 45) if final else (31, 41, 55),
             outline=(34, 197, 94) if final else STROKE)
        d.text((chip[0] + (chip[2] - chip[0]) / 2, chip[1] + 12), label,
               font=f_pill, fill=GREEN if final else MUTED, anchor="mm")

        y = Y0
        last_cmd_idx = max((i for i, r in enumerate(rows) if r[0] == "cmd"), default=-1)
        for i, row in enumerate(rows):
            kind = row[0]
            if kind == "cmd":
                d.text((X, y), "$", font=f_cmd, fill=GREEN)
                d.text((CMD_X, y), row[1], font=f_cmd, fill=TEXT)
                if cursor_on and i == last_cmd_idx:
                    cx = CMD_X + d.textlength(row[1], font=f_cmd)
                    d.rectangle([cx + 2, y - 2, cx + 11, y + 19], fill=PURPLE)
                y += LH
            elif kind == "text":
                d.text((X, y), row[1], font=f_out, fill=OUT_COLOR)
                y += LH
            elif kind == "ok":
                d.text((X, y), "✓", font=f_out, fill=GREEN)
                d.text((X + 22, y), row[1], font=f_out, fill=GREEN)
                y += LH
            elif kind == "bar":
                bx0, by, bw, bh = CMD_X, y + 7, 330, 10
                pill(d, [bx0, by, bx0 + bw, by + bh], 5, fill=(31, 41, 55))
                if progress > 0:
                    fw = max(12, int(bw * progress))
                    mask = Image.new("L", (bw, bh), 0)
                    ImageDraw.Draw(mask).rounded_rectangle([0, 0, fw, bh - 1], 5, fill=255)
                    grad = Image.new("RGB", (bw, bh))
                    gd = ImageDraw.Draw(grad)
                    for gx in range(bw):
                        gd.line([(gx, 0), (gx, bh)], fill=gradient_color(gx / (bw - 1)))
                    img.paste(grad, (bx0, by), mask)
                d.text((bx0 + bw + 16, y), f"{int(progress * 100)}%",
                       font=f_small, fill=MUTED)
                y += LH

        if final:
            by = OUTER[3] - 64
            pill(d, [X - 8, by, OUTER[2] - 30, by + 42], 12,
                 fill=(6, 78, 59), outline=(34, 197, 94), width=1)
            d.text((X + 10, by + 21), "✦  NEXA is live", font=f_band, fill=GREEN, anchor="lm")
            d.text((X + 172, by + 21), "→  open http://localhost:8501 and paste your API key",
                   font=f_band2, fill=(209, 250, 229), anchor="lm")

        return img.convert("RGB")

    frames = []
    lines: list = []

    def add(img, ms):
        frames.append((img, ms))

    def blink(rows, step_idx):
        for k in range(2):
            add(snapshot(rows, k % 2 == 0, step_idx), 130)

    def type_step(step_idx, hold_ms=340):
        name, cmd, outputs = steps[step_idx]
        for n in range(2, len(cmd) + 1, 2):
            add(snapshot(list(lines) + [("cmd", cmd[:n])], n % 8 < 6, step_idx), 52)
        for k in range(3):
            add(snapshot(list(lines) + [("cmd", cmd)], k % 2 == 0, step_idx), 90)
        lines.append(("cmd", cmd))

        if outputs == "PROGRESS":
            for p in range(0, 21):
                pct = p / 20
                rows = list(lines) + [("text", "  Collecting packages..."), ("bar", pct)]
                add(snapshot(rows, False, step_idx, progress=pct), 55)
            lines.append(("text", "  Collecting packages..."))
            lines.append(("ok", "Installed streamlit + requests"))
        else:
            for row in outputs:
                lines.append(row)
                blink(list(lines), step_idx)

        for k in range(2):
            add(snapshot(list(lines), k % 2 == 0, step_idx), hold_ms)

    type_step(0)
    type_step(1)
    type_step(2)
    type_step(3, hold_ms=460)

    add(snapshot(list(lines), False, 3, final=True), 1400)
    add(snapshot(list(lines), True, 3, final=True), 380)

    # merge identical consecutive frames, summing their durations
    merged = []
    for img, ms in frames:
        key = hashlib.md5(img.tobytes()).digest()
        if merged and merged[-1][2] == key:
            merged[-1][1] += ms
        else:
            merged.append([img, ms, key])

    imgs = [m[0] for m in merged]
    durs = [m[1] for m in merged]
    save_gif(imgs, path, durs, colors=192)
    print(f"  {path.name}: {W}x{H}, {len(imgs)} frames, "
          f"{path.stat().st_size / 1024:.0f} KB, {sum(durs) / 1000:.1f}s loop")


# --------------------------------------------------------------------------
# GIF writer: shared palette (no flicker) + frame diffing for small files
# --------------------------------------------------------------------------
def build_palette(images, colors):
    """Build one palette from every frame, seeded with exact brand swatches."""
    tw, th = 150, 84
    cols = 10
    picks = list(images)
    rows = (len(picks) + cols - 1) // cols
    mont = Image.new("RGB", (tw * min(cols, len(picks)), th * rows))
    for i, im in enumerate(picks):
        mont.paste(im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS),
                   ((i % cols) * tw, (i // cols) * th))

    # Why the swatches: a 10px progress bar would otherwise be averaged into the
    # background by the median cut and lose its colour. Exact chips keep small
    # UI details (bar, traffic lights, cursor) faithful.
    sw_h = 56
    sw = Image.new("RGB", (mont.width, sw_h), BG)
    sd = ImageDraw.Draw(sw)
    accents = [*GRADIENT, GREEN, (255, 95, 87), (254, 188, 46), (40, 200, 64),
               TEXT, MUTED, DIM, (139, 148, 158), PANEL, PANEL_2, STROKE]
    step = sw.width // (len(accents) + 10)
    for i, col in enumerate(accents):
        sd.rectangle([i * step, 0, (i + 1) * step, 27], fill=col)
    ramp_w = step * 10
    for i in range(ramp_w):  # neutral ramp keeps antialiased text edges clean
        v = int(255 * i / (ramp_w - 1))
        sd.line([(i, 28), (i, sw_h - 1)], fill=(v, v, v))

    full = Image.new("RGB", (mont.width, mont.height + sw_h))
    full.paste(mont, (0, 0))
    full.paste(sw, (0, mont.height))
    return full.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)


def save_gif(images, path: Path, duration, colors: int = 128):
    path.parent.mkdir(parents=True, exist_ok=True)
    pal = build_palette(images, colors)
    quant = [im.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE)
             for im in images]
    quant[0].save(
        path,
        save_all=True,
        append_images=quant[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )


if __name__ == "__main__":
    print("Building NEXA README animations…")
    build_hero(HERE / "nexa-hero.gif")
    build_install(HERE / "install-demo.gif")
    print("Done.")
