"""Vehicle detection, tracking, and analytics stage (Phase 3).

Uses YoloWorldDetector (Ultralytics YOLO-World + ByteTrack, AGPL-3.0) by default,
computes stop-line crossing flows, 10s bin queues, turn ratios, and homography speeds,
and evaluates against data/ground_truth.csv when present.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

from pipeline.analytics.counting import summarize_analytics
from pipeline.analytics.evaluate import build_quality_report, format_error_table
from pipeline.classes import CANONICAL_CLASS_IDS, to_prompt
from pipeline.config import PIPELINE_DATA_DIR, SAMPLE_FPS
from pipeline.perception.yolo_world import YoloWorldDetector
from pipeline.schemas.models import ObservedSchema, SceneSchema

log = logging.getLogger(__name__)


def sam_detect(meta: dict, force: bool = False) -> dict:
    """Run YOLO-World + ByteTrack detection and analytics, writing observed.json."""
    clip_hash = meta["clipHash"]
    out_dir = PIPELINE_DATA_DIR / clip_hash
    out_path = out_dir / "observed.json"

    if out_path.exists() and not force:
        log.info("observed.json already exists for %s", clip_hash[:8])
        return json.loads(out_path.read_text())

    scene_path = out_dir / "scene.json"
    if not scene_path.exists():
        raise FileNotFoundError(
            f"scene.json missing at {scene_path}. Run scene_pass or click_tool first."
        )
    scene = SceneSchema.model_validate(json.loads(scene_path.read_text()), by_alias=True)

    video_path = Path(meta.get("transcodedPath") or (out_dir / "video.mp4"))
    prompts = [to_prompt(c) for c in CANONICAL_CLASS_IDS]

    detector = YoloWorldDetector()
    records = detector.detect(
        video=video_path,
        prompts=prompts,
        clip_hash=clip_hash,
        force=force,
    )

    analytics = summarize_analytics(
        records=records,
        approaches=scene.approaches,
        classes=list(CANONICAL_CLASS_IDS),
        fps=float(scene.fps or SAMPLE_FPS),
        duration_sec=float(scene.duration_sec),
        width=int(scene.width),
        height=int(scene.height),
        homography=scene.homography,
    )

    gt_path = Path("data/ground_truth.csv")
    quality, error_rows = build_quality_report(
        flows=analytics["flows"],
        tracks=analytics["tracks"],
        ground_truth_path=gt_path if gt_path.exists() else None,
        has_object_cap=False,
    )
    if error_rows:
        log.info("Per-class count error vs %s:\n%s", gt_path, format_error_table(error_rows))
    else:
        log.info("No data/ground_truth.csv found — countConfidence=0.0 (not measured).")

    observed = ObservedSchema(
        schemaVersion=1,
        binSec=10,
        classes=list(CANONICAL_CLASS_IDS),
        flows=analytics["flows"],
        queues=analytics["queues"],
        tracks=analytics["tracks"],
        quality=quality,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    payload = observed.model_dump(by_alias=True)
    out_path.write_text(json.dumps(payload, indent=2))
    (out_dir / "turn_ratios.json").write_text(
        json.dumps(analytics["turnRatios"], indent=2)
    )
    log.info(
        "Saved observed.json (%d tracks, %d flows) to %s",
        len(analytics["tracks"]),
        len(analytics["flows"]),
        out_path,
    )
    return payload
