"""Default fallback scene geometry pass (Stage 1a).

Prefer `python -m pipeline.scene.click_tool --clip <name>` for real clicked
stop lines, entry/queue zones, and 4-point homography.
"""
from __future__ import annotations

import json
import logging

from pipeline.config import PIPELINE_DATA_DIR
from pipeline.schemas.models import Approach, SceneSchema

log = logging.getLogger(__name__)


def scene_pass(meta: dict, force: bool = False) -> dict:
    clip_hash = meta["clipHash"]
    out_dir = PIPELINE_DATA_DIR / clip_hash
    out_path = out_dir / "scene.json"

    if out_path.exists() and not force:
        log.info("scene.json already exists for %s", clip_hash[:8])
        return json.loads(out_path.read_text())

    log.info("Generating generic 4-way fallback scene.json for %s", clip_hash[:8])

    approaches = [
        Approach(
            id="north",
            label="North Approach",
            stopLine=[[0.35, 0.38], [0.65, 0.38]],
            entryZone=[[0.35, 0.05], [0.65, 0.05], [0.65, 0.30], [0.35, 0.30]],
            queueZone=[[0.35, 0.25], [0.65, 0.25], [0.65, 0.38], [0.35, 0.38]],
        ),
        Approach(
            id="south",
            label="South Approach",
            stopLine=[[0.35, 0.62], [0.65, 0.62]],
            entryZone=[[0.35, 0.70], [0.65, 0.70], [0.65, 0.95], [0.35, 0.95]],
            queueZone=[[0.35, 0.62], [0.65, 0.62], [0.65, 0.75], [0.35, 0.75]],
        ),
        Approach(
            id="east",
            label="East Approach",
            stopLine=[[0.62, 0.35], [0.62, 0.65]],
            entryZone=[[0.70, 0.35], [0.95, 0.35], [0.95, 0.65], [0.70, 0.65]],
            queueZone=[[0.62, 0.35], [0.75, 0.35], [0.75, 0.65], [0.62, 0.65]],
        ),
        Approach(
            id="west",
            label="West Approach",
            stopLine=[[0.38, 0.35], [0.38, 0.65]],
            entryZone=[[0.05, 0.35], [0.30, 0.35], [0.30, 0.65], [0.05, 0.65]],
            queueZone=[[0.25, 0.35], [0.38, 0.35], [0.38, 0.65], [0.25, 0.65]],
        ),
    ]

    scene = SceneSchema(
        schemaVersion=1,
        clipHash=clip_hash,
        fps=float(meta.get("fps", 10.0)),
        width=int(meta.get("width", 1280)),
        height=int(meta.get("height", 720)),
        durationSec=float(meta.get("durationSec", 60.0)),
        approaches=approaches,
        homography=None,
        notes=["Generic 4-way fallback geometry; run pipeline.scene.click_tool to calibrate."],
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    payload = scene.model_dump(by_alias=True)
    out_path.write_text(json.dumps(payload, indent=2))
    log.info("Saved scene.json to %s", out_path)
    return payload
