"""Main renderer CLI.

    python -m src.render                    # render everything, all colorways
    python -m src.render --ids T01,T05      # subset
    python -m src.render --phase 1          # trend batch
    python -m src.render --colorway dark    # one colorway
    python -m src.render --master-only      # skip platform exports (fast QA)

Preflight (config-level) always runs first and failures abort before any
pixel is drawn; output-level preflight runs on every rendered master and
failures abort before anything is written.
"""
import argparse
import sys
import time

from . import export, preflight
from .config import expand_jobs, load_all
from .context import Ctx
from .layouts import LAYOUTS


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", help="comma-separated design ids")
    ap.add_argument("--phase", type=int, choices=[1, 2])
    ap.add_argument("--colorway", choices=["light", "dark", "full"])
    ap.add_argument("--master-only", action="store_true",
                    help="write only out/master (skip platform exports)")
    args = ap.parse_args(argv)

    cfg = load_all()
    all_jobs = expand_jobs(cfg)
    problems = preflight.check_config(cfg, all_jobs)
    if problems:
        print(f"preflight FAIL — {len(problems)} problem(s):")
        for p in problems:
            print(f"  ✗ {p}")
        return 1

    ids = set(args.ids.split(",")) if args.ids else None
    jobs = expand_jobs(cfg, ids=ids, phase=args.phase)
    if ids:
        missing = ids - {j.id for j in jobs}
        if missing:
            print(f"unknown ids: {sorted(missing)}")
            return 1
    if not jobs:
        print("nothing to render")
        return 1

    t0 = time.time()
    count = 0
    for job in jobs:
        layout_name = job.design["layout"]
        if layout_name not in LAYOUTS:
            print(f"  ✗ {job.id}: unknown layout {layout_name!r}")
            return 1
        fn = LAYOUTS[layout_name]
        for cw in job.colorways:
            if args.colorway and cw != args.colorway:
                continue
            label = f"{job.id} {job.slug} [{cw}]"
            img = fn(job, Ctx.make(cfg, cw))
            out_problems = preflight.check_output(img, cfg, label)
            if out_problems:
                print(f"  ✗ output preflight FAIL:")
                for p in out_problems:
                    print(f"      {p}")
                return 1
            if args.master_only:
                from .paths import OUT
                path = OUT / "master" / job.id / job.filename(cw)
                export.save_png(img, path, cfg["print"]["master"]["dpi"])
            else:
                export.export_master(job, cw, img, cfg)
                if "pocket" in (job.design.get("variants") or []):
                    export.export_pocket(job, cw, img, cfg)
            count += 1
            print(f"  ✓ {label}  ({time.time() - t0:.0f}s)")
    print(f"rendered {count} artworks from {len(jobs)} jobs in {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
