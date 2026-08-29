"""Typography engine: tracked text, fit-to-width, text-on-arc, optical centering.

All text is drawn glyph-by-glyph at positions taken from incremental
`font.getlength()` prefix measurements, which preserves the font's own kerning
while letting us add tracking. Every returned layer is tight-cropped to its
ink bounding box, so pasting "centered" is optical centering by construction.
"""
import math

from PIL import Image, ImageDraw

from . import fonts


def _glyph_positions(text: str, font, tracking: float):
    """x offset of each glyph's origin, plus total advance width."""
    xs = []
    for i in range(len(text)):
        xs.append(font.getlength(text[:i]) + i * tracking)
    total = font.getlength(text) + max(0, len(text) - 1) * tracking
    return xs, total


def line(text, family, size, fill, tracking_em=0.0, stroke_width=0, stroke_fill=None):
    """Render one line, tight-cropped. tracking_em is em-relative (0.05 = 5%)."""
    font = fonts.load(family, size)
    tracking = tracking_em * size
    xs, total = _glyph_positions(text, font, tracking)
    pad = int(size * 0.5) + stroke_width * 2
    img = Image.new("RGBA", (int(total) + 2 * pad, int(size * 2.2) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    baseline = int(size * 1.4) + pad
    for ch, x in zip(text, xs):
        if ch == " ":
            continue
        d.text((pad + x, baseline), ch, font=font, fill=fill, anchor="ls",
               stroke_width=stroke_width, stroke_fill=stroke_fill)
    bbox = img.getbbox()
    if bbox is None:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    return img.crop(bbox)


def fit_line(text, family, target_w, fill, tracking_em=0.0, stroke_ratio=0.0,
             max_size=3000, min_size=8):
    """Binary-search the font size so the cropped ink width hits target_w."""
    lo, hi = min_size, max_size
    best = None
    for _ in range(24):
        mid = (lo + hi) // 2
        img = line(text, family, mid, fill, tracking_em,
                   stroke_width=int(stroke_ratio * mid),
                   stroke_fill=fill if stroke_ratio else None)
        if img.width <= target_w:
            best, lo = (mid, img), mid + 1
        else:
            hi = mid - 1
        if lo > hi:
            break
    if best is None:
        return line(text, family, min_size, fill, tracking_em)
    return best[1]


def fit_height(text, family, target_h, fill, tracking_em=0.0, max_size=3000):
    """Size a line by cap/ink height instead of width."""
    lo, hi = 8, max_size
    best = None
    for _ in range(24):
        mid = (lo + hi) // 2
        img = line(text, family, mid, fill, tracking_em)
        if img.height <= target_h:
            best, lo = img, mid + 1
        else:
            hi = mid - 1
        if lo > hi:
            break
    return best if best is not None else line(text, family, 8, fill, tracking_em)


def paste_center(canvas, img, cx, cy):
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def stack(images, gap, align="center"):
    """Stack tight-cropped line images vertically. gap may be an int or a list
    of len(images)-1 ints."""
    gaps = gap if isinstance(gap, (list, tuple)) else [gap] * (len(images) - 1)
    w = max(i.width for i in images)
    h = sum(i.height for i in images) + sum(gaps)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for idx, img in enumerate(images):
        if align == "center":
            x = (w - img.width) // 2
        elif align == "left":
            x = 0
        else:
            x = w - img.width
        out.alpha_composite(img, (x, y))
        y += img.height + (gaps[idx] if idx < len(gaps) else 0)
    return out


def arc(text, family, size, radius, fill, tracking_em=0.08, side="top",
        stroke_width=0, stroke_fill=None):
    """Text on a circular arc, centered at 12 o'clock (side='top') or
    6 o'clock (side='bottom'). Classic badge orientation: top text tops point
    outward, bottom text tops point inward, both read left-to-right.

    Returns a square RGBA layer of edge 2*(radius + size*1.6); the circle
    center is the layer center.
    """
    font = fonts.load(family, size)
    tracking = tracking_em * size
    advances = []
    for i, ch in enumerate(text):
        a = font.getlength(text[: i + 1]) - font.getlength(text[:i])
        advances.append(a + tracking)
    total_arc = sum(advances) / radius  # radians

    edge = int(2 * (radius + size * 1.6))
    out = Image.new("RGBA", (edge, edge), (0, 0, 0, 0))
    c = edge / 2
    consumed = 0.0
    for ch, adv in zip(text, advances):
        theta = (consumed + adv / 2) / radius  # progress along arc, radians
        consumed += adv
        if ch == " ":
            continue
        glyph = line(ch, family, size, fill, 0.0, stroke_width, stroke_fill)
        if side == "top":
            phi = math.pi / 2 + total_arc / 2 - theta      # L->R = phi decreasing
            rot = math.degrees(phi) - 90
        else:
            phi = 3 * math.pi / 2 - total_arc / 2 + theta  # L->R = phi increasing
            rot = math.degrees(phi) + 90
        gx = c + radius * math.cos(phi)
        gy = c - radius * math.sin(phi)
        rotated = glyph.rotate(rot, expand=True, resample=Image.BICUBIC)
        out.alpha_composite(
            rotated, (int(gx - rotated.width / 2), int(gy - rotated.height / 2))
        )
    return out


def spaced_caps(text, family, target_w, fill, tracking_em=0.32):
    """Wide-tracked small caps line (labels, sub-lines)."""
    return fit_line(text, family, target_w, fill, tracking_em=tracking_em)
