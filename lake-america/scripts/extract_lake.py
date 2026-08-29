#!/usr/bin/env python3
"""Extract the Lake Ontario polygon from Natural Earth 10m lakes and cache it
as a repo asset (SVG + JSON), so builds are deterministic and offline.

Source: Natural Earth ne_10m_lakes (public domain, no attribution required).
        https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_lakes.geojson

Usage:
    python scripts/extract_lake.py                # downloads source
    python scripts/extract_lake.py --source path/to/ne_10m_lakes.geojson

Output:
    assets/geometry/lake-ontario.json   # normalized points + projection params (renderer input)
    assets/geometry/lake-ontario.svg    # outline + solid weights (human/tool reference)

Notes:
  * Only the exterior ring is kept. The Natural Earth feature carries island
    holes; at shirt scale they render as specks, so they are dropped.
  * Projection is a local equirectangular (x scaled by cos of the lake's mid
    latitude) — fine at this extent, and it keeps town lat/lon -> xy mapping
    trivial for the E01 marker.
  * Simplification is Douglas–Peucker, tolerance auto-tuned until the vertex
    count lands in TARGET_RANGE (per handoff: roughly 200–400).
"""
import argparse
import json
import math
import sys
import urllib.request
from pathlib import Path

SOURCE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_lakes.geojson"
FEATURE_NAME = "Lake Ontario"
TARGET_RANGE = (200, 400)
TARGET_COUNT = 320

REPO = Path(__file__).resolve().parents[1]
OUT_JSON = REPO / "assets" / "geometry" / "lake-ontario.json"
OUT_SVG = REPO / "assets" / "geometry" / "lake-ontario.svg"


def perp_dist(pt, a, b):
    (px, py), (ax, ay), (bx, by) = pt, a, b
    dx, dy = bx - ax, by - ay
    if dx == dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def douglas_peucker(points, tol):
    """Iterative DP so a 400-point ring can't hit recursion limits."""
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 <= i0 + 1:
            continue
        dmax, imax = -1.0, None
        for i in range(i0 + 1, i1):
            d = perp_dist(points[i], points[i0], points[i1])
            if d > dmax:
                dmax, imax = d, i
        if dmax > tol:
            keep[imax] = True
            stack.append((i0, imax))
            stack.append((imax, i1))
    return [p for p, k in zip(points, keep) if k]


def simplify_to_count(points, lo_hi=TARGET_RANGE, target=TARGET_COUNT):
    lo, hi = 0.0, 0.2  # tolerance bounds in projected degrees
    best = points
    for _ in range(48):
        mid = (lo + hi) / 2
        simplified = douglas_peucker(points, mid)
        n = len(simplified)
        if lo_hi[0] <= n <= lo_hi[1]:
            best = simplified
            if n > target:
                lo = mid
            else:
                hi = mid
        elif n > lo_hi[1]:
            lo = mid
        else:
            hi = mid
    n = len(best)
    if not (lo_hi[0] <= n <= lo_hi[1]):
        sys.exit(f"simplification failed to land in {lo_hi}: got {n}")
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="local ne_10m_lakes.geojson (skips download)")
    args = ap.parse_args()

    if args.source:
        raw = Path(args.source).read_text()
    else:
        print(f"downloading {SOURCE_URL} ...")
        raw = urllib.request.urlopen(SOURCE_URL, timeout=120).read().decode("utf-8")
    data = json.loads(raw)

    feature = next(
        (f for f in data["features"] if (f["properties"].get("name") or "") == FEATURE_NAME),
        None,
    )
    if feature is None:
        sys.exit(f"feature {FEATURE_NAME!r} not found in source")
    geom = feature["geometry"]
    if geom["type"] != "Polygon":
        sys.exit(f"expected Polygon, got {geom['type']}")
    exterior = [(float(lon), float(lat)) for lon, lat in geom["coordinates"][0]]
    if exterior[0] == exterior[-1]:
        exterior = exterior[:-1]

    lats = [lat for _, lat in exterior]
    lons = [lon for lon, _ in exterior]
    lat_mid = (min(lats) + max(lats)) / 2
    cos_lat = math.cos(math.radians(lat_mid))

    projected = [((lon) * cos_lat, -lat) for lon, lat in exterior]
    simplified = simplify_to_count(projected)

    xs = [x for x, _ in simplified]
    ys = [y for _, y in simplified]
    x0, y0 = min(xs), min(ys)
    width = max(xs) - x0
    height = max(ys) - y0
    norm = [[round((x - x0) / width, 5), round((y - y0) / width, 5)] for x, y in simplified]
    aspect = round(height / width, 5)

    payload = {
        "name": FEATURE_NAME,
        "source": "Natural Earth ne_10m_lakes (public domain)",
        "source_url": SOURCE_URL,
        "vertex_count": len(norm),
        "aspect": aspect,  # height / width in normalized units
        "projection": {
            "kind": "local equirectangular",
            "lat_mid": round(lat_mid, 6),
            "cos_lat_mid": round(cos_lat, 8),
            # lat/lon -> normalized xy:  x = ((lon*cos_lat_mid) - x0) / width
            #                            y = ((-lat) - y0) / width
            "x0": round(x0, 8),
            "y0": round(y0, 8),
            "width": round(width, 8),
        },
        "points": norm,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=1) + "\n")

    # SVG reference: same path in two weights, 1000-unit-wide viewBox.
    sw, sh = 1000, round(1000 * aspect)
    d = "M " + " L ".join(f"{p[0]*1000:.1f} {p[1]*1000:.1f}" for p in norm) + " Z"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}">\n'
        f'  <!-- {FEATURE_NAME}, Natural Earth ne_10m_lakes (public domain), '
        f'{len(norm)} vertices -->\n'
        f'  <path id="outline" d="{d}" fill="none" stroke="#000" stroke-width="14" '
        f'stroke-linejoin="round"/>\n'
        f'  <path id="solid" d="{d}" fill="#000" stroke="none" visibility="hidden"/>\n'
        f"</svg>\n"
    )
    OUT_SVG.write_text(svg)
    print(f"wrote {OUT_JSON.relative_to(REPO)} ({len(norm)} vertices, aspect {aspect})")
    print(f"wrote {OUT_SVG.relative_to(REPO)}")


if __name__ == "__main__":
    main()
