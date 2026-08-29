"""E03 / E08 / E09 — circular and shield badges: text-on-curve, rings,
stitching, ribbons. Styled like patches; reproduces no real emblem."""
from PIL import Image

from .. import shapes, text
from .common import compose, knockout, overlay_center


def _center_stack(layers, gaps):
    return text.stack(layers, gaps)


def _beer(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")
    muted = ctx.color("muted")
    D = int(min(ctx.bw * 0.96, ctx.bh * 0.78))
    layer = Image.new("RGBA", (D, D), (0, 0, 0, 0))

    layer.alpha_composite(shapes.ring(D, ink, int(D * 0.016)))
    thin = shapes.ring(int(D * 0.905), ink, max(6, int(D * 0.004)))
    overlay_center(layer, thin, D / 2, D / 2)
    inner = shapes.ring(int(D * 0.60), ink, max(6, int(D * 0.004)))
    overlay_center(layer, inner, D / 2, D / 2)

    r_text = D * 0.365
    size = int(D * 0.082)
    top = text.arc(p["ring_top"], f["display"], size, r_text, ink, side="top")
    bot = text.arc(p["ring_bottom"], f["display"], size, r_text, ink, side="bottom")
    overlay_center(layer, top, D / 2, D / 2)
    overlay_center(layer, bot, D / 2, D / 2)
    for sx in (0.115, 0.885):
        overlay_center(layer, shapes.star(int(D * 0.045), ink), D * sx, D / 2)

    c = p["center"]
    est = text.spaced_caps(c["est"], f["small"], int(D * 0.17), muted)
    main1 = text.fit_line(c["main"].split(" ")[0], f["secondary"], int(D * 0.40), ink,
                          tracking_em=0.06)
    main2 = text.fit_line(" ".join(c["main"].split(" ")[1:]) or "·", f["secondary"],
                          int(D * 0.34), ink, tracking_em=0.10)
    wave = shapes.waves(int(D * 0.26), int(D * 0.07), ink,
                        n_lines=3, stroke=max(6, int(D * 0.006)))
    sub = text.spaced_caps(c["sub"], f["small"], int(D * 0.34), muted)
    stats = text.spaced_caps(p["stats"], f["small"], int(D * 0.26), ink)
    center = _center_stack(
        [est, main1, main2, wave, sub, stats],
        [int(D * 0.028), int(D * 0.020), int(D * 0.030), int(D * 0.030), int(D * 0.026)],
    )
    overlay_center(layer, center, D / 2, D / 2)
    return compose(ctx, [layer], [])


def _union(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")
    accent = ctx.color("accent")
    D = int(min(ctx.bw * 0.96, ctx.bh * 0.78))
    layer = Image.new("RGBA", (D, D), (0, 0, 0, 0))

    layer.alpha_composite(shapes.ring(D, ink, int(D * 0.024)))
    stitch = shapes.stitch_ring(int(D * 0.925), ink, max(6, int(D * 0.005)), dashes=72)
    overlay_center(layer, stitch, D / 2, D / 2)
    inner = shapes.ring(int(D * 0.62), ink, max(8, int(D * 0.006)))
    overlay_center(layer, inner, D / 2, D / 2)

    r_text = D * 0.375
    top = text.arc(p["ring_top"], f["secondary"], int(D * 0.098), r_text, ink,
                   side="top", tracking_em=0.10)
    bot = text.arc(p["ring_bottom"], f["secondary"], int(D * 0.070), r_text, ink,
                   side="bottom", tracking_em=0.12)
    overlay_center(layer, top, D / 2, D / 2)
    overlay_center(layer, bot, D / 2, D / 2)
    for sx in (0.10, 0.90):
        overlay_center(layer, shapes.star(int(D * 0.05), accent), D * sx, D / 2)

    c = p["center"]
    local_line = text.fit_line(c["main"], f["secondary"], int(D * 0.30), ink,
                               tracking_em=0.24)
    num = text.fit_line(c["num"], f["display"], int(D * 0.44), ink, tracking_em=0.04)
    stats = text.spaced_caps(p["stats"], f["small"], int(D * 0.30), ink)
    center = _center_stack([local_line, num, stats],
                           [int(D * 0.030), int(D * 0.036)])
    overlay_center(layer, center, D / 2, D / 2)
    return compose(ctx, [layer], [])


def _shield(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")
    accent = ctx.color("accent")
    W = int(ctx.bw * 0.80)
    H = int(W * 1.16)
    pad_out = int(W * 0.10)   # room for the ribbon to overhang
    layer = Image.new("RGBA", (W + 2 * pad_out, H + int(W * 0.06)), (0, 0, 0, 0))
    ox = pad_out

    outline = shapes.shield(W, H, outline=ink, stroke=max(10, int(W * 0.012)))
    layer.alpha_composite(outline, (ox, 0))
    m = int(W * 0.045)
    inner = shapes.shield(W - 2 * m, H - 2 * m, outline=ink,
                          stroke=max(6, int(W * 0.005)))
    layer.alpha_composite(inner, (ox + m, m))

    band = text.fit_line(p["top_band"], f["secondary"], int(W * 0.64), ink,
                         tracking_em=0.10)
    overlay_center(layer, band, ox + W / 2, H * 0.165)

    n_stars = p.get("stars", 3)
    star_d = int(W * 0.075)
    spread = W * 0.14
    for i in range(n_stars):
        cx = ox + W / 2 + (i - (n_stars - 1) / 2) * spread
        overlay_center(layer, shapes.star(star_d, accent), cx, H * 0.285)

    num = text.fit_line(p["center"]["num"], f["display"], int(W * 0.56), ink,
                        tracking_em=0.03)
    overlay_center(layer, num, ox + W / 2, H * 0.475)

    chev = shapes.chevron(int(W * 0.26), int(W * 0.11), ink, up=True)
    overlay_center(layer, chev, ox + W / 2, H * 0.660)

    rw, rh = int(W * 1.06), int(H * 0.085)
    ribbon = shapes.ribbon(rw, rh, accent)
    motto = text.fit_line(p["ribbon"], f["secondary"], int(rw * 0.74),
                          (255, 255, 255, 255), tracking_em=0.10)
    ribbon = knockout(ribbon, motto, rw / 2, rh / 2)
    # clear whatever sits under the ribbon so the shield outline can't show
    # through the knocked-out letters, with a hair of breathing room
    silhouette = shapes.ribbon(rw + int(W * 0.02), rh + int(W * 0.02),
                               (255, 255, 255, 255))
    layer = knockout(layer, silhouette, ox + W / 2, H * 0.845)
    overlay_center(layer, ribbon, ox + W / 2, H * 0.845)

    return compose(ctx, [layer], [])


def render(job, ctx):
    style = job.params.get("style", "beer")
    return {"beer": _beer, "union": _union, "patch": _shield}[style](job, ctx)
