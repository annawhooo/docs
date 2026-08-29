"""T06 — collegiate block letters with an EST. banner beneath.
Sports-rivalry framing: straight lines, heavy rules, pennant bar."""
from .. import shapes, text
from .common import compose, knockout


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")

    lines = [text.fit_line(spec["text"] if isinstance(spec, dict) else spec,
                           f["primary"], ctx.bw, ink, tracking_em=0.04)
             for spec in p["lines"]]

    elements = list(lines)
    mean_h = sum(l.height for l in lines) / len(lines)
    gaps = [int(mean_h * 0.30)] * (len(lines) - 1)

    if p.get("rules"):
        bar_h = max(14, int(mean_h * 0.09))
        rule = shapes.pennant_bar(int(ctx.bw * 0.9), bar_h, ink)
        elements = [rule] + elements + [rule.copy()]
        gaps = [int(mean_h * 0.26)] + gaps + [int(mean_h * 0.26)]

    if p.get("banner"):
        bw_ = int(ctx.bw * 0.56)
        bh_ = int(ctx.bw * 0.115)
        banner = shapes.ribbon(bw_, bh_, ctx.color("accent"))
        est = text.fit_line(p["banner"], f["banner"], int(bw_ * 0.52),
                            (255, 255, 255, 255), tracking_em=0.24)
        banner = knockout(banner, est, bw_ / 2, bh_ / 2)
        elements.append(banner)
        gaps.append(int(mean_h * 0.34))

    return compose(ctx, elements, gaps)
