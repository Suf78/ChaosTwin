"""SUMO-backed signal plan scoring and grid search (Phase 5)."""
from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np

from pipeline.config import (
    PLAN_ALL_RED_SEC,
    PLAN_MAX_CYCLE_SEC,
    PLAN_MIN_CYCLE_SEC,
    PLAN_MIN_GREEN_SEC,
    PLAN_YELLOW_SEC,
)
from pipeline.schemas.models import ObservedSchema, Phase, PlanMetrics
from pipeline.twin.demand_gen import generate_routes
from pipeline.twin.replay_export import (
    DEFAULT_NET_PATH,
    DEFAULT_VTYPES_PATH,
    _get_traci_backend,
)

log = logging.getLogger(__name__)

YELLOW_SEC = PLAN_YELLOW_SEC


def write_tls_additional(
    out_path: Path,
    green_ns: int,
    green_ew: int,
    yellow_sec: int = YELLOW_SEC,
    all_red_sec: int = PLAN_ALL_RED_SEC,
) -> Path:
    """Write a SUMO <tlLogic> additional XML file matching junction.net.xml J0."""
    root = ET.Element("additional")
    tl = ET.SubElement(
        root,
        "tlLogic",
        {"id": "J0", "type": "static", "programID": "custom", "offset": "0"},
    )
    ET.SubElement(tl, "phase", {"duration": str(green_ns), "state": "GGGggrrrrrGGGggrrrrr"})
    ET.SubElement(tl, "phase", {"duration": str(yellow_sec), "state": "yyyyyrrrrryyyyyrrrrr"})
    ET.SubElement(tl, "phase", {"duration": str(all_red_sec), "state": "rrrrrrrrrrrrrrrrrrrr"})
    ET.SubElement(tl, "phase", {"duration": str(green_ew), "state": "rrrrrGGGggrrrrrGGGgg"})
    ET.SubElement(tl, "phase", {"duration": str(yellow_sec), "state": "rrrrryyyyyrrrrryyyyy"})
    ET.SubElement(tl, "phase", {"duration": str(all_red_sec), "state": "rrrrrrrrrrrrrrrrrrrr"})

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


def _parse_scheduled_departs(routes_path: Path) -> dict[str, float]:
    tree = ET.parse(routes_path)
    departs: dict[str, float] = {}
    for veh in tree.getroot().findall("vehicle"):
        vid = veh.attrib["id"]
        departs[vid] = float(veh.attrib["depart"])
    return departs


def score_plan_single_seed(
    routes_path: Path,
    tls_path: Path,
    duration_sec: float,
    seed: int,
    lateral_resolution: float = 0.4,
    speed_factor_scale: float = 1.0,
    net_path: Path = DEFAULT_NET_PATH,
    vtypes_path: Path = DEFAULT_VTYPES_PATH,
) -> PlanMetrics:
    """Run SUMO with custom TLS and compute delay, p95 delay, queue, and throughput.

    Includes vehicles that never got inserted (uninserted penalty = horizon - depart)
    so gridlocked plans cannot look artificially good.
    """
    import sumolib

    scheduled = _parse_scheduled_departs(routes_path)
    backend, is_libsumo = _get_traci_backend()
    sumo_bin = "sumo" if is_libsumo else sumolib.checkBinary("sumo")

    cmd = [
        sumo_bin,
        "-n",
        str(net_path),
        "-r",
        str(routes_path),
        "-a",
        f"{vtypes_path},{tls_path}",
        "--step-length",
        "0.50",
        "--lateral-resolution",
        f"{lateral_resolution:.2f}",
        "--seed",
        str(seed),
        "--no-warnings",
        "true",
        "--no-step-log",
        "true",
        "--time-to-teleport",
        "-1",
    ]

    step_len = 0.5
    total_steps = max(1, round(duration_sec / step_len))

    backend.start(cmd)
    try:
        backend.trafficlight.setProgram("J0", "custom")
        if speed_factor_scale != 1.0:
            for vt in ("car", "motorcycle", "auto_rickshaw", "bus", "truck"):
                try:
                    cur = backend.vehicletype.getSpeedFactor(vt)
                    backend.vehicletype.setSpeedFactor(vt, cur * speed_factor_scale)
                except backend.TraCIException:
                    pass

        veh_acc_wait: dict[str, float] = {}
        inserted_ids: set[str] = set()
        arrived_count = 0
        halted_per_step: list[int] = []

        for _ in range(total_steps):
            backend.simulationStep()
            arrived_count += backend.simulation.getArrivedNumber()

            halted_now = 0
            for vid in backend.vehicle.getIDList():
                inserted_ids.add(vid)
                acc_w = float(backend.vehicle.getAccumulatedWaitingTime(vid))
                veh_acc_wait[vid] = max(veh_acc_wait.get(vid, 0.0), acc_w)
                if float(backend.vehicle.getSpeed(vid)) < 0.5:
                    halted_now += 1
            halted_per_step.append(halted_now)

        # Account for EVERY scheduled vehicle, including uninserted ones
        all_delays: list[float] = []
        for vid, depart_t in scheduled.items():
            if vid in inserted_ids:
                all_delays.append(veh_acc_wait.get(vid, 0.0))
            else:
                all_delays.append(max(0.0, duration_sec - depart_t))

        if all_delays:
            mean_delay = round(float(np.mean(all_delays)), 2)
            p95_delay = round(float(np.percentile(all_delays, 95)), 2)
        else:
            mean_delay = 0.0
            p95_delay = 0.0

        mean_queue = round(float(np.mean(halted_per_step)), 2) if halted_per_step else 0.0
        throughput_vph = round(arrived_count * (3600.0 / max(1.0, duration_sec)), 1)

        return PlanMetrics(
            meanDelaySec=mean_delay,
            p95DelaySec=p95_delay,
            meanQueue=mean_queue,
            throughputVph=throughput_vph,
        )
    finally:
        backend.close()


def evaluate_plan_over_seeds(
    observed: ObservedSchema,
    work_dir: Path,
    plan_tag: str,
    green_ns: int,
    green_ew: int,
    duration_sec: float,
    seeds: list[int],
    demand_scale: float = 1.0,
    speed_factor_scale: float = 1.0,
    lateral_resolution: float = 0.4,
    turn_ratios: dict[str, dict[str, float]] | None = None,
) -> PlanMetrics:
    """Evaluate a (green_ns, green_ew) plan across multiple SUMO seeds."""
    tls_path = write_tls_additional(work_dir / f"{plan_tag}.tls.xml", green_ns, green_ew)
    results: list[PlanMetrics] = []
    for s in seeds:
        rou_path = work_dir / f"routes_s{s}.rou.xml"
        if not rou_path.exists():
            generate_routes(
                observed,
                rou_path,
                seed=s,
                demand_scale=demand_scale,
                turn_ratios=turn_ratios,
            )
        metrics = score_plan_single_seed(
            routes_path=rou_path,
            tls_path=tls_path,
            duration_sec=duration_sec,
            seed=s,
            lateral_resolution=lateral_resolution,
            speed_factor_scale=speed_factor_scale,
        )
        results.append(metrics)

    n = len(results)
    return PlanMetrics(
        meanDelaySec=round(sum(m.mean_delay_sec for m in results) / n, 2),
        p95DelaySec=round(sum(m.p95_delay_sec for m in results) / n, 2),
        meanQueue=round(sum(m.mean_queue for m in results) / n, 2),
        throughputVph=round(sum(m.throughput_vph for m in results) / n, 1),
    )


def search_best_splits(
    observed: ObservedSchema,
    work_dir: Path,
    duration_sec: float,
    select_seeds: list[int],
    demand_scale: float = 1.0,
    speed_factor_scale: float = 1.0,
    lateral_resolution: float = 0.4,
    turn_ratios: dict[str, dict[str, float]] | None = None,
) -> dict[str, Any]:
    """Grid search over valid cycle lengths and green splits on `select_seeds`."""
    lost_time = 2 * (YELLOW_SEC + PLAN_ALL_RED_SEC)
    candidates: list[tuple[int, int, int]] = []

    for cycle in (40, 50, 60, 75, 90, 110):
        if not (PLAN_MIN_CYCLE_SEC <= cycle <= PLAN_MAX_CYCLE_SEC):
            continue
        avail = cycle - lost_time
        for frac in (0.30, 0.45, 0.50, 0.60, 0.70):
            g_ns = max(PLAN_MIN_GREEN_SEC, min(avail - PLAN_MIN_GREEN_SEC, round(avail * frac)))
            g_ew = avail - g_ns
            if g_ew >= PLAN_MIN_GREEN_SEC and (cycle, g_ns, g_ew) not in candidates:
                candidates.append((cycle, g_ns, g_ew))

    best: dict[str, Any] | None = None
    for idx, (cycle, g_ns, g_ew) in enumerate(candidates):
        metrics = evaluate_plan_over_seeds(
            observed=observed,
            work_dir=work_dir,
            plan_tag=f"cand_{idx}",
            green_ns=g_ns,
            green_ew=g_ew,
            duration_sec=duration_sec,
            seeds=select_seeds,
            demand_scale=demand_scale,
            speed_factor_scale=speed_factor_scale,
            lateral_resolution=lateral_resolution,
            turn_ratios=turn_ratios,
        )
        if best is None or metrics.mean_delay_sec < best["selectMetrics"].mean_delay_sec:
            best = {
                "cycleSec": cycle,
                "greenNs": g_ns,
                "greenEw": g_ew,
                "selectMetrics": metrics,
            }

    assert best is not None
    ew_offset = best["greenNs"] + YELLOW_SEC + PLAN_ALL_RED_SEC
    best["phases"] = [
        Phase(approach="north", greenSec=best["greenNs"], offsetSec=0),
        Phase(approach="south", greenSec=best["greenNs"], offsetSec=0),
        Phase(approach="east", greenSec=best["greenEw"], offsetSec=ew_offset),
        Phase(approach="west", greenSec=best["greenEw"], offsetSec=ew_offset),
    ]
    return best
