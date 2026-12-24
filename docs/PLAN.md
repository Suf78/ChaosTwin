# ChaosTwin Implementation Plan

Portfolio project: turn traffic intersection video into a calibrated Eclipse SUMO sublane digital twin and an optimized signal plan.

## Phase 1: Fix the foundation (DONE)
- [x] `pipeline/run.py`: pass `force` explicitly to each stage; remove `ImportError`/`AttributeError` swallow.
- [x] `.gitignore`: ignore `data/*/` (except `data/clips/`) and `data/clips/*` (except `data/clips/README.md`); remove `*.md` ignore rule.
- [x] `pipeline/classes.py`: single canonical mapping between prompt text (`auto rickshaw`) and class id (`auto_rickshaw`).
- [x] `pipeline/requirements.txt`: require `pydantic>=2.11` and remove unused `ffmpeg-python`.
- [x] `pipeline/ingest/ingest.py`: accept `force`, `title`, `location`; probe the transcoded file and store its width, height, duration, codec.
- [x] `Makefile`: `setup`, `check`, `pipeline` (`python -m pipeline.run`), `web`, `bundle-validate`.
- [x] Tests: prove `--force` reruns ingest; `ruff`, `pytest`, and `bundle-validate` pass.

## Phase 2: Get one clip & scene geometry (DONE)
- [x] Selected fixed-camera 4-way intersection clip (`sample-2`, 50.01s, 1920x1080) and marked baseline timings as `assumed`.
- [x] Built `pipeline/scene/click_tool.py` for stop lines, entry zones, queue zones, and 4-point homography (`cv2.findHomography`).
- [x] Validated `scene.json` against `SceneSchema` and rendered `scene_overlay.jpg` showing all 4 approaches and ground points.

## Phase 3: Detection and counting (DONE - awaiting ground_truth.csv)
- [x] `pipeline/perception/base.py`: `Detector` interface (`detect(video) -> DetectionRecord`).
- [x] `pipeline/perception/yolo_world.py`: Ultralytics YOLO-World + ByteTrack with disk cache by video hash, model, and prompts.
- [x] `pipeline/analytics/counting.py`: stop-line crossing counts with refractory window, 10 s bin flows, queues, turn ratios, homography speeds.
- [x] `pipeline/analytics/evaluate.py`: per-class error against `data/ground_truth.csv`; measured `countConfidence` (`0.0` when unmeasured) and `saturatedFramePct = 0.0`.
- [ ] Human hand-count: save `data/ground_truth.csv` (`class,count`) to print the measured error table.

## Phase 4: Digital twin (DONE)
- [x] Installed `eclipse-sumo==1.26.0`, `libsumo==1.26.0`, `sumolib==1.26.0`.
- [x] Built left-hand drive network `sumo/network/junction.net.xml` (`netconvert --lefthand`) and fixed `latAlignment="left"` for `bus` and `truck` in `sumo/vtypes/indian_traffic.xml`.
- [x] Implemented `pipeline/twin/demand_gen.py`, `replay_export.py` (with `--lateral-resolution 0.4`), and `calibrate.py` (`<= 30` runs on first half, evaluated on unseen second half across 3 seeds).
- [x] Generated and validated `calibration.json` and `replay.json` for `sample-2`.

## Phase 5: Signal plans (DONE)
- [x] Added `"search"` to `Plan.source`, bumped `ResultsSchema.schemaVersion` to `2`, and updated `TECHNICAL.md`.
- [x] Implemented `pipeline/planner/webster.py` (`C = (1.5L + 5)/(1 - Y)`, saturation flow `1800 PCU/hr`, oversaturation flag when `Y >= 1.0`).
- [x] Implemented `pipeline/planner/search.py` and `plan_generate.py`: cycle `40–120s`, min green `7s`, yellow `3s`, all-red `2s`; selects on 3 seeds and reports on 5 unseen seeds including uninserted-vehicle horizon penalties; template explanation from SUMO numbers only.
- [x] Validated `plans.json` and `results.json` (`schemaVersion: 2`) on `sample-2`.

## Phase 6: Bundle and web (DONE)
- [x] `pipeline/bundle/write_bundle.py`: outputs `results.json` (< 5 MB enforced), `video.mp4`, `poster.jpg` with accurate provenance (`yolov8s-worldv2 + ByteTrack`, `Webster + SUMO grid search`, `Eclipse SUMO 1.26.0`, `costUsd: 0.0`).
- [x] Web UI: normalized `auto_rickshaw` class toggles in `PlayerView.tsx`, added `CalibrationAccuracy.tsx` (unseen-half error table, `"not measured"` when unmeasured), wired `CatchyHero` and `PlanComparison` to `results.json` metrics only.
- [x] `bundle-validate` and Next.js production build (`pnpm build`) pass with no API key.

## Phase 7: Finish (DONE)
- [x] Rewrote `README.md` to describe only what works, with measured values (`not measured` where unmeasured), actual stack (`YOLOv8s-Worldv2 + ByteTrack`, `Eclipse SUMO 1.26.0`, `Webster + Grid Search`), and `AGPL-3.0` licence note.
- [x] Deployed `web/` to Vercel (`https://web-ten-gamma-3alymfjm5v.vercel.app`).
