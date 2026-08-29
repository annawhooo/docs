"""Procedural textures: distress masks, halftone fades, gradients.

Everything is seeded and deterministic — same config in, same pixels out.
Textures are generated at build time (cached in assets/textures/ locally,
which is gitignored; the generators ARE the source of truth).
"""
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw


def seed_for(key: str) -> int:
    return zlib.crc32(key.encode("utf-8"))


def _noise(w, h, cell, rng):
    """Smooth value noise: low-res uniform noise upscaled bicubically."""
    lw, lh = max(2, w // cell), max(2, h // cell)
    arr = (rng.random((lh, lw)) * 255).astype(np.uint8)
    return Image.fromarray(arr, "L").resize((w, h), Image.BICUBIC)


def distress_mask(w, h, key: str, strength: float = 0.5) -> Image.Image:
    """255 = keep ink, 0 = hole. Three octaves: coarse blotches, mid grit,
    fine speckle. strength 0..1 scales hole coverage."""
    rng = np.random.default_rng(seed_for(key))
    mask = np.full((h, w), 255, dtype=np.uint8)
    octaves = [
        (max(8, min(w, h) // 36), 0.06),   # coarse blotches
        (max(4, min(w, h) // 90), 0.10),   # mid grit
        (2, 0.08),                          # fine speckle
    ]
    for cell, base_cov in octaves:
        cov = min(0.45, base_cov * strength * 2)
        if cov <= 0:
            continue
        n = np.asarray(_noise(w, h, cell, rng), dtype=np.uint8)
        thresh = np.quantile(n, 1 - cov)
        mask[n >= thresh] = 0
    # soften hole edges a touch so they read as worn print, not cutouts
    img = Image.fromarray(mask, "L")
    return img


def apply_distress(layer: Image.Image, key: str, strength: float) -> Image.Image:
    if strength <= 0:
        return layer
    mask = distress_mask(layer.width, layer.height, key, strength)
    r, g, b, a = layer.split()
    a = ImageChops.multiply(a, mask)
    return Image.merge("RGBA", (r, g, b, a))


def halftone_fade(w, h, color, pitch=36, direction="down", max_ratio=0.46):
    """Dot grid whose dot radius fades to zero along `direction`."""
    ss = 2
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    p = pitch * ss
    max_r = p * max_ratio
    rows = int(h * ss / p)
    cols = int(w * ss / p) + 2
    for j in range(rows + 1):
        t = j / max(1, rows)
        fade = 1 - t if direction == "down" else t
        r = max_r * fade
        if r < ss * 0.7:
            continue
        offset = (p / 2) if j % 2 else 0
        for i in range(cols):
            cx = i * p + offset
            cy = j * p + p / 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    return img.resize((w, h), Image.LANCZOS)


def gradient_v(w, h, stops):
    """Vertical gradient. stops: list of (t, (r,g,b,a)) with t ascending 0..1."""
    ts = np.array([s[0] for s in stops])
    cols = np.array([s[1] for s in stops], dtype=float)
    y = np.linspace(0, 1, h)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    for ch in range(4):
        out[:, :, ch] = np.interp(y, ts, cols[:, ch]).round().astype(np.uint8)[:, None]
    return Image.fromarray(out, "RGBA")


def clip_to_alpha(fill_img: Image.Image, alpha_src: Image.Image) -> Image.Image:
    """Keep fill_img only where alpha_src has ink (same size required)."""
    r, g, b, a = fill_img.split()
    a = ImageChops.multiply(a, alpha_src.getchannel("A"))
    return Image.merge("RGBA", (r, g, b, a))


def scanline_sun(diameter, color_top, color_bottom, gaps=7):
    """Synthwave sun: vertical gradient disc with horizontal slits that widen
    toward the bottom."""
    d = diameter
    grad = gradient_v(d, d, [(0.0, color_top), (1.0, color_bottom)])
    mask = Image.new("L", (d, d), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, d - 1, d - 1], fill=255)
    # slits: lower half, widening downward
    y = d * 0.45
    slit = d * 0.012
    gap_step = d * 0.008
    band = d * 0.075
    while y < d and gaps > 0:
        md.rectangle([0, y, d, y + slit], fill=0)
        y += band
        slit += gap_step
        band *= 0.92
        gaps -= 1
    sun = grad.copy()
    sun.putalpha(mask)
    return sun
