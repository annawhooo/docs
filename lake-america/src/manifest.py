"""Generate fonts-manifest.json: font name, source, and license per design."""
import json
from datetime import date

from .config import load_all
from .fonts import FAMILIES
from .paths import MANIFEST


def build():
    cfg = load_all()
    used = {}
    designs = {}
    for d in cfg["designs"]:
        roles = d.get("fonts") or {}
        designs[d["id"]] = {
            "name": d["name"],
            "roles": roles,
            "families": sorted(set(roles.values())),
        }
        for fam in roles.values():
            used[fam] = FAMILIES[fam]
    return {
        "generated": str(date.today()),
        "note": (
            "All fonts are bundled in assets/fonts/ under the SIL Open Font "
            "License 1.1 — commercial print use permitted, no attribution "
            "required on product. Each family ships with its OFL.txt. "
            "No OS-bundled fonts are used."
        ),
        "families": {
            k: {
                "name": f.display_name,
                "file": f"assets/fonts/{f.file}",
                "source": f.source,
                "source_url": f.source_url,
                "license": f.license,
                "license_file": f.license_file,
            }
            for k, f in sorted(used.items())
        },
        "designs": designs,
    }


def main():
    MANIFEST.write_text(json.dumps(build(), indent=2) + "\n")
    print(f"wrote {MANIFEST}")


if __name__ == "__main__":
    main()
