"""Pydantic models for all ChaosTwin JSON data contracts.

schemaVersion: 1 for all schemas. Bump when any field changes and update TECHNICAL.md.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# ── scene.json (6.1) ──────────────────────────────────────────────────────

class Approach(BaseModel):
    id: str
    label: str
    stop_line: list[list[float]] = Field(alias="stopLine")
    entry_zone: list[list[float]] = Field(alias="entryZone")
    queue_zone: list[list[float]] = Field(alias="queueZone")

    model_config = {"populate_by_name": True}


class SceneSchema(BaseModel):
    schema_version: Literal[1] = Field(1, alias="schemaVersion")
    clip_hash: str = Field(alias="clipHash")
    fps: float
    width: int
    height: int
    duration_sec: float = Field(alias="durationSec")
    approaches: list[Approach]
    homography: list[list[float]] | None = None
    notes: list[str] = []

    model_config = {"populate_by_name": True}


# ── observed.json (6.2) ───────────────────────────────────────────────────

class FlowRecord(BaseModel):
    approach: str
    vehicle_class: str = Field(alias="class")
    bin: int
    count: int
    mean_speed_mps: float | None = Field(None, alias="meanSpeedMps")

    model_config = {"populate_by_name": True}


class QueueRecord(BaseModel):
    approach: str
    bin: int
    vehicles: int


class TrackRecord(BaseModel):
    vehicle_class: str = Field(alias="class")
    id: str
    frames: list[int]
    boxes: list[list[float]]

    model_config = {"populate_by_name": True}


class QualityReport(BaseModel):
    saturated_frame_pct: float = Field(alias="saturatedFramePct")
    id_break_estimate: float = Field(alias="idBreakEstimate")
    count_confidence: float = Field(alias="countConfidence")

    model_config = {"populate_by_name": True}


class ObservedSchema(BaseModel):
    schema_version: Literal[1] = Field(1, alias="schemaVersion")
    bin_sec: int = Field(10, alias="binSec")
    classes: list[str]
    flows: list[FlowRecord]
    queues: list[QueueRecord]
    tracks: list[TrackRecord] = []
    quality: QualityReport

    model_config = {"populate_by_name": True}


# ── calibration.json (6.3) ────────────────────────────────────────────────

class ApproachCalib(BaseModel):
    approach: str
    observed_vph: float = Field(alias="observedVph")
    simulated_vph: float = Field(alias="simulatedVph")
    error_pct: float = Field(alias="errorPct")

    model_config = {"populate_by_name": True}


class CalibrationSchema(BaseModel):
    schema_version: Literal[1] = Field(1, alias="schemaVersion")
    seeds: list[int]
    params: dict[str, float]
    per_approach: list[ApproachCalib] = Field(alias="perApproach")
    overall_error_pct: float = Field(alias="overallErrorPct")

    model_config = {"populate_by_name": True}


# ── results.json (6.4) ────────────────────────────────────────────────────

class ClipMeta(BaseModel):
    id: str
    title: str
    location: str
    duration_sec: float = Field(alias="durationSec")

    model_config = {"populate_by_name": True}


class ReplayVehicle(BaseModel):
    id: str
    vehicle_class: str = Field(alias="class")
    t0: float
    xy: list[int]

    model_config = {"populate_by_name": True}


class Replay(BaseModel):
    hz: int = 5
    vehicles: list[ReplayVehicle]


class Phase(BaseModel):
    approach: str
    green_sec: int = Field(alias="greenSec")
    offset_sec: int = Field(alias="offsetSec")

    model_config = {"populate_by_name": True}


class PlanMetrics(BaseModel):
    mean_delay_sec: float = Field(alias="meanDelaySec")
    p95_delay_sec: float = Field(alias="p95DelaySec")
    mean_queue: float = Field(alias="meanQueue")
    throughput_vph: float = Field(alias="throughputVph")

    model_config = {"populate_by_name": True}


class Plan(BaseModel):
    id: str
    label: str
    source: Literal["baseline", "webster", "search", "ai"]
    cycle_sec: int = Field(alias="cycleSec")
    phases: list[Phase]
    metrics: PlanMetrics

    model_config = {"populate_by_name": True}


class Explanation(BaseModel):
    text: str
    cautions: list[str]


class PlansSchema(BaseModel):
    plans: list[Plan]
    recommended_plan_id: str = Field(alias="recommendedPlanId")
    explanation: Explanation

    model_config = {"populate_by_name": True}


class Provenance(BaseModel):
    models: dict[str, str]
    created_at: str = Field(alias="createdAt")
    cost_usd: float = Field(alias="costUsd")

    model_config = {"populate_by_name": True}


class ResultsSchema(BaseModel):
    schema_version: Literal[2] = Field(2, alias="schemaVersion")
    clip: ClipMeta
    scene: SceneSchema
    observed: ObservedSchema
    calibration: CalibrationSchema
    replay: Replay
    plans: list[Plan]
    recommended_plan_id: str = Field(alias="recommendedPlanId")
    explanation: Explanation
    provenance: Provenance

    model_config = {"populate_by_name": True}
