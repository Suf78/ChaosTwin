"""Pure analytics functions: stop-line crossings, 10s flows, queues, turn ratios, speeds."""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

import numpy as np

from pipeline.perception.base import DetectionRecord
from pipeline.schemas.models import (
    Approach,
    FlowRecord,
    QueueRecord,
    TrackRecord,
)


def box_center(box: list[float]) -> tuple[float, float]:
    """Return normalized (cx, cy) of [x1, y1, x2, y2]."""
    return ((box[0] + box[2]) * 0.5, (box[1] + box[3]) * 0.5)


def _ccw(ax: float, ay: float, bx: float, by: float, cx: float, cy: float) -> float:
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def segments_intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    q1: tuple[float, float],
    q2: tuple[float, float],
) -> bool:
    """Return True if closed line segments p1-p2 and q1-q2 intersect."""
    d1 = _ccw(q1[0], q1[1], q2[0], q2[1], p1[0], p1[1])
    d2 = _ccw(q1[0], q1[1], q2[0], q2[1], p2[0], p2[1])
    d3 = _ccw(p1[0], p1[1], p2[0], p2[1], q1[0], q1[1])
    d4 = _ccw(p1[0], p1[1], p2[0], p2[1], q2[0], q2[1])

    return ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and (
        (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    )


def point_in_polygon(pt: tuple[float, float], polygon: list[list[float]]) -> bool:
    """Ray-casting point-in-polygon check for normalized coordinates."""
    if len(polygon) < 3:
        return False
    x, y = pt
    inside = False
    n = len(polygon)
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i][0], polygon[i][1]
        xj, yj = polygon[j][0], polygon[j][1]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) if (yj - yi) != 0 else 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def records_to_tracks(records: list[DetectionRecord]) -> list[TrackRecord]:
    """Group frame-level DetectionRecords into TrackRecords sorted by frame."""
    grouped: dict[str, list[DetectionRecord]] = defaultdict(list)
    for rec in records:
        grouped[rec.id].append(rec)

    tracks: list[TrackRecord] = []
    for tid, items in sorted(grouped.items()):
        items.sort(key=lambda r: r.frame)
        # Majority vote class across track frames
        cls_counts: dict[str, int] = defaultdict(int)
        for item in items:
            cls_counts[item.vehicle_class] += 1
        dominant_cls = max(cls_counts.items(), key=lambda kv: kv[1])[0]
        tracks.append(
            TrackRecord(
                id=tid,
                vehicle_class=dominant_cls,
                frames=[item.frame for item in items],
                boxes=[item.box for item in items],
            )
        )
    return tracks


def compute_track_speed_mps(
    track: TrackRecord,
    homography: list[list[float]] | None,
    fps: float,
    width: int,
    height: int,
) -> float | None:
    """Compute mean ground speed (m/s) using homography; None if homography is absent."""
    if homography is None or len(track.frames) < 2 or fps <= 0:
        return None

    H = np.array(homography, dtype=np.float64)
    total_dist_m = 0.0
    total_dt = 0.0

    for idx in range(1, len(track.frames)):
        df = track.frames[idx] - track.frames[idx - 1]
        if df <= 0:
            continue
        c1 = box_center(track.boxes[idx - 1])
        c2 = box_center(track.boxes[idx])
        pts = np.array(
            [[c1[0] * width, c1[1] * height, 1.0], [c2[0] * width, c2[1] * height, 1.0]],
            dtype=np.float64,
        )
        proj = (H @ pts.T).T
        if abs(proj[0, 2]) < 1e-8 or abs(proj[1, 2]) < 1e-8:
            continue
        p1 = proj[0, :2] / proj[0, 2]
        p2 = proj[1, :2] / proj[1, 2]
        step_dist = float(math.hypot(p2[0] - p1[0], p2[1] - p1[1]))
        # Ignore implausible single-step jumps (> 40 m/s)
        dt = df / fps
        if step_dist / dt <= 40.0:
            total_dist_m += step_dist
            total_dt += dt

    if total_dt <= 0:
        return None
    return round(total_dist_m / total_dt, 2)


def compute_flows_and_turns(
    tracks: list[TrackRecord],
    approaches: list[Approach],
    classes: list[str],
    fps: float,
    duration_sec: float,
    width: int,
    height: int,
    bin_sec: int = 10,
    refractory_sec: float = 3.0,
    homography: list[list[float]] | None = None,
) -> tuple[list[FlowRecord], dict[str, dict[str, float]]]:
    """Count stop-line crossings with a refractory window and compute turn ratios."""
    total_bins = max(1, math.ceil(duration_sec / bin_sec))
    refractory_frames = max(1, round(refractory_sec * fps))

    counts: dict[tuple[str, str, int], int] = defaultdict(int)
    speeds: dict[tuple[str, str, int], list[float]] = defaultdict(list)
    turn_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for track in tracks:
        if len(track.frames) < 2:
            continue
        last_cross_frame: dict[str, int] = {}
        crossed_sequence: list[str] = []
        track_speed = compute_track_speed_mps(track, homography, fps, width, height)

        for idx in range(1, len(track.frames)):
            p1 = box_center(track.boxes[idx - 1])
            p2 = box_center(track.boxes[idx])
            f_now = track.frames[idx]

            for app in approaches:
                if len(app.stop_line) < 2:
                    continue
                q1 = (app.stop_line[0][0], app.stop_line[0][1])
                q2 = (app.stop_line[1][0], app.stop_line[1][1])
                if segments_intersect(p1, p2, q1, q2):
                    prev_f = last_cross_frame.get(app.id)
                    if prev_f is not None and (f_now - prev_f) < refractory_frames:
                        continue
                    last_cross_frame[app.id] = f_now
                    crossed_sequence.append(app.id)
                    b = min(total_bins - 1, int((f_now / fps) // bin_sec))
                    counts[(app.id, track.vehicle_class, b)] += 1
                    if track_speed is not None:
                        speeds[(app.id, track.vehicle_class, b)].append(track_speed)

        if len(crossed_sequence) >= 2:
            turn_counts[crossed_sequence[0]][crossed_sequence[-1]] += 1
        elif len(crossed_sequence) == 1:
            # Determine exit zone if track ends inside another approach's entry/queue zone
            end_pt = box_center(track.boxes[-1])
            for app in approaches:
                if app.id != crossed_sequence[0] and (
                    point_in_polygon(end_pt, app.entry_zone)
                    or point_in_polygon(end_pt, app.queue_zone)
                ):
                    turn_counts[crossed_sequence[0]][app.id] += 1
                    break

    flows: list[FlowRecord] = []
    for b in range(total_bins):
        for app in approaches:
            for cls in classes:
                c = counts.get((app.id, cls, b), 0)
                spd_list = speeds.get((app.id, cls, b), [])
                mean_spd = round(sum(spd_list) / len(spd_list), 2) if spd_list else None
                flows.append(
                    FlowRecord(
                        approach=app.id,
                        vehicle_class=cls,
                        bin=b,
                        count=c,
                        meanSpeedMps=mean_spd,
                    )
                )

    turn_ratios: dict[str, dict[str, float]] = {}
    for src_app, dests in turn_counts.items():
        total = sum(dests.values())
        if total > 0:
            turn_ratios[src_app] = {
                dst: round(cnt / total, 4) for dst, cnt in sorted(dests.items())
            }

    return flows, turn_ratios


def compute_queues(
    tracks: list[TrackRecord],
    approaches: list[Approach],
    fps: float,
    duration_sec: float,
    bin_sec: int = 10,
) -> list[QueueRecord]:
    """Compute max simultaneous vehicles inside each approach's queueZone per 10s bin."""
    total_bins = max(1, math.ceil(duration_sec / bin_sec))
    bin_frame_counts: dict[tuple[str, int, int], int] = defaultdict(int)

    for track in tracks:
        for f, box in zip(track.frames, track.boxes):
            pt = box_center(box)
            b = min(total_bins - 1, int((f / fps) // bin_sec))
            for app in approaches:
                if point_in_polygon(pt, app.queue_zone):
                    bin_frame_counts[(app.id, b, f)] += 1

    queues: list[QueueRecord] = []
    for b in range(total_bins):
        for app in approaches:
            frame_vals = [
                cnt
                for (a_id, b_idx, _f), cnt in bin_frame_counts.items()
                if a_id == app.id and b_idx == b
            ]
            max_q = max(frame_vals) if frame_vals else 0
            queues.append(QueueRecord(approach=app.id, bin=b, vehicles=max_q))
    return queues


def summarize_analytics(
    records: list[DetectionRecord],
    approaches: list[Approach],
    classes: list[str],
    fps: float,
    duration_sec: float,
    width: int,
    height: int,
    homography: list[list[float]] | None = None,
) -> dict[str, Any]:
    """Run full Phase 3 analytics on raw detection records."""
    tracks = records_to_tracks(records)
    flows, turn_ratios = compute_flows_and_turns(
        tracks=tracks,
        approaches=approaches,
        classes=classes,
        fps=fps,
        duration_sec=duration_sec,
        width=width,
        height=height,
        homography=homography,
    )
    queues = compute_queues(
        tracks=tracks,
        approaches=approaches,
        fps=fps,
        duration_sec=duration_sec,
    )
    return {
        "tracks": tracks,
        "flows": flows,
        "queues": queues,
        "turnRatios": turn_ratios,
    }
