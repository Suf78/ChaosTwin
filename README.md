# ChaosTwin

![ChaosTwin Scene Overlay](docs/assets/scene_overlay.jpg)

**Turn a plain traffic video into a calibrated Eclipse SUMO sublane digital twin and an optimized signal plan.**

**Live Web App (Smoke Test Demo):** https://web-ten-gamma-3alymfjm5v.vercel.app

| Part | Status | Implementation |
|---|---|---|
| Video ingest, data schemas | **Built** | `pipeline/ingest/ingest.py`, `pipeline/schemas/models.py` (`schemaVersion: 2`) |
| Scene geometry & homography | **Built** | `pipeline/scene/click_tool.py` (OpenCV click tool + `cv2.findHomography`) |
| Vehicle detection & counting | **Built** | `pipeline/perception/yolo_world.py` (`YOLOv8s-Worldv2` + `ByteTrack`, `AGPL-3.0`), `pipeline/analytics/` |
| Digital twin (SUMO) | **Built** | `pipeline/twin/` (`Eclipse SUMO 1.26.0`, `--lefthand`, `--lateral-resolution 0.4`) |
| Signal plan search | **Built** | `pipeline/planner/webster.py` & `search.py` (3 select seeds, 5 report seeds) |
| Web UI | **Built** | Cockpit-free, key-free Next.js 15 app in `web/` (reads `results.json` bundles only) |

> Specs live in [`docs/PRD.md`](docs/PRD.md), [`docs/TECHNICAL.md`](docs/TECHNICAL.md), [`docs/FRONTEND_DESIGN.md`](docs/FRONTEND_DESIGN.md), and [`docs/PLAN.md`](docs/PLAN.md).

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
  - Cockpit-free, key-free Next.js 15 frontend with synchronized Reality vs. Twin player, vehicle class filters, signal plan comparison, Calibration & Accuracy report, and dataset explorer.

---

## Pipeline Smoke Test (Not Measured Accuracy)

> **Important:** The bundled `sample-2` clip is a **pipeline smoke test only**, not an accuracy benchmark or an Indian junction evaluation:
> - **Source clip**: Downtown Coldwater, Michigan, USA (CBPU Fiber Webcam, 50.01 s). Confirm republishing permission or replace with your own recorded Indian junction clip before sharing widely.
> - **Left-hand vs. right-hand mismatch**: The SUMO network is built with `--lefthand` for Indian left-hand traffic, whereas Coldwater, Michigan drives on the right. Therefore, the Coldwater delay figures do not represent that Michigan junction.
> - **Why it is only a smoke test**: It contains only **18** stop-line vehicle crossings across 2 active approaches (`east` and `west` had `0` crossings in the unseen second half), uses **assumed** baseline timings (`40s/40s` green, `3s` yellow, `2s` all-red), and has **no hand count** (`data/ground_truth.csv` is absent).

| Clip | Manual count (`data/ground_truth.csv`) | ChaosTwin crossing count | Count error | Unseen-half smoke-test error | Simulated delay (5 unseen SUMO seeds) |
|---|---|---|---|---|---|
| `sample-2` (Coldwater, MI — smoke test) | `not measured` | `18` crossings (`61` tracks) | `not measured` | `0.00%` (18 crossings; 2 approaches had 0 traffic) | `19.16s` assumed baseline -> `9.63s` Webster -> `1.68s` grid search |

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
python -m pipeline.run --clip sample-2 --title "My Junction" --location "City"
python -m pipeline.scene.click_tool --clip sample-2   # interactive zone & 4-point homography click tool
make bundle-validate                                 # validate all web/public/data/*/results.json against schemaVersion 2
make web                                             # start Next.js dev server at http://localhost:3000
```

---

## Licence

- **ChaosTwin / Ultralytics (`ultralytics`)**: **GNU Affero General Public License v3.0 (AGPL-3.0)** — see [`LICENSE`](LICENSE).
- **Eclipse SUMO**: **EPL-2.0**.
