"""listings.csv generator — one row per listing (per town/variant for
templated designs), with title, description, tags, platform routing, mature
flag and seasonal window. This file is as much of the deliverable as the PNGs.

Upload gating: while any clearance gate marked `gate: upload` in
config/clearances.yaml is not `cleared` (USPTO Class 025 today), the file is
written as out/listings.UNCLEARED.csv and the build exits non-zero — the
draft exists for review, but nothing claims to be upload-ready.
"""
import csv
import sys

from .config import expand_jobs, load_all
from .paths import OUT

COLUMNS = [
    "id", "slug", "phase", "genre", "title", "description", "tags",
    "platforms", "mature", "seasonal_from", "seasonal_to", "colorways", "files",
]


def rows(cfg):
    for job in expand_jobs(cfg):
        d = job.design
        seasonal = d.get("seasonal") or {}
        files = [job.filename(cw) for cw in job.colorways]
        if "pocket" in (d.get("variants") or []):
            files += [job.filename(cw, "pocket") for cw in job.colorways]
        yield {
            "id": job.id,
            "slug": job.slug,
            "phase": d["phase"],
            "genre": d["genre"],
            "title": job.listing["title"],
            "description": " ".join(job.listing["description"].split()),
            "tags": "|".join(str(t) for t in job.listing["tags"]),
            "platforms": "|".join(d["platforms"]),
            "mature": "true" if d.get("mature") else "false",
            "seasonal_from": seasonal.get("list_from", ""),
            "seasonal_to": seasonal.get("list_to", ""),
            "colorways": "|".join(job.colorways),
            "files": "|".join(files),
        }


def main():
    cfg = load_all()
    blocked = {
        name: g for name, g in cfg["clearances"].items()
        if g.get("gate") == "upload" and g.get("status") != "cleared"
    }
    OUT.mkdir(parents=True, exist_ok=True)
    filename = "listings.UNCLEARED.csv" if blocked else "listings.csv"
    path = OUT / filename
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        count = 0
        for row in rows(cfg):
            w.writerow(row)
            count += 1
    print(f"wrote {path} ({count} listings)")
    if blocked:
        print("\nNOT CLEARED FOR UPLOAD — unresolved upload gates:")
        for name, g in blocked.items():
            print(f"  ✗ {name}: {g.get('status')} (checked {g.get('checked')})")
        print("Resolve in config/clearances.yaml (status: cleared) to emit listings.csv.")
        sys.exit(1)


if __name__ == "__main__":
    main()
