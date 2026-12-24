"""Unit tests for Phase 4 SUMO digital twin (demand_gen, libsumo, calibration)."""
from __future__ import annotations

from pathlib import Path

from pipeline.schemas.models import (
    FlowRecord,
    ObservedSchema,
    QualityReport,
    QueueRecord,
)
from pipeline.twin.demand_gen import generate_routes
from pipeline.twin.replay_export import run_sumo_simulation


def _dummy_observed() -> ObservedSchema:
    flows = [
        FlowRecord(approach="north", vehicle_class="car", bin=0, count=2, meanSpeedMps=6.0),
        FlowRecord(approach="south", vehicle_class="auto_rickshaw", bin=0, count=2, meanSpeedMps=5.0),
        FlowRecord(approach="east", vehicle_class="motorcycle", bin=1, count=3, meanSpeedMps=7.0),
        FlowRecord(approach="west", vehicle_class="bus", bin=1, count=1, meanSpeedMps=4.0),
    ]
    queues = [QueueRecord(approach="north", bin=0, vehicles=2)]
    return ObservedSchema(
        schemaVersion=1,
        binSec=10,
        classes=["car", "motorcycle", "auto_rickshaw", "bus", "truck"],
        flows=flows,
        queues=queues,
        tracks=[],
        quality=QualityReport(saturatedFramePct=0.0, idBreakEstimate=0.0, countConfidence=0.0),
    )


def test_generate_routes_half_split_and_vtypes(tmp_path: Path) -> None:
    obs = _dummy_observed()
    rou1, exp1 = generate_routes(obs, tmp_path / "h1.rou.xml", bin_range=(0, 1))
    assert rou1.exists()
    assert exp1["north"] == 2 and exp1["south"] == 2 and exp1["east"] == 0
    xml_text = rou1.read_text()
    assert 'type="auto_rickshaw"' in xml_text


def test_sumo_sublane_simulation_runs(tmp_path: Path) -> None:
    obs = _dummy_observed()
    rou, _ = generate_routes(obs, tmp_path / "full.rou.xml", bin_range=(0, 2))
    res = run_sumo_simulation(
        routes_path=rou,
        duration_sec=35.0,
        seed=42,
        lateral_resolution=0.4,
        replay_hz=5,
        collect_replay=True,
    )
    assert sum(res["crossedByApproach"].values()) >= 1
    assert res["replay"] is not None
    assert len(res["replay"].vehicles) >= 1
