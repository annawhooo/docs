"""E04 — deliberately plain centered souvenir type. The joke is the format."""
from PIL import Image, ImageDraw

from .. import text
from .common import compose

SIZE_WIDTHS = {"s": 0.68, "m": 0.84, "l": 1.0}


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")

    lines = []
    for spec in p["lines"]:
        width = int(SIZE_WIDTHS[spec.get("size", "m")] * ctx.bw * 0.9)
        family = f[spec.get("font", "primary")]
        tracking = 0.10 if spec.get("size") == "s" else 0.02
        lines.append(text.fit_line(spec["text"], family, width, ink,
                                   tracking_em=tracking))

    mean_h = sum(l.height for l in lines) / len(lines)
    gaps = [int(mean_h * 0.55)] * (len(lines) - 1)
    block = text.stack(lines, gaps)

    if p.get("frame"):
        pad_x = int(ctx.bw * 0.075)
        pad_y = int(pad_x * 1.15)
        stroke = max(8, int(ctx.bw * 0.006))
        framed = Image.new(
            "RGBA",
            (block.width + 2 * (pad_x + stroke), block.height + 2 * (pad_y + stroke)),
            (0, 0, 0, 0),
        )
        framed.alpha_composite(block, (pad_x + stroke, pad_y + stroke))
        d = ImageDraw.Draw(framed)
        d.rounded_rectangle(
            [stroke // 2, stroke // 2,
             framed.width - stroke // 2 - 1, framed.height - stroke // 2 - 1],
            radius=int(pad_x * 0.8), outline=ink, width=stroke,
        )
        block = framed
    return compose(ctx, [block], [])
