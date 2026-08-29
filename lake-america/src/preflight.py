"""Preflight: the handoff §8 rejection triggers, wired to FAIL the build.

Config-level checks run before any rendering; output-level checks run on every
rendered master. `python -m src.preflight` runs the config checks standalone.
"""
import re
import struct
import sys

from . import fonts, geometry
from .config import iter_design_strings, load_all
from .context import safe_box

PNG_CHUNK_WHITELIST = {"IHDR", "pHYs", "IDAT", "IEND"}


def _word_hit(term: str, text: str):
    pat = rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])"
    return re.search(pat, text.lower()) is not None


def _scan(strings, terms):
    hits = []
    for where, text in strings:
        for term in terms:
            if _word_hit(term, text):
                hits.append((where, term))
    return hits


def check_config(cfg, jobs):
    problems = []
    deny = cfg["denylist"]

    ids = [d["id"] for d in cfg["designs"]]
    if len(ids) != len(set(ids)):
        problems.append("duplicate design ids")
    slugs = [f"{j.id}:{j.slug}" for j in jobs]
    if len(slugs) != len(set(slugs)):
        problems.append("duplicate job slugs after expansion")

    for gate, info in cfg["clearances"].items():
        if info.get("status") == "failed":
            problems.append(f"clearance gate {gate} is FAILED: {info.get('notes','')[:120]}")

    for d in cfg["designs"]:
        did = d["id"]
        cws = d.get("colorways", [])
        if len(cws) < 2 or "light" not in cws or "dark" not in cws:
            problems.append(f"{did}: needs at least light+dark colorways, got {cws}")
        if d.get("needs_full_color") and "full" not in cws:
            problems.append(f"{did}: flagged needs_full_color but no 'full' colorway")
        for cw in cws:
            if cw not in cfg["colorways"]:
                problems.append(f"{did}: unknown colorway {cw!r}")
        for role, fam in (d.get("fonts") or {}).items():
            try:
                p = fonts.family_path(fam)
                if not p.exists():
                    problems.append(f"{did}: font file missing for {fam!r} ({p})")
            except KeyError:
                problems.append(f"{did}: unknown font family {fam!r} (role {role})")
        if not d.get("platforms"):
            problems.append(f"{did}: no platforms")

    for j in jobs:
        d = j.design
        did = f"{j.id}({j.slug})"
        shirt_strings = list(iter_design_strings(d, j.params, {}, include_name=True))
        listing_strings = list(iter_design_strings(d, {}, j.listing))
        everything = shirt_strings + listing_strings

        for label, terms in [
            ("person name", deny["person_names"]),
            ("trademarked slogan", deny["slogans"]),
            ("gov insignia term", deny["insignia_terms"]),
        ]:
            for where, term in _scan(everything, terms):
                problems.append(f"{did}: {label} {term!r} at {where}")

        strong_shirt = _scan(shirt_strings, deny["profanity_strong"])
        mild_shirt = _scan(shirt_strings, deny["profanity_mild"])
        strong_listing = _scan(listing_strings, deny["profanity_strong"])
        mild_listing = _scan(listing_strings, deny["profanity_mild"])
        platforms = d.get("platforms", [])

        if (strong_shirt or mild_shirt) and "amazon" in platforms:
            problems.append(
                f"{did}: profanity on shirt ({(strong_shirt or mild_shirt)[0][1]!r}) "
                f"but routed to amazon — restrict platforms"
            )
        if strong_shirt and not d.get("mature"):
            problems.append(f"{did}: strong profanity on shirt requires mature: true")
        if strong_listing:
            problems.append(
                f"{did}: strong profanity in listing metadata "
                f"({strong_listing[0][1]!r}) — keep titles/descriptions/tags clean"
            )
        if mild_listing and "amazon" in platforms:
            problems.append(
                f"{did}: mild profanity in listing metadata ({mild_listing[0][1]!r}) "
                f"but routed to amazon"
            )

    # town sanity: every verified town must sit near the lake polygon bbox
    for t in cfg["towns"]:
        if not t.get("verified"):
            continue
        if t.get("lat") is None or t.get("lon") is None:
            problems.append(f"town {t['town']}: verified but missing lat/lon")
            continue
        x, y = geometry.lonlat_to_norm(t["lon"], t["lat"])
        aspect = geometry.load()["aspect"]
        if not (-0.06 <= x <= 1.06 and -0.06 <= y <= aspect + 0.06):
            problems.append(
                f"town {t['town']}: lat/lon falls far outside the lake bounds "
                f"(norm {x:.3f},{y:.3f}) — inland or wrong lake?"
            )
    return problems


def check_output(img, cfg, label):
    problems = []
    m = cfg["print"]["master"]
    if img.size != (m["width"], m["height"]):
        problems.append(f"{label}: master size {img.size} != {(m['width'], m['height'])}")
    if img.mode != "RGBA":
        problems.append(f"{label}: mode {img.mode} != RGBA")
    bbox = img.getbbox()
    if bbox is None:
        problems.append(f"{label}: empty render")
        return problems
    tol = cfg["print"]["safe_area"]["tolerance_px"]
    x0, y0, x1, y1 = safe_box(cfg["print"])
    if (bbox[0] < x0 - tol or bbox[1] < y0 - tol
            or bbox[2] > x1 + tol or bbox[3] > y1 + tol):
        problems.append(
            f"{label}: ink bbox {bbox} escapes safe area {(x0, y0, x1, y1)} (tol {tol})"
        )
    hist = img.getchannel("A").histogram()
    coverage = 1 - hist[0] / (img.width * img.height)
    if coverage < 0.004:
        problems.append(f"{label}: ink coverage {coverage:.4%} suspiciously low")
    return problems


def png_chunks(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"{path} is not a PNG"
    chunks, off = [], 8
    while off < len(data):
        length, ctype = struct.unpack(">I4s", data[off:off + 8])
        chunks.append(ctype.decode("ascii"))
        off += 12 + length
    return chunks


def check_file(path):
    """Constraint 6: no metadata beyond structural chunks + physical DPI."""
    bad = [c for c in png_chunks(path) if c not in PNG_CHUNK_WHITELIST]
    if bad:
        return [f"{path.name}: forbidden PNG chunks {bad} — metadata must be stripped"]
    return []


def main():
    from .config import expand_jobs
    cfg = load_all()
    jobs = expand_jobs(cfg)
    problems = check_config(cfg, jobs)
    gates = {k: v.get("status") for k, v in cfg["clearances"].items()}
    print(f"preflight: {len(jobs)} jobs from {len(cfg['designs'])} designs")
    print(f"clearance gates: {gates}")
    if problems:
        print(f"\nFAIL — {len(problems)} problem(s):")
        for p in problems:
            print(f"  ✗ {p}")
        sys.exit(1)
    print("config preflight: OK")


if __name__ == "__main__":
    main()
