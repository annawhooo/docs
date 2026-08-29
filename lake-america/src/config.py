"""Config loading + template expansion into concrete render jobs."""
import copy
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .paths import CONFIG

STATE_NAMES = {"NY": "New York", "ON": "Ontario"}

_PLACEHOLDER = re.compile(r"\{([A-Z_]+)\}")


def _load_yaml(name: str):
    return yaml.safe_load((CONFIG / name).read_text())


def load_all() -> dict:
    return {
        "print": _load_yaml("print.yaml"),
        "colorways": _load_yaml("colorways.yaml")["colorways"],
        "designs": _load_yaml("designs.yaml")["designs"],
        "towns": _load_yaml("towns.yaml")["towns"],
        "denylist": _load_yaml("denylist.yaml"),
        "clearances": _load_yaml("clearances.yaml")["gates"],
    }


@dataclass
class Job:
    """One concrete design instance (post-expansion). Rendered once per colorway."""
    design: dict                  # the raw design entry
    slug: str                     # final slug, placeholder-free
    params: dict                  # resolved layout params
    listing: dict                 # resolved listing block
    subs: dict = field(default_factory=dict)   # the substitution table used

    @property
    def id(self) -> str:
        return self.design["id"]

    @property
    def colorways(self) -> list:
        return list(self.design["colorways"])

    def filename(self, colorway: str, suffix: str = "") -> str:
        tail = f"_{suffix}" if suffix else ""
        return f"{self.id}_{self.slug}{tail}_{colorway}.png"


def _coords_str(lat: float, lon: float) -> str:
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.2f}° {ns} · {abs(lon):.2f}° {ew}"


def _substitute(obj, subs: dict):
    if isinstance(obj, str):
        def repl(m):
            key = m.group(1)
            if key not in subs:
                raise KeyError(f"unresolved placeholder {{{key}}} in {obj!r}")
            return str(subs[key])
        return _PLACEHOLDER.sub(repl, obj)
    if isinstance(obj, list):
        return [_substitute(v, subs) for v in obj]
    if isinstance(obj, dict):
        return {k: _substitute(v, subs) for k, v in obj.items()}
    return obj


def _make_job(design: dict, subs: dict) -> Job:
    params = _substitute(copy.deepcopy(design.get("params", {})), subs)
    listing = _substitute(copy.deepcopy(design.get("listing", {})), subs)
    slug = _substitute(design["slug"], subs)
    return Job(design=design, slug=slug, params=params, listing=listing, subs=subs)


def town_subs(t: dict) -> dict:
    state_full = STATE_NAMES.get(t["state"], t["state"])
    return {
        "TOWN": t["town"].upper(),
        "TOWN_TITLE": t["town"],
        "TOWN_LC": t["town"].lower(),
        "TOWN_SLUG": t["slug"],
        "STATE": t["state"],
        "STATE_FULL": state_full.upper(),
        "STATE_LC": t["state"].lower(),
        "COORDS": _coords_str(t["lat"], t["lon"]),
        "LAT": t["lat"],
        "LON": t["lon"],
    }


def expand_jobs(cfg: dict, ids=None, phase=None) -> list:
    """Fan designs out over their expansion axes into concrete jobs."""
    jobs = []
    for design in cfg["designs"]:
        if ids and design["id"] not in ids:
            continue
        if phase and design["phase"] != phase:
            continue
        expand = design.get("expand")
        if expand == "towns":
            for t in cfg["towns"]:
                if not t.get("verified"):
                    continue
                job = _make_job(design, town_subs(t))
                job.params["_town"] = t   # lat/lon for the marker
                jobs.append(job)
        elif isinstance(expand, dict):     # inline variant list
            for v in expand["values"]:
                val = v["value"]
                subs = {
                    "VAR": val,
                    "VAR_SLUG": v["slug"],
                    "VAR_TITLE": val.title(),
                    "VAR_TITLE_LC": val.title().lower(),
                    "VAR_LC": val.lower(),
                }
                jobs.append(_make_job(design, subs))
        else:
            jobs.append(_make_job(design, {}))
    return jobs


def iter_design_strings(design: dict, params: dict, listing: dict,
                        include_name: bool = False):
    """Yield (where, text) for every human-readable string that can reach a
    shirt or a listing — the preflight denylist scan surface. The design
    `name` (internal roster label, may quote the on-shirt phrase) is only
    included when include_name is set — it belongs to the shirt-text surface,
    not the listing surface."""
    def walk(obj, where):
        if isinstance(obj, str):
            yield where, obj
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                yield from walk(v, where)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k.startswith("_"):
                    continue
                yield from walk(v, f"{where}.{k}")
    yield from walk(params, "params")
    yield from walk(listing, "listing")
    if include_name:
        yield "name", design.get("name", "")
