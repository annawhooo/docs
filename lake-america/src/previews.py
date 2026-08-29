"""Committed contact sheets so designs are reviewable straight from the repo.
Reads rendered masters from out/master/ — run after src.render."""
from PIL import Image, ImageDraw

from . import fonts
from .config import expand_jobs, load_all
from .context import hex_rgba
from .paths import OUT, PREVIEWS


def _cell(path, shirt_hex, th):
    img = Image.open(path).convert("RGBA")
    bg = Image.new("RGB", img.size, hex_rgba(shirt_hex)[:3])
    bg.paste(img, (0, 0), img)
    tw = int(th * img.width / img.height)
    return bg.resize((tw, th), Image.LANCZOS)


def sheet(entries, shirt_hex, out_path, cols, th, caption_hex="#666666"):
    """entries: list of (master_path, caption)."""
    cells = [(_cell(p, shirt_hex, th), cap) for p, cap in entries]
    cw = max(c.width for c, _ in cells)
    cap_h = 46
    pad = 24
    rows = (len(cells) + cols - 1) // cols
    W = cols * cw + (cols + 1) * pad
    H = rows * (th + cap_h) + (rows + 1) * pad
    board = Image.new("RGB", (W, H), (245, 244, 241))
    d = ImageDraw.Draw(board)
    font = fonts.load("barlow", 26)
    for i, (cell, cap) in enumerate(cells):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad) + (cw - cell.width) // 2
        y = pad + r * (th + cap_h + pad)
        board.paste(cell, (x, y))
        d.text((pad + c * (cw + pad) + cw / 2, y + th + 10), cap,
               font=font, fill=(80, 80, 78), anchor="ma")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    board.save(out_path)
    print(f"wrote {out_path} ({len(cells)} cells)")


def main():
    cfg = load_all()
    th = cfg["print"]["previews"]["thumb_height"]
    shirt = {cw: cfg["colorways"][cw]["preview_shirt"] for cw in cfg["colorways"]}
    jobs = expand_jobs(cfg)

    def master(job, cw):
        return OUT / "master" / job.id / job.filename(cw)

    # phase sheets, light + dark; templated designs contribute one representative
    for phase in (1, 2):
        reps = {}
        for j in jobs:
            if j.design["phase"] == phase and j.id not in reps:
                reps[j.id] = j
        for cw in ("light", "dark"):
            entries = [(master(j, cw), f"{j.id}  {j.slug}")
                       for j in reps.values() if cw in j.colorways]
            sheet(entries, shirt[cw], PREVIEWS / f"phase{phase}_{cw}.png",
                  cols=3, th=th)

    # full-color variants
    entries = [(master(j, "full"), f"{j.id}  {j.slug}")
               for j in jobs if "full" in j.colorways]
    if entries:
        sheet(entries, shirt["full"], PREVIEWS / "full_variants.png", cols=2, th=th)

    # the whole E01 town batch
    towns = [j for j in jobs if j.id == "E01"]
    if towns:
        entries = [(master(j, "light"), j.slug.replace("lake-america-", ""))
                   for j in towns]
        sheet(entries, shirt["light"], PREVIEWS / "E01_towns_light.png",
              cols=4, th=int(th * 0.75))


if __name__ == "__main__":
    main()
