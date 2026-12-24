"""Interactive and CLI scene geometry tool (Phase 2).

Lets the user click stop lines, entry zones, queue zones, and 4 ground points
with known real-world distances (in meters) on one video frame to compute
a pixel-to-ground homography and write a validated scene.json + overlay image.

Usage:
    # Interactive OpenCV click session:
    python -m pipeline.scene.click_tool --clip sample-2

    # Non-interactive from a JSON point spec (or render overlay from existing scene.json):
    python -m pipeline.scene.click_tool --clip sample-2 --spec path/to/spec.json
    python -m pipeline.scene.click_tool --clip sample-2 --render-only
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from pipeline.config import PIPELINE_DATA_DIR
from pipeline.schemas.models import Approach, SceneSchema

log = logging.getLogger(__name__)

APPROACH_ORDER = ("north", "south", "east", "west")


def normalize_point(x: float, y: float, width: int, height: int) -> list[float]:
    """Normalize pixel coordinates (x, y) to [0.0, 1.0]."""
    return [
        round(max(0.0, min(1.0, x / float(width))), 4),
        round(max(0.0, min(1.0, y / float(height))), 4),
    ]


def compute_homography(
    image_points_norm: list[list[float]],
    ground_points_m: list[list[float]],
    width: int,
    height: int,
) -> list[list[float]]:
    """Compute a 3x3 homography matrix mapping pixel (x, y) -> ground (X, Y) meters."""
    if len(image_points_norm) != 4 or len(ground_points_m) != 4:
        raise ValueError("Homography requires exactly 4 image points and 4 ground points.")

    src = np.array(
        [[pt[0] * width, pt[1] * height] for pt in image_points_norm],
        dtype=np.float64,
    )
    dst = np.array(ground_points_m, dtype=np.float64)
    matrix, _ = cv2.findHomography(src, dst)
    if matrix is None:
        raise RuntimeError("cv2.findHomography failed to compute a valid matrix.")
    return [[round(float(val), 8) for val in row] for row in matrix.tolist()]


def build_scene(
    meta: dict[str, Any],
    approaches: list[Approach],
    homography: list[list[float]] | None = None,
    notes: list[str] | None = None,
) -> SceneSchema:
    """Assemble and validate a SceneSchema instance."""
    return SceneSchema(
        schemaVersion=1,
        clipHash=meta["clipHash"],
        fps=float(meta.get("fps", 10.0)),
        width=int(meta["width"]),
        height=int(meta["height"]),
        durationSec=float(meta["durationSec"]),
        approaches=approaches,
        homography=homography,
        notes=notes or [],
    )


def render_overlay(
    frame_path: Path,
    scene: SceneSchema,
    out_path: Path,
    ground_image_points: list[list[float]] | None = None,
) -> Path:
    """Draw stop lines, entry zones, queue zones, and ground points onto the frame."""
    img = cv2.imread(str(frame_path))
    if img is None:
        raise FileNotFoundError(f"Could not read frame image: {frame_path}")

    h, w = img.shape[:2]
    overlay = img.copy()

    colors = {
        "north": (230, 214, 53),   # cyan-ish BGR
        "south": (59, 167, 255),   # amber BGR
        "east": (128, 222, 74),    # green BGR
        "west": (219, 138, 167),   # purple BGR
    }

    for app in scene.approaches:
        color = colors.get(app.id, (255, 255, 255))

        # Entry zone polygon (translucent fill)
        if len(app.entry_zone) >= 3:
            pts = np.array(
                [[int(p[0] * w), int(p[1] * h)] for p in app.entry_zone],
                dtype=np.int32,
            )
            cv2.fillPoly(overlay, [pts], color)
            cv2.polylines(img, [pts], isClosed=True, color=color, thickness=2)

        # Queue zone polygon (dashed/thin outline)
        if len(app.queue_zone) >= 3:
            qpts = np.array(
                [[int(p[0] * w), int(p[1] * h)] for p in app.queue_zone],
                dtype=np.int32,
            )
            cv2.polylines(img, [qpts], isClosed=True, color=(255, 255, 255), thickness=1)

        # Stop line (thick solid line)
        if len(app.stop_line) >= 2:
            p1 = (int(app.stop_line[0][0] * w), int(app.stop_line[0][1] * h))
            p2 = (int(app.stop_line[1][0] * w), int(app.stop_line[1][1] * h))
            cv2.line(img, p1, p2, (0, 60, 255), thickness=4)
            mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            cv2.putText(
                img,
                f"{app.id.upper()} STOP",
                (mid[0] - 40, max(20, mid[1] - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

    # Blend translucent entry polygons
    cv2.addWeighted(overlay, 0.22, img, 0.78, 0, img)

    # Ground homography points
    if ground_image_points:
        for idx, pt in enumerate(ground_image_points):
            cx, cy = int(pt[0] * w), int(pt[1] * h)
            cv2.circle(img, (cx, cy), 8, (0, 255, 255), -1)
            cv2.putText(
                img,
                f"G{idx + 1}",
                (cx + 10, cy - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2,
                cv2.LINE_AA,
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img)
    return out_path


def _collect_points_interactive(
    frame_path: Path, prompt: str, num_points: int
) -> list[list[float]]:
    """Open an OpenCV window and collect `num_points` normalized clicks."""
    img = cv2.imread(str(frame_path))
    if img is None:
        raise FileNotFoundError(f"Could not read frame image: {frame_path}")

    h, w = img.shape[:2]
    clicks: list[tuple[int, int]] = []
    display = img.copy()
    cv2.putText(
        display,
        prompt,
        (20, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2,
        cv2.LINE_AA,
    )

    win = "ChaosTwin Scene Click Tool (ESC to cancel)"

    def on_mouse(event: int, x: int, y: int, _flags: int, _param: Any) -> None:
        if event == cv2.EVENT_LBUTTONDOWN and len(clicks) < num_points:
            clicks.append((x, y))
            cv2.circle(display, (x, y), 6, (0, 255, 0), -1)
            if len(clicks) > 1:
                cv2.line(display, clicks[-2], clicks[-1], (0, 255, 0), 2)
            cv2.imshow(win, display)

    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(win, on_mouse)
    cv2.imshow(win, display)

    while len(clicks) < num_points:
        key = cv2.waitKey(30) & 0xFF
        if key == 27:
            cv2.destroyAllWindows()
            raise KeyboardInterrupt("Cancelled by user.")

    cv2.destroyAllWindows()
    return [normalize_point(x, y, w, h) for x, y in clicks]


def run_interactive(meta: dict[str, Any], frame_path: Path) -> tuple[SceneSchema, list[list[float]]]:
    """Guide the user through clicking approaches and 4 ground points."""
    approaches: list[Approach] = []
    for app_id in APPROACH_ORDER:
        label = input(f"Label for {app_id} approach [{app_id.title()} Approach]: ").strip()
        if not label:
            label = f"{app_id.title()} Approach"
        stop_line = _collect_points_interactive(
            frame_path, f"Click 2 points for {app_id.upper()} stop line", 2
        )
        entry_zone = _collect_points_interactive(
            frame_path, f"Click 4 points for {app_id.upper()} entry zone", 4
        )
        queue_zone = _collect_points_interactive(
            frame_path, f"Click 4 points for {app_id.upper()} queue zone", 4
        )
        approaches.append(
            Approach(
                id=app_id,
                label=label,
                stopLine=stop_line,
                entryZone=entry_zone,
                queueZone=queue_zone,
            )
        )

    img_pts = _collect_points_interactive(
        frame_path, "Click 4 ground points for homography (clockwise)", 4
    )
    ground_pts: list[list[float]] = []
    for i in range(4):
        raw = input(f"Real-world coordinates in meters for G{i + 1} as 'X,Y': ").strip()
        gx, gy = (float(v.strip()) for v in raw.split(","))
        ground_pts.append([gx, gy])

    homography = compute_homography(
        img_pts, ground_pts, int(meta["width"]), int(meta["height"])
    )
    scene = build_scene(
        meta,
        approaches,
        homography=homography,
        notes=["Clicked interactively with pipeline.scene.click_tool"],
    )
    return scene, img_pts


def _find_clip_dir(clip_name: str) -> Path:
    """Locate data/<hash>/ directory for a given clip name."""
    for meta_path in sorted(PIPELINE_DATA_DIR.glob("*/meta.json")):
        meta = json.loads(meta_path.read_text())
        if meta.get("clipName") == clip_name:
            return meta_path.parent
    raise FileNotFoundError(
        f"No ingested clip named {clip_name!r} under {PIPELINE_DATA_DIR}. Run ingest first."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="ChaosTwin scene geometry click tool")
    parser.add_argument("--clip", required=True, help="Clip name under data/clips/")
    parser.add_argument("--spec", default=None, help="Optional JSON spec with clicked points")
    parser.add_argument(
        "--render-only",
        action="store_true",
        help="Render overlay from existing scene.json without clicking",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    clip_dir = _find_clip_dir(args.clip)
    meta = json.loads((clip_dir / "meta.json").read_text())
    frame_path = clip_dir / "poster.jpg"
    scene_path = clip_dir / "scene.json"
    overlay_path = clip_dir / "scene_overlay.jpg"

    ground_img_pts: list[list[float]] | None = None

    if args.render_only:
        scene = SceneSchema.model_validate(
            json.loads(scene_path.read_text()), by_alias=True
        )
    elif args.spec:
        spec = json.loads(Path(args.spec).read_text())
        approaches = [Approach.model_validate(a, by_alias=True) for a in spec["approaches"]]
        ground_img_pts = spec.get("groundImagePoints")
        ground_world_pts = spec.get("groundWorldMeters")
        homography = None
        if ground_img_pts and ground_world_pts:
            homography = compute_homography(
                ground_img_pts,
                ground_world_pts,
                int(meta["width"]),
                int(meta["height"]),
            )
        scene = build_scene(
            meta,
            approaches,
            homography=homography,
            notes=spec.get("notes", []),
        )
        scene_path.write_text(json.dumps(scene.model_dump(by_alias=True), indent=2))
        log.info("Wrote validated %s", scene_path)
    else:
        scene, ground_img_pts = run_interactive(meta, frame_path)
        scene_path.write_text(json.dumps(scene.model_dump(by_alias=True), indent=2))
        log.info("Wrote validated %s", scene_path)

    render_overlay(frame_path, scene, overlay_path, ground_image_points=ground_img_pts)
    log.info("Wrote overlay image %s", overlay_path)


if __name__ == "__main__":
    sys.exit(main())
