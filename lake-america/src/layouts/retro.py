"""E07 — retro 80s sunset grid: scanline sun, perspective grid, chrome-effect
type, halftone fade. All procedural, no illustration.

`full` colorway gets the synthwave palette; light/dark are duotone versions
of the same composition (sun in accent, chrome via knockout slits)."""
from PIL import Image, ImageChops, ImageDraw

from .. import text, textures
from ..context import hex_rgba
from .common import compose, knockout

SYNTH = {
    "sun_top": "#FFD319",
    "sun_bottom": "#FF2975",
    "grid": "#0FB8C4",
    "sub": "#B3245B",
    "chrome": [(0.0, "#F8FBFF"), (0.44, "#BFE3F8"), (0.50, "#17395C"),
               (0.56, "#F8FBFF"), (1.0, "#7FB8E8")],
}


def _grid(w, h, color, rows, cols=17, stroke=10):
    """Perspective floor: horizontals bunch toward the horizon (top edge),
    verticals converge to a vanishing point on the horizon center."""
    ss = 2
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W, H = w * ss, h * ss
    for i in range(1, rows + 1):
        t = (i / rows) ** 2.1
        y = t * (H - stroke * ss)
        d.line([(0, y), (W, y)], fill=color, width=stroke * ss)
    vx = W / 2
    for k in range(-(cols // 2), cols // 2 + 1):
        x_bottom = vx + k * (W / (cols // 2) * 0.75)
        d.line([(vx, 0), (x_bottom, H)], fill=color, width=stroke * ss)
    return img.resize((w, h), Image.LANCZOS)


def _chrome_title(title, family, width, ctx, full: bool):
    ink = ctx.color("ink")
    if full:
        mask = text.fit_line(title, family, width, (255, 255, 255, 255),
                             tracking_em=0.02)
        grad = textures.gradient_v(mask.width, mask.height,
                                   [(t, hex_rgba(c)) for t, c in SYNTH["chrome"]])
        body = textures.clip_to_alpha(grad, mask)
        halo = text.fit_line(title, family, width, ink, tracking_em=0.02,
                             stroke_ratio=0.016)
        out = Image.new("RGBA", (halo.width, halo.height), (0, 0, 0, 0))
        out.alpha_composite(halo)
        out.alpha_composite(body, ((halo.width - body.width) // 2,
                                   (halo.height - body.height) // 2))
        return out
    # duotone chrome: solid ink with two transparent slits through the letters
    img = text.fit_line(title, family, width, ink, tracking_em=0.02)
    r, g, b, a = img.split()
    cut = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(cut)
    for frac in (0.46, 0.56):
        y = int(img.height * frac)
        d.rectangle([0, y, img.width, y + max(8, int(img.height * 0.022))], fill=255)
    a = ImageChops.subtract(a, cut)
    return Image.merge("RGBA", (r, g, b, a))


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    full = ctx.cw == "full"
    grid_color = hex_rgba(SYNTH["grid"]) if full else ctx.color("muted")
    sun_top = hex_rgba(SYNTH["sun_top"]) if full else ctx.color("accent")
    sun_bottom = hex_rgba(SYNTH["sun_bottom"]) if full else ctx.color("accent")
    sub_color = hex_rgba(SYNTH["sub"]) if full else ctx.color("muted")

    W, H = ctx.bw, ctx.bh
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    sun_d = int(p.get("sun_ratio", 0.58) * W)
    horizon = int(sun_d * 1.02)
    title = _chrome_title(p["title"], f["display"], W, ctx, full)
    tx = (W - title.width) // 2
    ty = horizon - int(title.height * 0.52)

    # sun ends just above the title — no bands peeking between letter gaps
    sun = textures.scanline_sun(sun_d, sun_top, sun_bottom)
    sun_top_y = horizon - sun_d
    sun = sun.crop((0, 0, sun_d, max(1, ty - int(W * 0.012) - sun_top_y)))
    art.alpha_composite(sun, ((W - sun_d) // 2, sun_top_y))

    grid_h = int(H * 0.34)
    grid = _grid(W, grid_h, grid_color, rows=p.get("grid_rows", 9),
                 stroke=max(8, int(W * 0.0035)))
    art.alpha_composite(grid, (0, horizon))

    # knock the title's silhouette (padded) out of the grid so the type
    # floats clear of the lines — classic synthwave move
    from PIL import ImageFilter
    halo = title.getchannel("A").filter(
        ImageFilter.MaxFilter(2 * max(6, int(W * 0.008)) + 1)
    )
    punch = Image.new("RGBA", title.size, (255, 255, 255, 255))
    punch.putalpha(halo)
    art = knockout(art, punch, tx + title.width / 2, ty + title.height / 2)
    art.alpha_composite(title, (tx, ty))

    y = horizon + grid_h + int(H * 0.035)
    sub = text.spaced_caps(p["sub"], f["small"], int(W * 0.52), sub_color,
                           tracking_em=0.30)
    art.alpha_composite(sub, ((W - sub.width) // 2, y))
    y += sub.height + int(H * 0.030)

    if p.get("halftone"):
        strip = textures.halftone_fade(int(W * 0.66), int(H * 0.055), sub_color,
                                       pitch=max(24, W // 90))
        art.alpha_composite(strip, ((W - strip.width) // 2, y))

    return compose(ctx, [art.crop(art.getbbox())], [])
