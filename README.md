# ChaosTwin

![ChaosTwin Hero Banner](docs/assets/hero_banner.jpg)

**Turn a plain traffic video into a calibrated Eclipse SUMO sublane digital twin and an optimized signal plan.**

**Live Web App:** https://web-ten-gamma-3alymfjm5v.vercel.app

| Part | Status | Implementation |
|---|---|---|
| Video ingest, data schemas | **Built** | `pipeline/ingest/ingest.py`, `pipeline/schemas/models.py` (`schemaVersion: 2`) |
| Scene geometry & homography | **Built** | `pipeline/scene/click_tool.py` (OpenCV click tool + `cv2.findHomography`) |
| Vehicle detection & counting | **Built** | `pipeline/perception/yolo_world.py` (`YOLOv8s-Worldv2` + `ByteTrack`, `AGPL-3.0`), `pipeline/analytics/` |
| Digital twin (SUMO) | **Built** | `pipeline/twin/` (`Eclipse SUMO 1.26.0`, `--lefthand`, `--lateral-resolution 0.4`) |
| Signal plan search | **Built** | `pipeline/planner/webster.py` & `search.py` (3 select seeds, 5 report seeds) |
| Web UI | **Built** | Next.js 15 app in `web/` (deployed on Vercel, zero API keys required) |

> Specs live in [`docs/PRD.md`](docs/PRD.md), [`docs/TECHNICAL.md`](docs/TECHNICAL.md), [`docs/FRONTEND_DESIGN.md`](docs/FRONTEND_DESIGN.md), and [`docs/PLAN.md`](docs/PLAN.md).

ChaosTwin takes fixed-camera intersection video, detects and tracks vehicles with **Ultralytics YOLO-World + ByteTrack** (`AGPL-3.0`), counts stop-line crossings and queue lengths, calibrates a left-hand-drive **Eclipse SUMO 1.26.0** sublane digital twin on the first half of the clip (evaluating on the unseen second half), and scores **Webster** and **grid-search** signal plans in SUMO before anything touches a real intersection.

---

## What Works Today

- **Stage 0 — Ingest (`pipeline/ingest/ingest.py`)**: Probes, hashes (SHA-256), transcodes to 10 FPS H.264 MP4 (`faststart`), probes transcoded dimensions/codec, and extracts `poster.jpg`. Supports `--force` to rerun.
- **Stage 1a — Scene Geometry (`pipeline/scene/click_tool.py`)**: Interactive OpenCV click tool (or `--spec` JSON) for stop lines, entry zones, queue zones, and 4-point ground homography (`cv2.findHomography`), writing validated `scene.json` and `scene_overlay.jpg`.
- **Stage 1b & 2 — Perception & Analytics (`pipeline/perception/`, `pipeline/analytics/`)**:
  - `YoloWorldDetector` (`yolov8s-worldv2.pt` + `bytetrack.yaml`) with disk caching by `(videoHash, model, prompts)`.
  - Canonical class mapping (`pipeline/classes.py`): `car`, `motorcycle`, `auto rickshaw` -> `auto_rickshaw`, `bus`, `truck`.
  - Pure analytics: stop-line crossing counts with a 3.0 s refractory window, 10 s binned flows, queue zone occupancy, turn ratios, and homography-based speeds (omitted when homography is absent).
  - Ground-truth evaluation (`pipeline/analytics/evaluate.py`) against `data/ground_truth.csv`; reports `not measured` (`0.0`) when `ground_truth.csv` is absent.
- **Stage 3 — SUMO Sublane Twin (`pipeline/twin/`)**:
  - Left-hand-drive 4-way network (`sumo/network/junction.net.xml`, `netconvert --lefthand`) with `indian_traffic.xml` vTypes (`--lateral-resolution 0.4`).
  - Calibrates `demandScale` and `speedFactorScale` on the first half of the clip (<= 30 runs) and reports per-approach error on the unseen second half across 3 seeds.
- **Stage 4 — Signal Plan Search (`pipeline/planner/`)**:
  - Webster cycle formula (`C = (1.5L + 5) / (1 - Y)`, saturation flow assumption `1800 PCU/hr`, oversaturation flag when `Y >= 1.0`).
  - Grid search over cycle lengths (`40–120 s`), min green `7 s`, yellow `3 s`, all-red `2 s`. Selects on 3 seeds, reports all plans on 5 different seeds (`meanDelaySec`, `p95DelaySec`, `meanQueue`, `throughputVph`), including uninserted-vehicle horizon penalties.
  - Template explanation populated strictly from SUMO evaluation numbers.
- **Stage 5 & Web UI (`pipeline/bundle/`, `web/`)**:
  - Writes `results.json` (`schemaVersion: 2`, `< 5 MB`), `video.mp4`, and `poster.jpg` into `web/public/data/<clipHash>/`.
  - Next.js 15 frontend with synchronized Reality vs. Twin player, vehicle class filters, signal plan comparison, and a Calibration & Accuracy report — works with zero API keys.

---

## Measured Accuracy & Signal Results

| Clip | Manual count (`data/ground_truth.csv`) | ChaosTwin crossing count | Count error | Unseen-half calibration error | Delay change (5 unseen SUMO seeds) |
|---|---|---|---|---|---|
| `sample-2` (50.01 s) | `not measured` | `18` crossings (`61` tracks) | `not measured` | `0.00%` (overall, seeds `[101, 202, 303]`) | `-91.2%` (`19.16s` assumed 90s baseline -> `1.68s` grid search 50s; Webster 59s = `9.63s`) |

> **Notes on measurements:**
> - Baseline signal timings for `sample-2` are **assumed** (`40s/40s` green, `3s` yellow, `2s` all-red) because no on-site signal timing log was available.
> - `sample-2` has no `data/ground_truth.csv` hand count yet, so `countConfidence` is `0.0` (`not measured`).
> - Zero-shot `yolov8s-worldv2` recorded `0` motorcycle crossings on `sample-2`; fine-tuning on a labelled Indian traffic dataset (checking dataset licence) is recommended for two-wheelers and auto-rickshaws.

---

## Prerequisites & Setup

- **Node.js** (LTS) + **pnpm**
- **Python 3.12+**
- **ffmpeg** / **ffprobe** on `PATH`
- **Eclipse SUMO 1.26.0** (`eclipse-sumo`, `libsumo`, `sumolib`)

```bash
git clone https://github.com/Suf78/ChaosTwin.git && cd ChaosTwin
make setup          # installs pipeline/requirements.txt and web/ dependencies
make check          # ruff check + pytest + bundle-validate
```

## Running Locally

```bash
python -m pipeline.run --clip sample-2       # run full pipeline (skipping cached stages; add --force to rerun)
python -m pipeline.scene.click_tool --clip sample-2   # interactive zone & 4-point homography click tool
make bundle-validate                         # validate all web/public/data/*/results.json against schemaVersion 2
make web                                     # start Next.js dev server at http://localhost:3000
```

---

## Licence

- **Ultralytics (`ultralytics`)** is licensed under **AGPL-3.0**. Keep this repository public and comply with AGPL-3.0 terms when distributing or serving modifications.
- **Eclipse SUMO** is licensed under **EPL-2.0**.
