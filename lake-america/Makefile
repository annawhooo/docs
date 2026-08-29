PY := python3

.PHONY: setup preflight render phase1 phase2 geometry manifest listings previews all clean

setup:
	$(PY) -m pip install -r requirements.txt

preflight:
	$(PY) -m src.preflight

# Phase 1 is the time-sensitive batch — ship first
phase1:
	$(PY) -m src.render --phase 1

phase2:
	$(PY) -m src.render --phase 2

render:
	$(PY) -m src.render

# regenerate the cached lake asset from Natural Earth (network)
geometry:
	$(PY) scripts/extract_lake.py

manifest:
	$(PY) -m src.manifest

# refuses a clean listings.csv until upload gates in config/clearances.yaml clear
listings:
	$(PY) -m src.listings

previews:
	$(PY) -m src.previews

all: preflight render manifest previews listings

clean:
	rm -rf out/
