"""Pipeline orchestrator.

Usage:
    python -m pipeline.run --clip <name> [--force]
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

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
    parser.add_argument("--title", default=None, help="Human-readable clip title")
    parser.add_argument("--location", default=None, help="Junction location description")
    parser.add_argument("--force", action="store_true", help="Rerun all stages")
    parser.add_argument(
        "--sat-flow",
        type=float,
        default=None,
        help="Webster saturation flow per junction in PCU/hr (overrides WEBSTER_SAT_FLOW_PCU_PER_HR)",
    )
    parser.add_argument(
        "--startup-lost-time",
        type=float,
        default=None,
        help="Webster startup lost time per phase in seconds (overrides WEBSTER_STARTUP_LOST_TIME_SEC)",
    )
    parser.add_argument(
        "--lost-time",
        type=float,
        default=None,
        help="Override total Webster lost time per cycle in seconds",
    )
    args = parser.parse_args()

    force = args.force or PIPELINE_FORCE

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

    meta = ingest(
        clip_path,
        args.clip,
        force=force,
        title=args.title,
        location=args.location,
    )
    clip_hash = meta["clipHash"]
    if args.sat_flow is not None:
        meta["websterSatFlowPcuPerHr"] = args.sat_flow
    if args.startup_lost_time is not None:
        meta["websterStartupLostTimeSec"] = args.startup_lost_time
    if args.lost_time is not None:
        meta["websterLostTimeSec"] = args.lost_time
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
        if out.exists() and not force:
            log.info("%s already done - skipping.", output_file)
            continue
        mod = __import__(f"pipeline.{module_name}", fromlist=[fn_name])
        fn = getattr(mod, fn_name)
        fn(meta, force=force)

    log.info("=== Pipeline complete for clip: %s ===", args.clip)


if __name__ == "__main__":
    main()
