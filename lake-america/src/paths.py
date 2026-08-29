"""Repo-relative paths, so everything works no matter the CWD."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONFIG = REPO / "config"
ASSETS = REPO / "assets"
FONTS = ASSETS / "fonts"
GEOMETRY = ASSETS / "geometry"
TEXTURES = ASSETS / "textures"
OUT = REPO / "out"
PREVIEWS = REPO / "previews"
MANIFEST = REPO / "fonts-manifest.json"
