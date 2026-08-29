"""Render context shared by all layouts: canvas spec, safe box, palette."""
from dataclasses import dataclass

from PIL import Image


def safe_box(print_cfg: dict):
    """Content box (x0, y0, x1, y1): the 12x16in print area centered on the
    master canvas, inset 5% per side. All ink must stay inside."""
    m = print_cfg["master"]
    sa = print_cfg["safe_area"]
    dpi = m["dpi"]
    bw = sa["box_inches"][0] * dpi
    bh = sa["box_inches"][1] * dpi
    ix = bw * sa["inset_ratio"]
    iy = bh * sa["inset_ratio"]
    x0 = (m["width"] - bw) / 2 + ix
    y0 = (m["height"] - bh) / 2 + iy
    return (int(x0), int(y0), int(m["width"] - x0), int(m["height"] - y0))


def hex_rgba(hexstr: str, alpha=255):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


@dataclass
class Ctx:
    cfg: dict
    cw: str          # colorway name
    pal: dict        # token -> hex
    W: int
    H: int
    box: tuple       # safe content box

    @classmethod
    def make(cls, cfg: dict, cw: str):
        m = cfg["print"]["master"]
        return cls(
            cfg=cfg,
            cw=cw,
            pal=cfg["colorways"][cw],
            W=m["width"],
            H=m["height"],
            box=safe_box(cfg["print"]),
        )

    @property
    def bw(self):
        return self.box[2] - self.box[0]

    @property
    def bh(self):
        return self.box[3] - self.box[1]

    def color(self, token: str, alpha=255):
        return hex_rgba(self.pal[token], alpha)

    def canvas(self) -> Image.Image:
        return Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))

    def place(self, canvas: Image.Image, layer: Image.Image, rx: float, ry: float):
        """Paste layer centered at relative (rx, ry) within the safe box."""
        cx = self.box[0] + rx * self.bw
        cy = self.box[1] + ry * self.bh
        canvas.alpha_composite(
            layer, (int(cx - layer.width / 2), int(cy - layer.height / 2))
        )
