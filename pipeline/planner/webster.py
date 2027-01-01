"""Webster optimal cycle and green-split calculator (Phase 5).

Formula:
    C = (1.5 * L + 5) / (1 - Y)
where:
    - L = total lost time per cycle (number of phases * (yellow + all_red)).
    - Y = sum of critical flow ratios y_i = q_i / s_i for each phase.

Saturation flow assumption:
    s = 1800 PCU/hour per approach lane group (mixed urban arterial),
    with PCU factors: motorcycle=0.5, auto_rickshaw=0.75, car=1.0, bus=2.5, truck=2.5.
"""
from __future__ import annotations

import logging
from typing import Any

from pipeline.classes import to_class_id
from pipeline.config import (
    PLAN_ALL_RED_SEC,
    PLAN_MAX_CYCLE_SEC,
    PLAN_MIN_CYCLE_SEC,
    PLAN_MIN_GREEN_SEC,
    PLAN_YELLOW_SEC,
    WEBSTER_SAT_FLOW_PCU_PER_HR,
    WEBSTER_STARTUP_LOST_TIME_SEC,
)
from pipeline.schemas.models import ObservedSchema, Phase

log = logging.getLogger(__name__)

DEFAULT_SAT_FLOW_PCU_PER_HR = 1800.0
DEFAULT_YELLOW_SEC = 3
DEFAULT_STARTUP_LOST_TIME_SEC = 0.0

PCU_WEIGHTS: dict[str, float] = {
    "motorcycle": 0.5,
    "auto_rickshaw": 0.75,
    "car": 1.0,
    "bus": 2.5,
    "truck": 2.5,
}


def estimate_approach_pcu_vph(
    observed: ObservedSchema, duration_sec: float
) -> dict[str, float]:
    """Convert observed binned counts into PCU/hour per approach."""
    hours = max(1e-6, duration_sec / 3600.0)
    pcu_totals: dict[str, float] = {"north": 0.0, "south": 0.0, "east": 0.0, "west": 0.0}
    for f in observed.flows:
        cls_id = to_class_id(f.vehicle_class)
        w = PCU_WEIGHTS.get(cls_id, 1.0)
        if f.approach in pcu_totals:
            pcu_totals[f.approach] += f.count * w
    return {app: round(val / hours, 2) for app, val in pcu_totals.items()}


def compute_webster_timing(
    observed: ObservedSchema,
    duration_sec: float,
    sat_flow_pcu_per_hr: float = WEBSTER_SAT_FLOW_PCU_PER_HR,
    yellow_sec: int = PLAN_YELLOW_SEC,
    all_red_sec: int = PLAN_ALL_RED_SEC,
    min_green_sec: int = PLAN_MIN_GREEN_SEC,
    min_cycle_sec: int = PLAN_MIN_CYCLE_SEC,
    max_cycle_sec: int = PLAN_MAX_CYCLE_SEC,
    startup_lost_time_sec: float = WEBSTER_STARTUP_LOST_TIME_SEC,
    lost_time_sec: float | None = None,
) -> dict[str, Any]:
    """Compute Webster cycle length and N-S / E-W green splits."""
    if sat_flow_pcu_per_hr <= 0:
        raise ValueError("sat_flow_pcu_per_hr must be positive.")
    if yellow_sec < 0 or all_red_sec < 0:
        raise ValueError("yellow_sec and all_red_sec must be non-negative.")
    if startup_lost_time_sec < 0:
        raise ValueError("startup_lost_time_sec must be non-negative.")
    if lost_time_sec is not None and lost_time_sec < 0:
        raise ValueError("lost_time_sec must be non-negative.")

    pcu_vph = estimate_approach_pcu_vph(observed, duration_sec)
    q_ns = max(pcu_vph["north"], pcu_vph["south"])
    q_ew = max(pcu_vph["east"], pcu_vph["west"])

    y_ns = q_ns / sat_flow_pcu_per_hr
    y_ew = q_ew / sat_flow_pcu_per_hr
    Y = y_ns + y_ew

    # 2 phase groups (NS, EW), each losing yellow + all_red (+ optional startup lost time)
    intergreen_sec = 2 * (yellow_sec + all_red_sec)
    if lost_time_sec is not None:
        L = float(lost_time_sec)
    else:
        L = float(intergreen_sec) + 2.0 * float(startup_lost_time_sec)
    oversaturated = Y >= 1.0

    if oversaturated:
        log.warning("Junction is oversaturated (Y=%.3f >= 1.0); clamping cycle to %ds.", Y, max_cycle_sec)
        raw_cycle = float(max_cycle_sec)
    else:
        raw_cycle = (1.5 * L + 5.0) / max(0.05, 1.0 - Y)

    cycle_sec = max(min_cycle_sec, min(max_cycle_sec, round(raw_cycle)))
    avail_green = max(2 * min_green_sec, cycle_sec - intergreen_sec)

    if Y > 0:
        g_ns = round(avail_green * (y_ns / Y))
    else:
        g_ns = avail_green // 2

    g_ns = max(min_green_sec, min(avail_green - min_green_sec, g_ns))
    g_ew = avail_green - g_ns
    # Ensure cycle_sec exactly equals g_ns + g_ew + intergreen_sec
    cycle_sec = g_ns + g_ew + intergreen_sec

    ew_offset = g_ns + yellow_sec + all_red_sec
    phases = [
        Phase(approach="north", greenSec=g_ns, offsetSec=0),
        Phase(approach="south", greenSec=g_ns, offsetSec=0),
        Phase(approach="east", greenSec=g_ew, offsetSec=ew_offset),
        Phase(approach="west", greenSec=g_ew, offsetSec=ew_offset),
    ]

    return {
        "cycleSec": cycle_sec,
        "greenNs": g_ns,
        "greenEw": g_ew,
        "yellowSec": yellow_sec,
        "allRedSec": all_red_sec,
        "startupLostTimeSec": startup_lost_time_sec,
        "lostTimeSec": L,
        "Y": round(Y, 4),
        "oversaturated": oversaturated,
        "satFlowAssumptionPcuPerHr": sat_flow_pcu_per_hr,
        "phases": phases,
    }
