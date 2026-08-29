"""E01 — hyperlocal template: one layout, N towns. Real lake outline with a
star on the town's actual position (lat/lon through the same projection as
the polygon)."""
from .. import geometry, shapes, text
from .common import compose


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")

    header = text.fit_line(p["header"], f["primary"], ctx.bw, ink, tracking_em=0.03)

    lake_cfg = p["lake"]
    width = int(lake_cfg.get("width_ratio", 0.98) * ctx.bw)
    stroke = max(6, int(lake_cfg.get("stroke_ratio", 0.014) * width))
    lake, margin = geometry.render(width, lake_cfg.get("mode", "outline"), ink, stroke)
    if lake_cfg.get("marker") == "town":
        t = p["_town"]
        mx, my = geometry.marker_pos(lake.width, margin, t["lon"], t["lat"])
        star_d = int(ctx.bw * 0.065)
        star = shapes.star(star_d, ctx.color("accent"))
        lake.alpha_composite(star, (int(mx - star_d / 2), int(my - star_d / 2)))

    town = text.fit_line(p["town_line"], f["primary"], ctx.bw, ink, tracking_em=0.03)
    sub = text.spaced_caps(p["sub_line"], f["secondary"], int(ctx.bw * 0.64),
                           ctx.color("muted"), tracking_em=0.26)

    h = header.height
    return compose(
        ctx,
        [header, lake, town, sub],
        [int(h * 0.42), int(h * 0.42), int(h * 0.30)],
    )
