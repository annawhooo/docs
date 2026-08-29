"""T02 / T04 / T05 / E02 — oversized type with an optional lake outline or
emblem. Order of elements follows their `position` (above/top before lines,
below after)."""
from PIL import Image

from .. import geometry, shapes, text
from .common import compose, overlay_center


def _lake_layer(ctx, lake_cfg, label=None, marker=None):
    width = int(lake_cfg.get("width_ratio", 0.6) * ctx.bw)
    stroke = max(6, int(lake_cfg.get("stroke_ratio", 0.016) * width))
    mode = lake_cfg.get("mode", "outline")
    layer, margin = geometry.render(width, mode, ctx.color("ink"), stroke)
    if label:
        lbl = text.spaced_caps(label, "barlowcondensed-semibold",
                               int(width * 0.44), ctx.color("muted"))
        # the lake's visual center of water sits slightly left/below middle
        overlay_center(layer, lbl, layer.width * 0.47, layer.height * 0.56)
    return layer


def _emblem_layer(ctx, emblem_cfg):
    size = int(emblem_cfg.get("width_ratio", 0.34) * ctx.bw)
    if emblem_cfg["kind"] == "maple_slash":
        ring = shapes.prohibition(size, ctx.color("accent"), bar_ratio=0.10)
        leaf = shapes.maple_leaf(int(size * 0.70), ctx.color("ink"))
        layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        overlay_center(layer, leaf, size / 2, size * 0.485)
        layer.alpha_composite(ring)
        return layer
    raise ValueError(f"unknown emblem {emblem_cfg['kind']!r}")


def render(job, ctx):
    p = job.params
    family = job.design["fonts"]["primary"]

    before, after = [], []
    lake_cfg = p.get("lake")
    if lake_cfg:
        layer = _lake_layer(ctx, lake_cfg, label=p.get("lake_label"))
        (before if lake_cfg.get("position", "below") in ("above", "top") else after).append(layer)
    if p.get("emblem"):
        layer = _emblem_layer(ctx, p["emblem"])
        (before if p["emblem"].get("position", "above") == "above" else after).append(layer)

    lines = []
    for spec in p["lines"]:
        tracking = spec.get("track", 0.02)
        width = int(spec.get("width_ratio", 1.0) * ctx.bw)
        lines.append(text.fit_line(spec["text"], family, width,
                                   ctx.color("ink"), tracking_em=tracking))

    elements = before + lines + after
    mean_h = sum(l.height for l in lines) / len(lines)
    gaps = []
    for i in range(len(elements) - 1):
        crossing = (i < len(before)) or (i >= len(before) + len(lines) - 1)
        gaps.append(int(mean_h * (0.42 if crossing else 0.22)))
    return compose(ctx, elements, gaps)
