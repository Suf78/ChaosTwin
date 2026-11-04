---
name: sam-video-detection
description: Use when calling SAM 3.1 to detect and track vehicles in a video clip, parsing SSE output, handling the 16-object per frame cap with tiling, and caching raw responses.
---

# SAM Video Detection

## Goal
Run Meta SAM 3.1 on a transcoded clip for each vehicle class and produce validated track records.

## Inputs
- `meta` dict from ingest (contains `clipHash`, `transcodedPath`, `fps`).
- `config.VEHICLE_CLASSES` list.

## Steps
1. For each class in `VEHICLE_CLASSES`, build a prompt: one noun phrase (no commas, no "and").
2. Upload the transcoded MP4 via `POST /v1/files` (purpose `user_data`).
3. Call `POST /v1/responses` with `stream: true`, `model: SAM_MODEL`, `include_confidence: "true"`.
4. Stream SSE; write raw text to `data/<hash>/raw/sam_<class>.sse`.
5. Parse with `meta-sam-parser >= 0.0.6`. Key records by `(class, frame_marker, object_id)`.
6. If any frame returns exactly 16 objects, mark `saturated=true`. Rerun that class on tile crops.
7. Merge tile outputs with non-max suppression on normalised boxes.
8. Accumulate `usage.video_frames_processed` to `cost.json`.

## Pitfalls
- Never pass a list of classes in one prompt.
- Object IDs are not dense; frame markers can skip and need not ascend.
- Empty SSE stream = zero matches, not an error.
- Upgrade `meta-sam-parser` to >= 0.0.6 or confidence records are silently dropped.
- Video must be H.264 MP4 with faststart (ingest handles this).
