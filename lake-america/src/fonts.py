"""Font registry + loading.

Every family here is bundled in assets/fonts/ under the SIL Open Font License
1.1 (commercial print use permitted; OFL.txt ships alongside each family).
No OS-bundled fonts are used — that is what makes builds portable AND
license-clean. fonts-manifest.json is generated from this registry plus the
per-design `fonts:` blocks in designs.yaml.
"""
from dataclasses import dataclass
from functools import lru_cache

from PIL import ImageFont

from .paths import FONTS

GF = "https://github.com/google/fonts/tree/main/ofl"


@dataclass(frozen=True)
class Family:
    display_name: str
    file: str            # relative to assets/fonts/
    source: str
    license: str
    license_file: str
    source_url: str


def _f(display, path, folder):
    return Family(
        display_name=display,
        file=path,
        source="Google Fonts",
        license="SIL Open Font License 1.1",
        license_file=f"assets/fonts/{folder}/OFL.txt",
        source_url=f"{GF}/{folder}",
    )


FAMILIES = {
    "anton": _f("Anton", "anton/Anton-Regular.ttf", "anton"),
    "archivoblack": _f("Archivo Black", "archivoblack/ArchivoBlack-Regular.ttf", "archivoblack"),
    "barlow": _f("Barlow Regular", "barlow/Barlow-Regular.ttf", "barlow"),
    "barlow-bold": _f("Barlow Bold", "barlow/Barlow-Bold.ttf", "barlow"),
    "barlow-black": _f("Barlow Black", "barlow/Barlow-Black.ttf", "barlow"),
    "barlowcondensed-medium": _f("Barlow Condensed Medium", "barlowcondensed/BarlowCondensed-Medium.ttf", "barlowcondensed"),
    "barlowcondensed-semibold": _f("Barlow Condensed SemiBold", "barlowcondensed/BarlowCondensed-SemiBold.ttf", "barlowcondensed"),
    "barlowcondensed-bold": _f("Barlow Condensed Bold", "barlowcondensed/BarlowCondensed-Bold.ttf", "barlowcondensed"),
    "graduate": _f("Graduate", "graduate/Graduate-Regular.ttf", "graduate"),
    "alfaslabone": _f("Alfa Slab One", "alfaslabone/AlfaSlabOne-Regular.ttf", "alfaslabone"),
    "rye": _f("Rye", "rye/Rye-Regular.ttf", "rye"),
    "righteous": _f("Righteous", "righteous/Righteous-Regular.ttf", "righteous"),
    "alegreyasc": _f("Alegreya SC", "alegreyasc/AlegreyaSC-Regular.ttf", "alegreyasc"),
    "alegreyasc-bold": _f("Alegreya SC Bold", "alegreyasc/AlegreyaSC-Bold.ttf", "alegreyasc"),
}


def family_path(family: str):
    if family not in FAMILIES:
        raise KeyError(f"unknown font family {family!r} — add it to src/fonts.py FAMILIES")
    return FONTS / FAMILIES[family].file


@lru_cache(maxsize=512)
def load(family: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(family_path(family)), size=int(size))
