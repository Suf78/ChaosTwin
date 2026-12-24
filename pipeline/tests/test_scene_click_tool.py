"""Unit tests for pipeline.scene.click_tool."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from pipeline.scene.click_tool import (
    build_scene,
    compute_homography,
    normalize_point,
    render_overlay,
)
from pipeline.schemas.models import Approach, SceneSchema


def test_normalize_point_clamps_and_scales() -> None:
    assert normalize_point(960, 540, 1920, 1080) == [0.5, 0.5]
    assert normalize_point(-10, 2000, 1920, 1080) == [0.0, 1.0]


def test_compute_homography_maps_rectangle_to_meters() -> None:
    img_pts = [[0.2, 0.2], [0.8, 0.2], [0.8, 0.8], [0.2, 0.8]]
    world_pts = [[0.0, 0.0], [20.0, 0.0], [20.0, 15.0], [0.0, 15.0]]
    H = compute_homography(img_pts, world_pts, width=1000, height=1000)
    assert len(H) == 3 and len(H[0]) == 3

    # Verify center pixel (500, 500) maps to (10.0, 7.5) meters
    H_np = np.array(H, dtype=np.float64)
    pt = np.array([[[500.0, 500.0]]], dtype=np.float64)
    mapped = cv2.perspectiveTransform(pt, H_np)[0][0]
    assert abs(mapped[0] - 10.0) < 1e-4
    assert abs(mapped[1] - 7.5) < 1e-4


def test_build_scene_and_render_overlay(tmp_path: Path) -> None:
    frame = tmp_path / "frame.jpg"
    blank = np.zeros((360, 640, 3), dtype=np.uint8)
    cv2.imwrite(str(frame), blank)

    meta = {
        "clipHash": "deadbeef" * 8,
        "fps": 10.0,
        "width": 640,
        "height": 360,
        "durationSec": 50.0,
    }
    approaches = [
        Approach(
            id="north",
            label="North Approach",
            stopLine=[[0.3, 0.3], [0.7, 0.3]],
            entryZone=[[0.3, 0.1], [0.7, 0.1], [0.7, 0.3], [0.3, 0.3]],
            queueZone=[[0.3, 0.05], [0.7, 0.05], [0.7, 0.3], [0.3, 0.3]],
        )
    ]
    scene = build_scene(meta, approaches, notes=["test"])
    validated = SceneSchema.model_validate(scene.model_dump(by_alias=True), by_alias=True)
    assert validated.clip_hash == meta["clipHash"]

    out_overlay = tmp_path / "overlay.jpg"
    render_overlay(frame, validated, out_overlay, ground_image_points=[[0.2, 0.2]])
    assert out_overlay.exists()
    assert out_overlay.stat().st_size > 0
