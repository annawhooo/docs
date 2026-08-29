"""E05 / E06 — heavy condensed type with procedural distress + rough rules.

Distress is applied per element: full strength on big lines and rules, much
lighter on small spaced lines so they stay legible."""
from PIL import Image

from .. import text, textures
from .common import compose

SIZE_WIDTHS = {"s": 0.58, "m": 0.86, "l": 1.0}
SMALL_DISTRESS = 0.35  # fraction of design strength applied to small text


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")
    strength = p.get("distress", 0.5)

    def grunge(img, key, factor=1.0):
        return textures.apply_distress(img, f"{job.id}:{ctx.cw}:{key}",
                                       strength * factor)

    elements, gaps = [], []
    lines = []
    for i, spec in enumerate(p["lines"]):
        size = spec.get("size", "l")
        width = int(SIZE_WIDTHS[size] * ctx.bw)
        if spec.get("spaced"):
            img = text.spaced_caps(spec["text"], f.get("small", f["primary"]),
                                   width, ink, tracking_em=0.34)
            img = grunge(img, f"line{i}", SMALL_DISTRESS)
        else:
            img = text.fit_line(spec["text"], f["primary"], width, ink,
                                tracking_em=0.03)
            img = grunge(img, f"line{i}")
        lines.append(img)
    big_h = max(l.height for l in lines)

    def bar(key):
        img = Image.new("RGBA", (int(ctx.bw * 0.94), max(16, int(big_h * 0.055))), ink)
        return grunge(img, key)

    if p.get("rules"):
        elements.append(bar("rule_top"))
        gaps.append(int(big_h * 0.24))
    for i, img in enumerate(lines):
        elements.append(img)
        if i < len(lines) - 1:
            gaps.append(int(big_h * (0.22 if i < len(lines) - 2 else 0.26)))
    if p.get("rules"):
        gaps.append(int(big_h * 0.26))
        elements.append(bar("rule_bottom"))

    return compose(ctx, elements, gaps)
