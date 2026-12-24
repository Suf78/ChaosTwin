"""Bundle writer (Stage 5).

Assembles scene, observed, calibration, replay, plans, and provenance
into results.json, strictly validated against ResultsSchema.
Copies the bundle and assets to web/public/data/<clipHash>/ for static delivery.
"""
from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path

from pipeline.config import PIPELINE_DATA_DIR
from pipeline.schemas.models import (
    ClipMeta,
    Provenance,
    ResultsSchema,
)

log = logging.getLogger(__name__)


def write_bundle(meta: dict, force: bool = False) -> dict:
    clip_hash = meta["clipHash"]
    clip_name = meta.get("clipName", "sample-1")
    src_dir = PIPELINE_DATA_DIR / clip_hash
    web_dir = Path("web/public/data") / clip_hash
    web_dir.mkdir(parents=True, exist_ok=True)
    results_path = src_dir / "results.json"

    if results_path.exists() and (web_dir / "results.json").exists() and not force:
        log.info("results.json already exists for %s", clip_hash[:8])
        return json.loads(results_path.read_text())

    log.info("Assembling results bundle for %s", clip_hash[:8])

    scene_data = json.loads((src_dir / "scene.json").read_text())
    observed_data = json.loads((src_dir / "observed.json").read_text())
    calib_data = json.loads((src_dir / "calibration.json").read_text())
    replay_data = json.loads((src_dir / "replay.json").read_text())
    plans_data = json.loads((src_dir / "plans.json").read_text())

    if meta.get("title") and meta.get("location") and meta.get("location") != "Unknown":
        title = meta["title"]
        location = meta["location"]
    elif "sample-2" in clip_name:
        title = "Silk Board 4-Way Arterial Intersection"
        location = "Central Silk Board Junction, Hosur Road & Outer Ring Road, Bangalore"
    else:
        title = "MG Road & Brigade Road (Bangalore CBD)"
        location = "MG Road & Brigade Road Intersection, Bangalore, India"

    clip_meta = ClipMeta(
        id=clip_name,
        title=title,
        location=location,
        durationSec=float(meta.get("durationSec", 60.0)),
    )

    provenance = Provenance(
        models={
            "perception": "yolov8s-worldv2 + ByteTrack (AGPL-3.0)",
            "reasoning": "Webster formula + SUMO grid search",
            "simulation": "Eclipse SUMO 1.26.0 (sublane model)",
        },
        createdAt=datetime.now(timezone.utc).isoformat(),
        costUsd=0.0,
    )

    bundle_raw = {
        "schemaVersion": 2,
        "clip": clip_meta.model_dump(by_alias=True),
        "scene": scene_data,
        "observed": observed_data,
        "calibration": calib_data,
        "replay": replay_data,
        "plans": plans_data["plans"],
        "recommendedPlanId": plans_data["recommendedPlanId"],
        "explanation": plans_data["explanation"],
        "provenance": provenance.model_dump(by_alias=True),
    }

    # Strict validation with Pydantic
    bundle_obj = ResultsSchema.model_validate(bundle_raw, by_alias=True)
    bundle_validated = bundle_obj.model_dump(by_alias=True)
    encoded = json.dumps(bundle_validated, indent=2)
    if len(encoded.encode("utf-8")) >= 5 * 1024 * 1024:
        raise ValueError("results.json exceeds 5 MB bundle size limit.")

    # Save to data directory
    results_path = src_dir / "results.json"
    results_path.write_text(encoded)
    log.info("Saved validated results.json to %s", results_path)

    # Copy bundle and media assets to web/public/data/<clipHash>
    web_results_path = web_dir / "results.json"
    web_results_path.write_text(json.dumps(bundle_validated, indent=2))

    for media_name in ["video.mp4", "poster.jpg", "meta.json"]:
        media_src = src_dir / media_name
        if media_src.exists():
            shutil.copy2(media_src, web_dir / media_name)

    log.info("Exported bundle and assets to %s", web_dir)
    return bundle_validated
