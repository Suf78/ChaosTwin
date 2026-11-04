"""Pipeline orchestrator.

Usage:
    python pipeline/run.py --clip <name> [--force]
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from pipeline.config import LOG_LEVEL, PIPELINE_DATA_DIR, PIPELINE_FORCE

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("chaostwin.run")


def main() -> None:
    parser = argparse.ArgumentParser(description="ChaosTwin pipeline")
    parser.add_argument("--clip", required=True, help="Clip name under data/clips/")
    parser.add_argument("--force", action="store_true", help="Rerun all stages")
    args = parser.parse_args()

    if args.force:
        os.environ["PIPELINE_FORCE"] = "true"

    clips_dir = Path("data/clips")
    clip_path: Path | None = None
    for ext in (".mp4", ".mov", ".MP4", ".MOV"):
        candidate = clips_dir / f"{args.clip}{ext}"
        if candidate.exists():
            clip_path = candidate
            break

    if clip_path is None:
        log.error("Clip %r not found in %s. Put the video there and retry.", args.clip, clips_dir)
        sys.exit(1)

    log.info("=== Stage 0: Ingest ===")
    from pipeline.ingest.ingest import ingest
    meta = ingest(clip_path, args.clip)
    clip_hash = meta["clipHash"]
    log.info("Clip hash: %s", clip_hash[:12])

    stages = [
        ("perception.scene_pass", "scene_pass", "scene.json"),
        ("perception.sam_detect", "sam_detect", "observed.json"),
        ("twin.calibrate", "calibrate", "calibration.json"),
        ("planner.plan_generate", "generate_and_score", "plans.json"),
        ("bundle.write_bundle", "write_bundle", "results.json"),
    ]
    for module_name, fn_name, output_file in stages:
        out = PIPELINE_DATA_DIR / clip_hash / output_file
        if out.exists() and not PIPELINE_FORCE:
            log.info("%s already done — skipping.", output_file)
            continue
        try:
            mod = __import__(f"pipeline.{module_name}", fromlist=[fn_name])
            fn = getattr(mod, fn_name)
            fn(meta)
        except (ImportError, AttributeError):
            log.warning("%s not yet implemented — skipping.", module_name)

    log.info("=== Pipeline complete for clip: %s ===", args.clip)


if __name__ == "__main__":
    main()
