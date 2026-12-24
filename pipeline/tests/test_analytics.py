"""Unit tests for Phase 3 analytics and evaluation."""
from __future__ import annotations

from pathlib import Path

from pipeline.analytics.counting import (
    compute_flows_and_turns,
    compute_queues,
    compute_track_speed_mps,
    records_to_tracks,
    segments_intersect,
)
from pipeline.analytics.evaluate import build_quality_report, format_error_table
from pipeline.perception.base import DetectionRecord
from pipeline.schemas.models import Approach, TrackRecord


def test_segments_intersect() -> None:
    assert segments_intersect((0.0, 0.5), (1.0, 0.5), (0.5, 0.0), (0.5, 1.0)) is True
    assert segments_intersect((0.0, 0.0), (0.4, 0.0), (0.5, 0.0), (1.0, 0.0)) is False


def test_refractory_window_prevents_double_counting() -> None:
    approaches = [
        Approach(
            id="north",
            label="North",
            stopLine=[[0.2, 0.5], [0.8, 0.5]],
            entryZone=[[0.2, 0.1], [0.8, 0.1], [0.8, 0.5], [0.2, 0.5]],
            queueZone=[[0.2, 0.1], [0.8, 0.1], [0.8, 0.5], [0.2, 0.5]],
        )
    ]
    # Track oscillates across y=0.5 within 0.5s (5 frames at 10 fps)
    records = [
        DetectionRecord(frame=0, id="trk_1", vehicle_class="car", box=[0.4, 0.40, 0.5, 0.48], confidence=0.9),
        DetectionRecord(frame=1, id="trk_1", vehicle_class="car", box=[0.4, 0.52, 0.5, 0.60], confidence=0.9),
        DetectionRecord(frame=2, id="trk_1", vehicle_class="car", box=[0.4, 0.40, 0.5, 0.48], confidence=0.9),
        DetectionRecord(frame=3, id="trk_1", vehicle_class="car", box=[0.4, 0.52, 0.5, 0.60], confidence=0.9),
    ]
    tracks = records_to_tracks(records)
    flows, _ = compute_flows_and_turns(
        tracks=tracks,
        approaches=approaches,
        classes=["car"],
        fps=10.0,
        duration_sec=20.0,
        width=1000,
        height=1000,
        refractory_sec=3.0,
    )
    total_car = sum(f.count for f in flows if f.approach == "north" and f.vehicle_class == "car")
    assert total_car == 1


def test_speed_none_without_homography_and_computed_with_homography() -> None:
    track = TrackRecord(
        id="trk_1",
        vehicle_class="car",
        frames=[0, 10],
        boxes=[[0.0, 0.0, 0.1, 0.1], [0.1, 0.0, 0.2, 0.1]],
    )
    assert compute_track_speed_mps(track, None, fps=10.0, width=1000, height=1000) is None
    # Identity-like homography: 1 pixel = 0.1 meters -> 100 px in 1 sec = 10.0 m/s
    H = [[0.1, 0.0, 0.0], [0.0, 0.1, 0.0], [0.0, 0.0, 1.0]]
    spd = compute_track_speed_mps(track, H, fps=10.0, width=1000, height=1000)
    assert spd == 10.0


def test_queues_and_evaluation(tmp_path: Path) -> None:
    approaches = [
        Approach(
            id="north",
            label="North",
            stopLine=[[0.2, 0.5], [0.8, 0.5]],
            entryZone=[[0.2, 0.1], [0.8, 0.1], [0.8, 0.5], [0.2, 0.5]],
            queueZone=[[0.2, 0.1], [0.8, 0.1], [0.8, 0.5], [0.2, 0.5]],
        )
    ]
    tracks = [
        TrackRecord(id="t1", vehicle_class="car", frames=[5], boxes=[[0.3, 0.2, 0.4, 0.3]]),
        TrackRecord(id="t2", vehicle_class="motorcycle", frames=[5], boxes=[[0.5, 0.2, 0.6, 0.3]]),
    ]
    queues = compute_queues(tracks, approaches, fps=10.0, duration_sec=10.0)
    assert queues[0].vehicles == 2

    gt_csv = tmp_path / "ground_truth.csv"
    gt_csv.write_text("class,count\ncar,10\nauto rickshaw,5\n")
    flows, _ = compute_flows_and_turns(
        tracks=tracks,
        approaches=approaches,
        classes=["car", "auto_rickshaw"],
        fps=10.0,
        duration_sec=10.0,
        width=1000,
        height=1000,
    )
    report, rows = build_quality_report(flows, tracks, ground_truth_path=gt_csv)
    assert report.saturated_frame_pct == 0.0
    assert len(rows) == 2
    table = format_error_table(rows)
    assert "auto_rickshaw" in table
