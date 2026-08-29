"""T01 — vertical word stack, every line justified to the same width.

First N lines muted, hero line in accent ink — or, in the `full` colorway,
filled with a stars-and-stripes treatment (type only; the flag lives inside
the letterforms)."""
from PIL import Image

from .. import shapes, text, textures
from ..context import hex_rgba
from .common import compose

OFF_WHITE = "#F4EFE6"


def _flag_fill(mask_line: Image.Image, ctx) -> Image.Image:
    """Fill a text layer with a blue star field over red/off-white stripes."""
    w, h = mask_line.size
    blue_h = int(h * 0.42)
    fill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # stripes
    n_stripes = 7
    stripe_h = (h - blue_h) / n_stripes
    for i in range(n_stripes):
        color = ctx.color("accent") if i % 2 == 0 else hex_rgba(OFF_WHITE)
        band = Image.new("RGBA", (w, int(stripe_h) + 1), color)
        fill.alpha_composite(band, (0, blue_h + int(i * stripe_h)))
    # blue field + stars
    field = Image.new("RGBA", (w, blue_h), ctx.color("accent2"))
    fill.alpha_composite(field, (0, 0))
    n_stars = 9
    star_d = int(blue_h * 0.42)
    for i in range(n_stars):
        cx = int((i + 0.5) * w / n_stars - star_d / 2)
        cy = int(blue_h / 2 - star_d / 2)
        fill.alpha_composite(shapes.star(star_d, hex_rgba(OFF_WHITE)), (cx, cy))
    out = textures.clip_to_alpha(fill, mask_line)
    # thin ink outline keeps the letterforms crisp on any shirt
    outline = text_outline(mask_line, ctx.color("ink"))
    outline.alpha_composite(out)
    return outline


def text_outline(mask_line: Image.Image, color, grow=6):
    from PIL import ImageFilter
    a = mask_line.getchannel("A").filter(ImageFilter.MaxFilter(grow * 2 + 1))
    out = Image.new("RGBA", mask_line.size, color)
    out.putalpha(a)
    return out


def render(job, ctx):
    p = job.params
    family = job.design["fonts"]["primary"]
    layers = []
    for spec in p["lines"]:
        role = spec.get("role", "muted")
        tracking = spec.get("track", 0.02)
        if role == "hero":
            if p.get("hero_treatment") == "flag" and ctx.cw == "full":
                mask = text.fit_line(spec["text"], family, ctx.bw, (255, 255, 255, 255),
                                     tracking_em=tracking)
                layer = _flag_fill(mask, ctx)
            else:
                layer = text.fit_line(spec["text"], family, ctx.bw,
                                      ctx.color("accent"), tracking_em=tracking)
            # extra vertical mass so the hero outweighs short muted words
            stretch = spec.get("stretch", 1.18)
            layer = layer.resize((layer.width, int(layer.height * stretch)),
                                 Image.LANCZOS)
            layers.append(layer)
        else:
            layers.append(text.fit_line(spec["text"], family, ctx.bw,
                                        ctx.color("muted"), tracking_em=tracking))
    mean_h = sum(l.height for l in layers) / len(layers)
    gap = int(p.get("gap_ratio", 0.24) * mean_h)
    return compose(ctx, layers, gap)
