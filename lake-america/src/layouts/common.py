"""Helpers shared by layout modules."""
from PIL import Image, ImageChops

from .. import text


def compose(ctx, elements, gaps, cy=0.5):
    """Stack element layers vertically, shrink-to-fit the safe box, center on
    the master canvas. gaps: px between consecutive elements (int or list)."""
    art = text.stack(elements, gaps)
    if art.width > ctx.bw or art.height > ctx.bh:
        scale = min(ctx.bw / art.width, ctx.bh / art.height)
        art = art.resize((round(art.width * scale), round(art.height * scale)),
                         Image.LANCZOS)
    canvas = ctx.canvas()
    ctx.place(canvas, art, 0.5, cy)
    return canvas


def knockout(base: Image.Image, punch: Image.Image, cx: int, cy: int):
    """Punch `punch`'s ink out of `base`'s alpha, centered at (cx, cy)."""
    mask = Image.new("L", base.size, 0)
    mask.paste(punch.getchannel("A"), (int(cx - punch.width / 2), int(cy - punch.height / 2)))
    r, g, b, a = base.split()
    a = ImageChops.subtract(a, mask)
    return Image.merge("RGBA", (r, g, b, a))


def overlay_center(base: Image.Image, layer: Image.Image, cx: int, cy: int):
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
    return base
