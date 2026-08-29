"""Simple vector shapes: maple leaf, stars, ribbons, shields, rings, waves.

Everything is drawn from coordinates defined here — no traced artwork, no
reproduction of any official emblem.
"""
import math

from PIL import Image, ImageDraw

SS = 4  # heavy supersampling; these shapes are small relative to canvas


def _canvas(w, h):
    img = Image.new("RGBA", (int(w) * SS, int(h) * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _finish(img, w, h):
    return img.resize((int(w), int(h)), Image.LANCZOS)


# A stylized maple leaf, hand-set in a 100x100 box (stem included). Deep
# V-notches between lobes are what make it read "maple" rather than a
# starburst. Right half top-to-bottom; the left half is mirrored.
_LEAF_RIGHT = [
    (50.0, 2.5),    # top tip
    (53.4, 25.2),   # notch
    (58.5, 18.6),   # top-lobe side tooth
    (59.4, 29.3),   # notch
    (80.0, 20.3),   # upper-right lobe
    (73.0, 40.3),   # notch
    (97.6, 45.8),   # right lobe (widest)
    (74.6, 56.9),   # deep notch
    (87.6, 73.4),   # lower-right lobe
    (66.3, 68.8),   # notch
    (66.5, 83.4),   # bottom-right point
    (56.1, 76.8),   # notch toward stem
]
_STEM_HALF = 3.6


def _leaf_points(size):
    r = 50 + _STEM_HALF
    l = 50 - _STEM_HALF
    pts = (
        _LEAF_RIGHT
        + [(r, 81), (r, 100), (l, 100), (l, 81)]
        + [(100 - x, y) for x, y in reversed(_LEAF_RIGHT[1:])]
    )
    s = size / 100.0
    return [(x * s, y * s) for x, y in pts]


def maple_leaf(size, color):
    img, d = _canvas(size, size)
    pts = [(x * SS, y * SS) for x, y in _leaf_points(size)]
    d.polygon(pts, fill=color)
    return _finish(img, size, size)


def prohibition(size, color, bar_ratio=0.13):
    """Circle + diagonal slash overlay (transparent center)."""
    img, d = _canvas(size, size)
    s = size * SS
    bw = s * bar_ratio
    d.ellipse([bw / 2, bw / 2, s - bw / 2, s - bw / 2], outline=color, width=int(bw))
    # slash from upper-left to lower-right, inside the ring
    r = s / 2 - bw / 2
    cx = cy = s / 2
    dx = r * math.cos(math.radians(45))
    d.line([cx - dx, cy - dx, cx + dx, cy + dx], fill=color, width=int(bw))
    return _finish(img, size, size)


def star(size, color, points=5, inner_ratio=0.382, rotate_deg=0.0):
    img, d = _canvas(size, size)
    cx = cy = size * SS / 2
    r_out = size * SS / 2
    r_in = r_out * inner_ratio
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2 + math.radians(rotate_deg)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=color)
    return _finish(img, size, size)


def ribbon(w, h, color, notch_ratio=0.32):
    """Banner rectangle with V-notched (forked) ends."""
    img, d = _canvas(w, h)
    W, H = w * SS, h * SS
    n = H * notch_ratio
    d.polygon(
        [(0, 0), (W, 0), (W - n, H / 2), (W, H), (0, H), (n, H / 2)],
        fill=color,
    )
    return _finish(img, w, h)


def pennant_bar(w, h, color):
    """Plain banner bar with slight end taper (collegiate underline)."""
    img, d = _canvas(w, h)
    W, H = w * SS, h * SS
    t = H * 0.45
    d.polygon([(0, t), (W * 0.02, 0), (W * 0.98, 0), (W, t), (W * 0.98, H), (W * 0.02, H)],
              fill=color)
    return _finish(img, w, h)


def shield(w, h, color=None, outline=None, stroke=0):
    """Classic badge shield: straight top, sides tapering to a bottom point."""
    img, d = _canvas(w, h)
    W, H = w * SS, h * SS
    pts = [(0, 0), (W, 0)]
    # right side: straight to 45% height, then curve to bottom center
    pts.append((W, H * 0.45))
    steps = 24
    for i in range(1, steps + 1):
        t = i / steps
        x = W - (W / 2) * (t ** 1.15)
        y = H * 0.45 + (H * 0.55) * math.sin(t * math.pi / 2)
        pts.append((x, y))
    for i in range(steps, 0, -1):
        t = i / steps
        x = (W / 2) * (t ** 1.15)
        y = H * 0.45 + (H * 0.55) * math.sin(t * math.pi / 2)
        pts.append((x, y))
    pts.append((0, H * 0.45))
    if color:
        d.polygon(pts, fill=color)
    if outline and stroke:
        d.line(pts + [pts[0]], fill=outline, width=stroke * SS, joint="curve")
    return _finish(img, w, h)


def ring(size, color, width):
    img, d = _canvas(size, size)
    s, w_ = size * SS, width * SS
    d.ellipse([w_ / 2, w_ / 2, s - w_ / 2, s - w_ / 2], outline=color, width=int(w_))
    return _finish(img, size, size)


def stitch_ring(size, color, width, dashes=64):
    """Dashed circle — embroidered-patch stitching suggestion."""
    img, d = _canvas(size, size)
    s, w_ = size * SS, width * SS
    box = [w_ / 2, w_ / 2, s - w_ / 2, s - w_ / 2]
    span = 360 / dashes
    for i in range(dashes):
        a0 = i * span
        d.arc(box, a0, a0 + span * 0.55, fill=color, width=int(w_))
    return _finish(img, size, size)


def waves(w, h, color, n_lines=3, stroke=8, cycles=2.5):
    img, d = _canvas(w, h)
    W, H = w * SS, h * SS
    amp = H / (n_lines * 2 + 2)
    for k in range(n_lines):
        yc = H * (k + 1) / (n_lines + 1)
        pts = []
        for i in range(0, W + 1, max(1, W // 160)):
            pts.append((i, yc + amp * math.sin(cycles * 2 * math.pi * i / W)))
        d.line(pts, fill=color, width=stroke * SS, joint="curve")
    return _finish(img, w, h)


def chevron(w, h, color, up=True):
    img, d = _canvas(w, h)
    W, H = w * SS, h * SS
    t = H * 0.42
    if up:
        d.polygon([(0, H), (W / 2, 0), (W, H), (W, H - t), (W / 2, t * 0.9), (0, H - t)],
                  fill=color)
    else:
        d.polygon([(0, 0), (W / 2, H), (W, 0), (W, t), (W / 2, H - t * 0.9), (0, t)],
                  fill=color)
    return _finish(img, w, h)
