---
name: sumo-twin-calibration
description: Use when building the SUMO network, defining vehicle types, generating demand from observed flows, running calibration with libsumo, and exporting the replay.
---

# SUMO Twin Calibration

## Goal
Produces `calibration.json` and `replay.json` from observed flows.

## Inputs
- `observed.json` for the clip.
- `sumo/vtypes/indian_traffic.xml` and the clip's `.net.xml`.

## Steps
1. `demand_gen.py`: generate `routes.rou.xml` from per-approach, per-class Poisson flows.
2. `calibrate.py`: grid search over `demandScale` x `speedFactor` (<= 30 libsumo runs).
3. Write `calibration.json` with per-approach errors.
4. `replay_export.py`: one final libsumo run; log vehicle positions at `SUMO_REPLAY_HZ` Hz.
   Delta-encode to integers (decimetres). Write `replay.json`.

## Pitfalls
- Set `SUMO_HOME` before importing libsumo.
- Use `--no-step-log` in sumo config to suppress verbose step logs.
- Keep replay under 5 MB total (delta encoding + integer positions helps).
