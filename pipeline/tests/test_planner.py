"""Unit tests for Phase 5 Webster and grid-search signal planners."""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest

from pipeline import config as pipeline_config
from pipeline import run as pipeline_run
from pipeline.planner import plan_generate
from pipeline.planner.webster import (
    DEFAULT_SAT_FLOW_PCU_PER_HR,
    DEFAULT_STARTUP_LOST_TIME_SEC,
    compute_webster_timing,
)
from pipeline.schemas.models import (
    CalibrationSchema,
    FlowRecord,
    ObservedSchema,
    PlanMetrics,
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
    assert res["satFlowAssumptionPcuPerHr"] == DEFAULT_SAT_FLOW_PCU_PER_HR
    assert res["startupLostTimeSec"] == DEFAULT_STARTUP_LOST_TIME_SEC
    assert res["lostTimeSec"] == 10.0

    # Extreme demand -> Y >= 1.0 -> oversaturated
    heavy = _obs_with_counts(ns_cars=25, ew_cars=25)
    res_heavy = compute_webster_timing(heavy, duration_sec=60.0)
    assert res_heavy["oversaturated"] is True
    assert res_heavy["cycleSec"] == 120


def test_webster_custom_saturation_flow_vs_default() -> None:
    # 10 NS + 6 EW cars in 60s -> 600 + 360 = 960 PCU/hr total critical flow
    obs = _obs_with_counts(ns_cars=10, ew_cars=6)
    default_res = compute_webster_timing(obs, duration_sec=60.0)
    low_sat_res = compute_webster_timing(
        obs, duration_sec=60.0, sat_flow_pcu_per_hr=1200.0
    )
    high_sat_res = compute_webster_timing(
        obs, duration_sec=60.0, sat_flow_pcu_per_hr=2400.0
    )

    assert low_sat_res["satFlowAssumptionPcuPerHr"] == 1200.0
    assert high_sat_res["satFlowAssumptionPcuPerHr"] == 2400.0
    assert low_sat_res["Y"] > default_res["Y"] > high_sat_res["Y"]
    assert low_sat_res["cycleSec"] >= default_res["cycleSec"] >= high_sat_res["cycleSec"]

    # Very low saturation flow triggers oversaturation (Y >= 1.0)
    oversat_res = compute_webster_timing(
        obs, duration_sec=60.0, sat_flow_pcu_per_hr=900.0
    )
    assert oversat_res["Y"] >= 1.0
    assert oversat_res["oversaturated"] is True
    assert oversat_res["cycleSec"] == 120


def test_webster_custom_startup_and_total_lost_time() -> None:
    obs = _obs_with_counts(ns_cars=10, ew_cars=6)
    default_res = compute_webster_timing(obs, duration_sec=60.0)
    startup_res = compute_webster_timing(
        obs, duration_sec=60.0, startup_lost_time_sec=3.0
    )
    explicit_res = compute_webster_timing(
        obs, duration_sec=60.0, lost_time_sec=20.0
    )

    # 2 phases * (3s yellow + 2s all_red + 3s startup) = 16.0s
    assert startup_res["startupLostTimeSec"] == 3.0
    assert startup_res["lostTimeSec"] == 16.0
    assert startup_res["cycleSec"] > default_res["cycleSec"]
    intergreen = 2 * (startup_res["yellowSec"] + startup_res["allRedSec"])
    assert startup_res["greenNs"] + startup_res["greenEw"] + intergreen == startup_res["cycleSec"]

    assert explicit_res["lostTimeSec"] == 20.0
    assert explicit_res["cycleSec"] > startup_res["cycleSec"]
    assert explicit_res["greenNs"] + explicit_res["greenEw"] + intergreen == explicit_res["cycleSec"]


def test_webster_rejects_invalid_parameters() -> None:
    obs = _obs_with_counts(ns_cars=5, ew_cars=5)
    with pytest.raises(ValueError, match="sat_flow_pcu_per_hr"):
        compute_webster_timing(obs, duration_sec=60.0, sat_flow_pcu_per_hr=0.0)
    with pytest.raises(ValueError, match="startup_lost_time_sec"):
        compute_webster_timing(obs, duration_sec=60.0, startup_lost_time_sec=-1.0)
    with pytest.raises(ValueError, match="lost_time_sec"):
        compute_webster_timing(obs, duration_sec=60.0, lost_time_sec=-2.0)
    with pytest.raises(ValueError, match="yellow_sec"):
        compute_webster_timing(obs, duration_sec=60.0, yellow_sec=-1)


def test_config_env_overrides_webster_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WEBSTER_SAT_FLOW_PCU_PER_HR", "1500.0")
    monkeypatch.setenv("WEBSTER_STARTUP_LOST_TIME_SEC", "2.5")
    try:
        reloaded = importlib.reload(pipeline_config)
        assert reloaded.WEBSTER_SAT_FLOW_PCU_PER_HR == 1500.0
        assert reloaded.WEBSTER_STARTUP_LOST_TIME_SEC == 2.5
    finally:
        monkeypatch.delenv("WEBSTER_SAT_FLOW_PCU_PER_HR", raising=False)
        monkeypatch.delenv("WEBSTER_STARTUP_LOST_TIME_SEC", raising=False)
        importlib.reload(pipeline_config)


def test_generate_and_score_passes_meta_webster_overrides(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    clip_hash = "abc123def456"
    clip_dir = tmp_path / clip_hash
    clip_dir.mkdir(parents=True)

    obs = _obs_with_counts(ns_cars=10, ew_cars=6)
    (clip_dir / "observed.json").write_text(json.dumps(obs.model_dump(by_alias=True)))
    calib = CalibrationSchema(
        schemaVersion=1,
        seeds=[1, 2, 3],
        params={"demandScale": 1.0, "speedFactorScale": 1.0, "lateralResolution": 0.4},
        perApproach=[],
        overallErrorPct=0.0,
    )
    (clip_dir / "calibration.json").write_text(json.dumps(calib.model_dump(by_alias=True)))

    monkeypatch.setattr(plan_generate, "PIPELINE_DATA_DIR", tmp_path)
    monkeypatch.setattr(
        plan_generate,
        "evaluate_plan_over_seeds",
        lambda **kwargs: PlanMetrics(
            meanDelaySec=10.0, p95DelaySec=20.0, meanQueue=1.0, throughputVph=500.0
        ),
    )
    monkeypatch.setattr(
        plan_generate,
        "search_best_splits",
        lambda **kwargs: {
            "cycleSec": 50,
            "greenNs": 20,
            "greenEw": 20,
            "phases": [],
        },
    )

    meta = {
        "clipHash": clip_hash,
        "durationSec": 60.0,
        "websterSatFlowPcuPerHr": 1400.0,
        "websterStartupLostTimeSec": 2.0,
    }
    payload = plan_generate.generate_and_score(meta, force=True)
    cautions_text = " ".join(payload["explanation"]["cautions"])
    assert "1400 PCU/hr" in cautions_text
    assert "lost time = 14.0s" in cautions_text


def test_run_cli_accepts_webster_flags(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    clips_dir = tmp_path / "data" / "clips"
    clips_dir.mkdir(parents=True)
    (clips_dir / "demo.mp4").write_bytes(b"fake")

    captured_meta: dict = {}

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pipeline_run, "PIPELINE_DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(
        "pipeline.ingest.ingest.ingest",
        lambda *args, **kwargs: {"clipHash": "deadbeef1234", "durationSec": 60.0},
    )
    for mod_name, fn_name in [
        ("pipeline.perception.scene_pass", "scene_pass"),
        ("pipeline.perception.sam_detect", "sam_detect"),
        ("pipeline.twin.calibrate", "calibrate"),
        ("pipeline.bundle.write_bundle", "write_bundle"),
    ]:
        mod = importlib.import_module(mod_name)
        monkeypatch.setattr(mod, fn_name, lambda meta, force=False: None)

    def _fake_generate(meta: dict, force: bool = False) -> dict:
        captured_meta.update(meta)
        return {}

    monkeypatch.setattr(plan_generate, "generate_and_score", _fake_generate)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pipeline.run",
            "--clip",
            "demo",
            "--sat-flow",
            "1550",
            "--startup-lost-time",
            "1.5",
        ],
    )
    pipeline_run.main()

    assert captured_meta["websterSatFlowPcuPerHr"] == 1550.0
    assert captured_meta["websterStartupLostTimeSec"] == 1.5
