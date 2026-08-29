"""Lake Ontario polygon: load cached asset, draw outline/solid, map lat/lon."""
import json
from functools import lru_cache

from PIL import Image, ImageDraw

from .paths import GEOMETRY

SS = 2  # supersample factor for smooth polygon edges


@lru_cache(maxsize=1)
def load():
    data = json.loads((GEOMETRY / "lake-ontario.json").read_text())
    return data


def lonlat_to_norm(lon: float, lat: float):
    """Map lon/lat to the polygon's normalized coordinate space (x in 0..1,
    y in 0..aspect)."""
    p = load()["projection"]
    x = (lon * p["cos_lat_mid"] - p["x0"]) / p["width"]
    y = (-lat - p["y0"]) / p["width"]
    return x, y


def render(width_px: int, mode: str, color, stroke_px: int = 0):
    """Render the lake at the given width. mode: 'outline' | 'solid'.
    Returns an RGBA layer sized to the polygon bounds plus stroke margin."""
    data = load()
    aspect = data["aspect"]
    height_px = int(width_px * aspect)
    margin = max(stroke_px, 2)

    w = (width_px + 2 * margin) * SS
    h = (height_px + 2 * margin) * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [
        (
            (margin + p[0] * width_px) * SS,
            (margin + p[1] / aspect * height_px) * SS,
        )
        for p in data["points"]
    ]
    if mode == "solid":
        d.polygon(pts, fill=color)
        if stroke_px:
            d.line(pts + [pts[0]], fill=color, width=stroke_px * SS, joint="curve")
    else:
        d.line(pts + [pts[0]], fill=color, width=max(1, stroke_px) * SS, joint="curve")
        # round the corner where the ring closes
        r = max(1, stroke_px) * SS / 2
        x0, y0 = pts[0]
        d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=color)
    img = img.resize((w // SS, h // SS), Image.LANCZOS)
    return img, margin


def marker_pos(layer_width: int, margin: int, lon: float, lat: float):
    """Pixel position of a lat/lon inside a layer produced by render()."""
    data = load()
    width_px = layer_width - 2 * margin
    x, y = lonlat_to_norm(lon, lat)
    return margin + x * width_px, margin + (y / data["aspect"]) * (width_px * data["aspect"])
