# ChaosTwin

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](pipeline/requirements.txt)
[![Next.js 15](https://img.shields.io/badge/Next.js-15-black.svg)](web/package.json)
[![Eclipse SUMO 1.26.0](https://img.shields.io/badge/SUMO-1.26.0-orange.svg)](sumo/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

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

## What Approach & Why This Approach

ChaosTwin solves a practical problem: mixed urban traffic (cars, motorcycles, auto rickshaws, buses, trucks) is hard to measure without digging up roads for loop sensors or paying for cloud video APIs.

1. **Open-vocabulary tracking offline (`YOLO-World + ByteTrack`) instead of cloud APIs**
   - **What**: Runs `yolov8s-worldv2.pt` with custom class prompts (`car`, `motorcycle`, `auto rickshaw`, `bus`, `truck`) and `bytetrack.yaml` locally or on a free GPU, caching raw detections on disk by video hash.
   - **Why**: Works with zero API keys or per-frame billing, and supports non-Western classes like `auto rickshaw` without building a new detector from scratch.
2. **Human-clicked geometry (`click_tool.py`) instead of guessing road lines**
   - **What**: You click each approach's stop line, entry zone, queue zone, and 4 ground points with known meter distances on one video frame.
   - **Why**: Camera angles vary wildly. Clicking 4 ground points gives a real `cv2.findHomography` pixel-to-meter transform that can be visually checked in `scene_overlay.jpg`.
3. **Sublane left-hand SUMO twin (`--lefthand --lateral-resolution 0.4`) instead of strict lane-only simulation**
   - **What**: Models each road as 0.4 m sublanes so motorcycles and auto rickshaws can filter laterally instead of staying locked behind buses.
   - **Why**: Standard lane-based traffic simulators underestimate capacity and queue behavior at mixed-traffic junctions.
4. **First-half calibration, unseen second-half validation**
   - **What**: Tunes `demandScale` and `speedFactorScale` on the first half of the video (`<= 30` SUMO runs), then measures error on the unseen second half across 3 seeds.
   - **Why**: Reporting error on the same data used to fit parameters hides overfitting.
5. **Webster formula + SUMO grid search with uninserted-vehicle penalties**
   - **What**: Computes a classic Webster baseline (`C = (1.5L + 5) / (1 - Y)`), searches valid green splits (`40 to 120 s` cycle, `7 s` min green, `3 s` yellow, `2 s` all-red) on 3 seeds, and reports all plans on 5 different seeds.
   - **Why**: Penalizing vehicles that never enter a gridlocked network prevents broken signal plans from looking fast.
6. **Precomputed static bundles (`results.json`) for the web UI**
   - **What**: The Python pipeline exports a single validated `< 5 MB` `results.json` plus `video.mp4` and `poster.jpg` for Next.js.
   - **Why**: The web app needs zero backend servers or API keys at runtime, and every chart and metric comes straight from measured SUMO and pipeline outputs.

---

## Important Code Snippets

### 1. Open-vocabulary detection + tracking (`pipeline/perception/yolo_world.py`)

```python
model = YOLO(self.model_name)
model.set_classes(active_prompts)  # ["car", "motorcycle", "auto rickshaw", "bus", "truck"]

results = model.track(
    source=str(video),
    tracker="bytetrack.yaml",
    persist=True,
    stream=True,
    conf=self.conf,
    iou=self.iou,
    verbose=False,
)
```

### 2. Stop-line crossing with refractory window (`pipeline/analytics/counting.py`)

```python
if segments_intersect(p1, p2, q1, q2):
    prev_f = last_cross_frame.get(app.id)
    if prev_f is not None and (f_now - prev_f) < refractory_frames:
        continue  # ignore jitter / double counts across the stop line
    last_cross_frame[app.id] = f_now
    counts[(app.id, track.vehicle_class, b)] += 1
```

### 3. First-half calibration & unseen second-half check (`pipeline/twin/calibrate.py`)

```python
mid_bin = max(1, num_bins // 2)
obs_half1 = _observed_by_approach(observed, 0, mid_bin)
obs_half2 = _observed_by_approach(observed, mid_bin, num_bins)
# Fit (demandScale, speedFactorScale) on obs_half1, then evaluate on obs_half2 across 3 seeds
```

### 4. Uninserted-vehicle delay penalty (`pipeline/planner/search.py`)

```python
# Account for EVERY scheduled vehicle, including uninserted ones
all_delays: list[float] = []
for vid, depart_t in scheduled.items():
    if vid in inserted_ids:
        all_delays.append(veh_acc_wait.get(vid, 0.0))
    else:
        all_delays.append(max(0.0, duration_sec - depart_t))
```

---

## What Works Today

- **Stage 0: Ingest (`pipeline/ingest/ingest.py`)**: Probes, hashes (SHA-256), transcodes to 10 FPS H.264 MP4 (`faststart`), probes transcoded dimensions and codec, and extracts `poster.jpg`. Supports `--force` to rerun.
- **Stage 1a: Scene Geometry (`pipeline/scene/click_tool.py`)**: Interactive OpenCV click tool (or `--spec` JSON) for stop lines, entry zones, queue zones, and 4-point ground homography (`cv2.findHomography`), writing validated `scene.json` and `scene_overlay.jpg`.
- **Stage 1b & 2: Perception & Analytics (`pipeline/perception/`, `pipeline/analytics/`)**:
  - `YoloWorldDetector` (`yolov8s-worldv2.pt` + `bytetrack.yaml`) with disk caching by `(videoHash, model, prompts)`.
  - Canonical class mapping (`pipeline/classes.py`): `car`, `motorcycle`, `auto rickshaw` -> `auto_rickshaw`, `bus`, `truck`.
  - Pure analytics: stop-line crossing counts with a 3.0 s refractory window, 10 s binned flows, queue zone occupancy, turn ratios, and homography-based speeds (omitted when homography is absent).
  - Ground-truth evaluation (`pipeline/analytics/evaluate.py`) against `data/ground_truth.csv`; reports `not measured` (`0.0`) when `ground_truth.csv` is absent.
- **Stage 3: SUMO Sublane Twin (`pipeline/twin/`)**:
  - Left-hand-drive 4-way network (`sumo/network/junction.net.xml`, `netconvert --lefthand`) with `indian_traffic.xml` vTypes (`--lateral-resolution 0.4`).
  - Calibrates `demandScale` and `speedFactorScale` on the first half of the clip (`<= 30` runs) and reports per-approach error on the unseen second half across 3 seeds.
- **Stage 4: Signal Plan Search (`pipeline/planner/`)**:
  - Webster cycle formula (`C = (1.5L + 5) / (1 - Y)`, saturation flow assumption `1800 PCU/hr`, oversaturation flag when `Y >= 1.0`).
  - Grid search over cycle lengths (`40 to 120 s`), min green `7 s`, yellow `3 s`, all-red `2 s`. Selects on 3 seeds, reports all plans on 5 different seeds (`meanDelaySec`, `p95DelaySec`, `meanQueue`, `throughputVph`), including uninserted-vehicle horizon penalties.
  - Template explanation populated strictly from SUMO evaluation numbers.
- **Stage 5 & Web UI (`pipeline/bundle/`, `web/`)**:
  - Writes `results.json` (`schemaVersion: 2`, `< 5 MB`), `video.mp4`, and `poster.jpg` into `web/public/data/<clipHash>/`.
  - Cockpit-free, key-free Next.js 15 frontend with synchronized Reality vs. Twin player, vehicle class filters, signal plan comparison, Calibration & Accuracy report, and smoke-test clip summary.

---

## Pipeline Smoke Test (Not Measured Accuracy)

> **Important:** The bundled `sample-2` clip is a **pipeline smoke test only**, not an accuracy benchmark or an Indian junction evaluation:
> - **Source clip**: Downtown Coldwater, Michigan, USA (CBPU Fiber Webcam, 50.01 s). Confirm republishing permission or replace with your own recorded Indian junction clip before sharing widely.
> - **Left-hand vs. right-hand mismatch**: The SUMO network is built with `--lefthand` for Indian left-hand traffic, whereas Coldwater, Michigan drives on the right. Therefore, the Coldwater delay figures do not represent that Michigan junction.
> - **Why it is only a smoke test**: It contains only **18** stop-line vehicle crossings across 2 active approaches (`east` and `west` had `0` crossings in the unseen second half), uses **assumed** baseline timings (`40s/40s` green, `3s` yellow, `2s` all-red), and has **no hand count** (`data/ground_truth.csv` is absent).

| Clip | Manual count (`data/ground_truth.csv`) | ChaosTwin crossing count | Count error | Unseen-half smoke-test error | Simulated delay (5 unseen SUMO seeds) |
|---|---|---|---|---|---|
| `sample-2` (Coldwater, MI, smoke test) | `not measured` | `18` crossings (`61` tracks) | `not measured` | `0.00%` (18 crossings; 2 approaches had 0 traffic) | `19.16s` assumed baseline -> `9.63s` Webster -> `1.68s` grid search |

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Computer Vision & Tracking** | Python 3.12+, Ultralytics `YOLOv8s-Worldv2`, `ByteTrack`, OpenCV (`cv2.findHomography`) |
| **Traffic Simulation** | Eclipse SUMO 1.26.0 (`netconvert`, `libsumo`, `sumolib`) with 0.4 m sublane model |
| **Data & Validation** | Pydantic v2, NumPy, Pandas, PyArrow, `pytest`, `ruff` |
| **Web Frontend** | Next.js 15 (App Router), React 19, TypeScript (strict), Tailwind CSS, Three.js, Zustand |
| **Tooling & CI** | `pnpm`, `Makefile`, GitHub Actions |

## Project Structure

```text
ChaosTwin/
├── pipeline/      # Ingest, scene geometry, YOLO-World perception, analytics, SUMO twin, planner, bundle
├── sumo/          # Left-hand SUMO junction network & Indian heterogeneous vehicle type definitions
├── web/           # Key-free Next.js 15 web app consuming precomputed results.json bundles
├── docs/          # PRD, TECHNICAL, FRONTEND_DESIGN, PLAN, and ECWoC starter issues
└── .github/       # Issue templates, PR template, and CI workflow
```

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

## Technical Glossary

| Term | Plain-English Meaning |
|---|---|
| **Digital Twin** | A software simulation copy of a real road junction that behaves like the real traffic seen on video. |
| **YOLO-World** | An open-vocabulary object detector that finds custom classes (like `auto rickshaw`) from text prompts without retraining first. |
| **ByteTrack** | A multi-object tracker that links detections across video frames into persistent vehicle IDs. |
| **Homography** | A 3x3 perspective math matrix that converts 2D camera pixel coordinates into flat ground coordinates in meters. |
| **Refractory Window** | A short cooldown (3.0 s) after a vehicle crosses a stop line so bounding-box jitter does not count the same vehicle twice. |
| **Sublane Model** | A SUMO physics setting (`--lateral-resolution 0.4`) that splits lanes into 0.4 m strips so narrow vehicles can filter side by side. |
| **PCU (Passenger Car Unit)** | A standard traffic weight converting mixed vehicles into car equivalents (`motorcycle=0.5`, `auto_rickshaw=0.75`, `car=1.0`, `bus=2.5`, `truck=2.5`). |
| **Webster Formula** | A classic traffic-engineering equation `C = (1.5L + 5) / (1 - Y)` that picks optimal signal cycle length from lost time `L` and flow ratio `Y`. |
| **Holdout / Unseen Half** | Testing a calibrated twin on the second half of the clip that was never used during parameter tuning. |
| **Uninserted-Vehicle Penalty** | Adding remaining simulation time (`duration - depart`) for vehicles stuck outside a gridlocked junction so broken signal plans cannot score well. |
| **Smoke Test** | An end-to-end check proving the code runs without crashing; not a proof of real-world accuracy. |

---

## Contributing & ECWoC

Contributions are welcome! ChaosTwin is open to **Elite Coders Winter of Code (ECWoC)** contributors.

1. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) for setup, branching, and PR guidelines.
2. Follow our [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
3. Pick an open issue (labeled `Level 1`, `Level 2`, or `Level 3` — see [`docs/ECWOC_ISSUES.md`](docs/ECWOC_ISSUES.md) for starter tasks) and comment to get assigned before opening a PR.
4. Security issues should be reported privately per [`SECURITY.md`](SECURITY.md).

---

## Licence

- **ChaosTwin / Ultralytics (`ultralytics`)**: **GNU Affero General Public License v3.0 (AGPL-3.0)** (see [`LICENSE`](LICENSE)).
- **Eclipse SUMO**: **EPL-2.0**.
