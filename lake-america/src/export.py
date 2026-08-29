"""Export: master render + per-platform downscales + metadata strip + naming.

Naming convention: {id}_{slug}_{colorway}.png (pocket variants insert _pocket).
Directory layout:
    out/master/{id}/...      5000x6000 master
    out/amazon/{id}/...      4500x5400 (only designs routed to amazon)
    out/teepublic/{id}/...   5000x5500 (padded; enables all TeePublic products)
    out/redbubble/{id}/...   5000x6000
Art is only ever downscaled or transparently padded — never upscaled, never
stretched, never cropped.
"""
from PIL import Image

from . import preflight
from .paths import OUT


def save_png(img: Image.Image, path, dpi: int):
    """Save with zero metadata beyond dimensions + physical DPI, and verify."""
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", dpi=(dpi, dpi))
    problems = preflight.check_file(path)
    if problems:
        raise RuntimeError("; ".join(problems))


def fit_into(img: Image.Image, tw: int, th: int) -> Image.Image:
    """Scale to fit (downscale only) and center on a tw x th transparent canvas."""
    scale = min(tw / img.width, th / img.height, 1.0)
    if scale < 1.0:
        img = img.resize(
            (round(img.width * scale), round(img.height * scale)), Image.LANCZOS
        )
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((tw - img.width) // 2, (th - img.height) // 2))
    return canvas


def export_master(job, cw: str, img: Image.Image, cfg: dict, suffix: str = ""):
    """Write master + all platform targets for one rendered colorway.
    Returns list of written paths."""
    dpi = cfg["print"]["master"]["dpi"]
    name = job.filename(cw, suffix)
    written = []

    master_path = OUT / "master" / job.id / name
    save_png(img, master_path, dpi)
    written.append(master_path)

    for platform in job.design["platforms"]:
        t = cfg["print"]["targets"].get(platform)
        if t is None:
            continue
        target_img = (
            img if (t["width"], t["height"]) == img.size
            else fit_into(img, t["width"], t["height"])
        )
        p = OUT / platform / job.id / name
        save_png(target_img, p, dpi)
        written.append(p)
    return written


def export_pocket(job, cw: str, img: Image.Image, cfg: dict):
    """Small square pocket-print file cropped from the master art."""
    pk = cfg["print"]["pocket"]
    bbox = img.getbbox()
    art = img.crop(bbox)
    target_w = int(pk["width"] * pk["art_ratio"])
    target_h = int(pk["height"] * pk["art_ratio"])
    scale = min(target_w / art.width, target_h / art.height, 1.0)
    art = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGBA", (pk["width"], pk["height"]), (0, 0, 0, 0))
    canvas.alpha_composite(
        art, ((pk["width"] - art.width) // 2, (pk["height"] - art.height) // 2)
    )
    written = []
    name = job.filename(cw, "pocket")
    dpi = cfg["print"]["master"]["dpi"]
    for platform in ["master"] + job.design["platforms"]:
        p = OUT / platform / job.id / name
        save_png(canvas, p, dpi)
        written.append(p)
    return written
