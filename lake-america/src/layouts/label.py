"""T03 — bottled-water label parody. Type + rules + boxes only; the fake
nutrition panel carries the jokes."""
from PIL import Image, ImageDraw

from .. import fonts, text
from .common import compose


def _rule(w, h, color):
    return Image.new("RGBA", (int(w), int(h)), color)


def _nutrition_panel(ctx, panel_cfg, width):
    """FDA-style panel: heavy border, big title, hairline rows, thick bars."""
    ink = ctx.color("ink")
    pad = int(width * 0.045)
    inner = width - 2 * pad
    border = max(8, int(width * 0.008))

    title = text.fit_line(panel_cfg["title"], "barlow-black", int(inner * 0.86), ink)
    serving = [
        text.fit_line(s, "barlow", min(int(inner * 0.9), int(inner)), ink)
        for s in panel_cfg["serving"]
    ]
    row_size = int(width * 0.055)
    row_font = fonts.load("barlow", row_size)
    row_bold = fonts.load("barlow-bold", row_size)
    rows = panel_cfg["rows"]
    foot = text.fit_line(panel_cfg["footnote"], "barlow", int(inner * 0.78), ink)

    thick = int(width * 0.022)
    hair = max(3, int(width * 0.0035))
    row_h = int(row_size * 1.55)
    height = (
        pad + title.height + int(pad * 0.6) + hair
        + sum(s.height + int(pad * 0.35) for s in serving)
        + thick + int(pad * 0.5)
        + len(rows) * row_h
        + thick + int(pad * 0.5) + foot.height + pad
    )

    panel = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    d.rectangle([0, 0, width - 1, height - 1], outline=ink, width=border)

    y = pad
    panel.alpha_composite(title, (pad, y))
    y += title.height + int(pad * 0.6)
    panel.alpha_composite(_rule(inner, hair, ink), (pad, y))
    y += hair + int(pad * 0.35)
    for s in serving:
        panel.alpha_composite(s, (pad, y))
        y += s.height + int(pad * 0.35)
    panel.alpha_composite(_rule(inner, thick, ink), (pad, y))
    y += thick + int(pad * 0.5)
    for i, (name, val) in enumerate(rows):
        d.text((pad, y), name, font=row_font, fill=ink)
        d.text((width - pad, y), val, font=row_bold, fill=ink, anchor="ra")
        y += row_h
        if i < len(rows) - 1:
            panel.alpha_composite(_rule(inner, hair, ink), (pad, y - int(row_h * 0.22)))
    panel.alpha_composite(_rule(inner, thick, ink), (pad, y))
    y += thick + int(pad * 0.5)
    panel.alpha_composite(foot, (pad, y))
    return panel


def render(job, ctx):
    p = job.params
    f = job.design["fonts"]
    ink = ctx.color("ink")
    muted = ctx.color("muted")
    label_w = int(ctx.bw * 0.94)
    inner_w = int(label_w * 0.86)

    brand = text.spaced_caps(p["brand"], f["display"], int(inner_w * 0.82), ink,
                             tracking_em=0.18)
    kicker = text.spaced_caps(p["kicker"], f["display"], int(inner_w * 0.5), muted,
                              tracking_em=0.42)
    hero = [text.fit_line(line, f["hero"], inner_w, ink, tracking_em=0.01)
            for line in p["hero"]]
    volume = text.spaced_caps(p["volume"], "barlowcondensed-semibold",
                              int(inner_w * 0.62), muted, tracking_em=0.22)
    panel = _nutrition_panel(ctx, p["panel"], inner_w)
    footer = [text.spaced_caps(line, "barlowcondensed-semibold",
                               int(inner_w * 0.66), muted, tracking_em=0.2)
              for line in p["footer"]]

    hair = max(4, int(inner_w * 0.004))
    rule = _rule(int(inner_w * 0.7), hair, ink)

    elements = [brand, rule, kicker] + hero + [volume, panel] + footer
    unit = hero[0].height
    gaps = [int(unit * 0.30), int(unit * 0.30), int(unit * 0.26), int(unit * 0.10),
            int(unit * 0.16), int(unit * 0.30)] + [int(unit * 0.30), int(unit * 0.14)]
    art = compose(ctx, elements, gaps)
    return art
