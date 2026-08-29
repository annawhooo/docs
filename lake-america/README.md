# Lake America POD — batch t-shirt graphics generator

Typography-driven, print-ready t-shirt graphics for the Lake America merch
project (Lake Ontario federal renaming, EO of 2026-08-27), generated
programmatically and reproducibly. Built 2026-08-29 from the project handoff.

**Status: all 15 Code-scoped designs (Phase 1 + Phase 2) render clean through
preflight — 30 listings, 62 master artworks, 252 platform files.** The
listings generator is deliberately gated: see [Before you upload](#before-you-upload-anything).

Committed contact sheets: [`previews/`](previews/) — start with
[phase1_light.png](previews/phase1_light.png),
[phase2_light.png](previews/phase2_light.png),
[E01_towns_light.png](previews/E01_towns_light.png),
[full_variants.png](previews/full_variants.png).

## Quickstart

```bash
cd lake-america
make setup            # pip install Pillow PyYAML numpy
make preflight        # config checks (§8 rejection triggers) — fails on any hit
make phase1           # the time-sensitive trend batch
make render           # everything: 62 artworks + all platform exports
make previews         # contact sheets into previews/
make listings         # -> out/listings.UNCLEARED.csv until gates clear (exit 1)
```

Output lands in `out/` (gitignored, deterministic — regenerate at will):

```
out/master/{id}/{id}_{slug}_{colorway}.png      5000x6000  the source of truth
out/amazon/{id}/...                             4500x5400  Amazon Merch template
out/teepublic/{id}/...                          5000x5500  enables ALL TeePublic products
out/redbubble/{id}/...                          5000x6000  master passthrough
out/listings[.UNCLEARED].csv                    one row per listing
```

Everything is config-driven: adding a town, a DAD-variant, or a colorway is a
YAML edit in `config/`, no code change.

## Resolution: what changed from the handoff and why

The handoff's specs were flagged unverified; they were checked against live
platform pages on 2026-08-29 (sources in the table below):

* **Amazon Merch 4500x5400 @300dpi — confirmed** (via current secondary
  guides; Amazon's own spec page is login-gated — re-check from a logged-in
  account before first upload).
* **Redbubble — confirmed fine**: accepts up to 13500x13500; standard-tee min
  2400x3200, premium 2875x3900, men's graphic 3873x4814.
* **TeePublic 2400x3200 — STALE.** Current uploader: minimum 1500x1995 px of
  ink, and the **file must be ≥5000x5500 px to enable all products**.

Consequence: the master is **5000x6000 px @300dpi** (was going to be
4500x5400) so that every platform file is produced by **downscaling or
transparent padding only** — never upscaling, never stretching, never
cropping. Aspect ratios differ per platform (5:6 master, 5:6 Amazon, 10:11
TeePublic), so exports scale-to-fit and pad with transparency.

Safe print area is unchanged from the handoff: all ink inside a 12x16 in box
centered on the canvas, inset 5% per side (= 3240x4320 px). Preflight
measures the actual alpha bounding box of every render and fails the build if
ink escapes.

## The design roster

Phase 1 (trend — ship first): T01 five-lakes stack (flag-fill `full`
variant), T02 Ontario Who?, T03 Canadian Tears nutrition-panel parody, T04
Not Sorry, T05 We Bought the Lake (RB/TP only), T06 Suck It Ontario (RB/TP
only).

Phase 2 (evergreen): E01 hyperlocal town template (12 towns), E02
DAD/PAPA/GRANDPA/POPS/UNCLE, E03 brewing-co badge, E04 lousy-shirt souvenir,
E05 I Survived (distressed), E06 ice fishing (distressed, list Nov–Feb), E07
retro sunset grid (`full` synthwave variant), E08 union-patch Local 2026
(plus pocket-print files), E09 1812 naval-heritage shield.

Phase 3 (illustration: I01–I05) is **not** built here, per the handoff — that
work goes to Canva / stock / an illustrator. I03 (bass fishing) is the one
worth paying for first.

### E01 town roster — verification results

The handoff required every town to sit on the lake or its immediate
shoreline. Three starter towns failed and are excluded (kept in
`config/towns.yaml` with `verified: false` and the reason):

* **Buffalo NY** — on Lake *Erie* / Niagara River head, not Lake Ontario.
* **Watertown NY** — ~8 mi inland on the Black River (Sackets Harbor, already
  in the list, is its port and covers that market).
* **Alexandria Bay NY** — St. Lawrence River, well downstream of the lake.

**Pulaski NY** is borderline (~3.5 mi up the Salmon River) but kept for the
lake-run salmon fishery identity — flip its flag if you want strict
shoreline-only. Three verified shoreline towns were added to backfill:
**Sodus Point, Henderson Harbor, Chaumont**. Net: 12 verified towns. The E01
layout drops a star on each town's actual lat/lon through the same projection
as the lake polygon.

## Preflight — §8 rejection triggers as code

`make preflight` (also runs automatically before every render; output checks
run on every rendered master):

1. **No real person's name/likeness** — the pipeline is typography + simple
   vectors only (no image inputs at all); every string that can reach a shirt
   or listing is scanned against `config/denylist.yaml` person names.
2. **No trademarked slogans** — same scan, `slogans` list.
3. **No official seals/insignia** — asset-free badge styling plus an
   `insignia_terms` scan (E08/E09 are *styled like* patches, reproduce
   nothing real, and name no agency).
4. **Profanity routing** — word-boundary scan (so "bass" ≠ "ass"): any hit
   forces the design off Amazon; strong hits require `mature: true`
   (Redbubble/TeePublic mature-content flag); strong profanity in listing
   metadata fails outright. T05/T06 route `[redbubble, teepublic]` and the
   export step physically honors it (no files in `out/amazon/`).
5. **Trademark clearance** — a manual gate in `config/clearances.yaml`, see
   below.
6. **Metadata stripping** — every written PNG is re-parsed; any chunk beyond
   IHDR/pHYs/IDAT/IEND (no EXIF, no text, no software tags) fails the build.
   pHYs is kept deliberately: it carries the 300-DPI declaration and nothing
   else.

Plus output sanity: exact master dimensions, RGBA, ink inside the safe area,
non-trivial ink coverage. And a town-coordinates sanity check that would have
caught Buffalo.

## Before you upload anything

`config/clearances.yaml` tracks the manual gates. **The USPTO gate is the
open one, and it is not theoretical:**

> **"LAKE AMERICA", Serial 50075823** — filed **2026-08-27 (the day of the
> EO)**, Class 025 primary (shirts, sweatshirts, hats...), intent-to-use,
> status **LIVE / Awaiting Examination**. Verified against USPTO TSDR
> (tsdr.uspto.gov/statusview/sn50075823). A second pending "LAKE AMERICA"
> filing (Gwr Commerce LLC) surfaced in mirrors, not yet fully verifiable.
> Mirrors lag 1–2 days, so Aug 28–29 filings are still invisible — re-run
> tmsearch.uspto.gov directly around Sept 3 and monthly after.

Context that cuts the other way: every bare-phrase "Gulf of America" Class
025 application **died** on geographic-descriptiveness / failure-to-function
/ ornamental-use refusals, and there is no existing "Lake America"
registration in any class. Practical read: infringement exposure for
ornamental front-of-shirt use is low, but **Amazon's scanner auto-flags LIVE
applications regardless of merit** for the ~8 months this sits awaiting
examination — expect possible Merch rejections, keep "Lake America"
decorative (never a store/brand name), and document first-use dates.

Until you flip that gate to `cleared`, `make listings` writes
`listings.UNCLEARED.csv` and exits non-zero. That's the build refusing to
call anything upload-ready, per the handoff.

Policy verification (2026-08-29, live official pages): Redbubble and
TeePublic both allow political satire; adult language is fine **flagged
mature** (T05/T06 are, in `designs.yaml` and the CSV). Note the mature flag
keeps work out of off-site search indexing on Redbubble — accepted cost.
Amazon profanity policy is login-gated; secondary consensus says adult-only
sizing might pass, but T05/T06 stay off Amazon anyway (handoff decision).

**Account structure — handoff correction**: Redbubble *officially permits*
multiple accounts (combined 30 uploads/day; evasion closes all) and TeePublic
*officially permits* multiple storefronts under separate accounts. Amazon
remains strictly one account per person. The one-shop / tags-and-titles
strategy stands as the operational default, but genre-split storefronts on
RB/TP are an option the handoff thought was closed.

## Fonts

Local/OS fonts are **not** used — every family is vendored in `assets/fonts/`
under the SIL Open Font License 1.1 (commercial print use permitted), each
with its `OFL.txt`. This is what makes the build portable (desktop or
container) *and* license-clean, which beats the handoff's desktop-fonts plan
on both axes. `fonts-manifest.json` (generated: `make manifest`) logs name,
file, source URL, and license per family and per design.

Families: Anton (heavy condensed), Archivo Black, Barlow + Barlow Condensed
(3 weights), Graduate (collegiate), Alfa Slab One (slab display), Rye (label
display), Righteous (retro display), Alegreya SC (small-caps serif). The
distressed designs use clean type + seeded procedural grunge masks rather
than a "distressed font" — same look, no extra license, fully deterministic.

## Lake geometry

`assets/geometry/lake-ontario.json` + `.svg` — the real Lake Ontario polygon
from Natural Earth `ne_10m_lakes` (public domain), simplified
Douglas–Peucker to 320 vertices, local-equirectangular projected, cached in
the repo so builds are offline and deterministic. Two weights (outline /
solid) as specified. Regenerate with `make geometry`
(`scripts/extract_lake.py`). The projection parameters ride along in the
JSON, which is how E01 places town stars from raw lat/lon.

## Repo layout

```
lake-america/
  config/            designs.yaml towns.yaml colorways.yaml print.yaml
                     denylist.yaml clearances.yaml
  assets/fonts/      vendored OFL families (+ licenses)
  assets/geometry/   cached lake polygon (json + svg)
  src/               render.py preflight.py export.py listings.py manifest.py
                     previews.py text.py geometry.py shapes.py textures.py
  src/layouts/       one module per layout family (9 families)
  scripts/           extract_lake.py (Natural Earth -> cached asset)
  previews/          committed contact sheets
  fonts-manifest.json
  out/               gitignored render output
```

## Open items from the handoff

- [x] Redbubble / Amazon master resolution — verified 2026-08-29 (Amazon via
      secondary; re-check logged-in). TeePublic minimum corrected to
      5000x5500-for-all-products; master raised to 5000x6000.
- [x] Amazon profanity policy — secondary consensus only (official page
      login-gated); T05/T06 stay off Amazon regardless.
- [x] Redbubble/TeePublic political content — allowed, mature-flag rules
      confirmed on live official pages.
- [x] Multi-account policies — verified live; handoff assumption corrected
      (RB/TP allow multiples; Amazon doesn't).
- [x] USPTO Class 025 — searched 2026-08-29: **live filing found (SN
      50075823)**, sweep incomplete (mirrors lag); gate stays un-cleared.
      Re-run ~Sept 3.
- [x] Font licenses — all OFL 1.1, bundled, logged in fonts-manifest.json.
- [ ] Illustrator for Phase 3 (I03 first) — still a human decision.
- [ ] Anna: review the found trademark filing and decide whether to flip
      `uspto_class_025` to `cleared` (ornamental use, no store branding) or
      hold the Amazon uploads.
