"""Unit tests for Phase 5 Webster and grid-search signal planners."""
from __future__ import annotations

from pipeline.planner.webster import compute_webster_timing
from pipeline.schemas.models import (
    FlowRecord,
    ObservedSchema,
    QualityReport,
    QueueRecord,
)


def _obs_with_counts(ns_cars: int, ew_cars: int) -> ObservedSchema:
    flows = [
        FlowRecord(approach="north", vehicle_class="car", bin=0, count=ns_cars),
        FlowRecord(approach="south", vehicle_class="car", bin=0, count=ns_cars),
        FlowRecord(approach="east", vehicle_class="car", bin=0, count=ew_cars),
        FlowRecord(approach="west", vehicle_class="car", bin=0, count=ew_cars),
    ]
    return ObservedSchema(
        schemaVersion=1,
        binSec=10,
        classes=["car", "motorcycle", "auto_rickshaw", "bus", "truck"],
        flows=flows,
        queues=[QueueRecord(approach="north", bin=0, vehicles=0)],
        tracks=[],
        quality=QualityReport(saturatedFramePct=0.0, idBreakEstimate=0.0, countConfidence=0.0),
    )


def test_webster_respects_bounds_and_oversaturation_flag() -> None:
    obs = _obs_with_counts(ns_cars=6, ew_cars=3)
    res = compute_webster_timing(obs, duration_sec=60.0)
    assert 40 <= res["cycleSec"] <= 120
    assert res["greenNs"] >= 7 and res["greenEw"] >= 7
    assert res["oversaturated"] is False
    assert res["greenNs"] >= res["greenEw"]

    # Extreme demand -> Y >= 1.0 -> oversaturated
    heavy = _obs_with_counts(ns_cars=25, ew_cars=25)
    res_heavy = compute_webster_timing(heavy, duration_sec=60.0)
    assert res_heavy["oversaturated"] is True
    assert res_heavy["cycleSec"] == 120
