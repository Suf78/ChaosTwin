"""SUMO libsumo runner and trajectory replay exporter (Phase 4)."""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any

import sumolib

import sumo

if sys.platform == "win32":
    _sumo_bin = Path(sumo.SUMO_HOME) / "bin"
    if _sumo_bin.exists():
        os.environ["PATH"] = str(_sumo_bin) + os.pathsep + os.environ.get("PATH", "")
        if hasattr(os, "add_dll_directory"):
            os.add_dll_directory(str(_sumo_bin))

from pipeline.schemas.models import Replay, ReplayVehicle

log = logging.getLogger(__name__)

DEFAULT_NET_PATH = Path("sumo/network/junction.net.xml")
DEFAULT_VTYPES_PATH = Path("sumo/vtypes/indian_traffic.xml")


def _get_traci_backend() -> tuple[Any, bool]:
    """Return (traci_module, is_libsumo). Uses traci under pytest to avoid Windows DLL clashes."""
    if "pytest" in sys.modules:
        import traci

        return traci, False
    try:
        import libsumo

        return libsumo, True
    except ImportError:
        import traci

        return traci, False


def _world_to_norm_int(x: float, y: float, bound: float = 150.0) -> tuple[int, int]:
    """Map SUMO world coordinates [-bound, bound] to [0, 1000] integers for ReplayVehicle."""
    nx = max(0, min(1000, round(((x + bound) / (2.0 * bound)) * 1000.0)))
    ny = max(0, min(1000, round(((bound - y) / (2.0 * bound)) * 1000.0)))
    return nx, ny


def run_sumo_simulation(
    routes_path: Path,
    duration_sec: float,
    seed: int = 42,
    lateral_resolution: float = 0.4,
    step_length: float = 0.2,
    replay_hz: int = 5,
    speed_factor_scale: float = 1.0,
    net_path: Path = DEFAULT_NET_PATH,
    vtypes_path: Path = DEFAULT_VTYPES_PATH,
    collect_replay: bool = False,
) -> dict[str, Any]:
    """Execute a SUMO sublane simulation via libsumo and return approach counts + optional replay."""
    if not net_path.exists():
        raise FileNotFoundError(f"SUMO network not found: {net_path}")
    if not vtypes_path.exists():
        raise FileNotFoundError(f"SUMO vTypes not found: {vtypes_path}")

    backend, is_libsumo = _get_traci_backend()
    sumo_bin = "sumo" if is_libsumo else sumolib.checkBinary("sumo")

    cmd = [
        sumo_bin,
        "-n",
        str(net_path),
        "-r",
        str(routes_path),
        "-a",
        str(vtypes_path),
        "--step-length",
        f"{step_length:.2f}",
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

    backend.start(cmd)
    try:
        if speed_factor_scale != 1.0:
            for vt in ("car", "motorcycle", "auto_rickshaw", "bus", "truck"):
                try:
                    cur = backend.vehicletype.getSpeedFactor(vt)
                    backend.vehicletype.setSpeedFactor(vt, cur * speed_factor_scale)
                except backend.TraCIException:
                    pass

        total_steps = max(1, round(duration_sec / step_length))
        sample_every = max(1, round((1.0 / replay_hz) / step_length))

        crossed_by_approach: dict[str, int] = {
            "north": 0,
            "south": 0,
            "east": 0,
            "west": 0,
        }
        seen_on_in: dict[str, str] = {}
        counted_ids: set[str] = set()

        veh_tracks: dict[str, dict[str, Any]] = {}
        delays: list[float] = []

        for step in range(total_steps):
            backend.simulationStep()
            t_now = backend.simulation.getTime()

            active_ids = backend.vehicle.getIDList()
            for vid in active_ids:
                road = backend.vehicle.getRoadID(vid)
                if road.endswith("_in"):
                    seen_on_in[vid] = road[:-3]
                elif vid in seen_on_in and vid not in counted_ids and not road.endswith("_in"):
                    app = seen_on_in[vid]
                    crossed_by_approach[app] = crossed_by_approach.get(app, 0) + 1
                    counted_ids.add(vid)

                if collect_replay and (step % sample_every == 0):
                    x, y = backend.vehicle.getPosition(vid)
                    nx, ny = _world_to_norm_int(x, y)
                    if vid not in veh_tracks:
                        vtype = backend.vehicle.getTypeID(vid)
                        veh_tracks[vid] = {
                            "id": vid,
                            "class": vtype,
                            "t0": round(t_now, 2),
                            "xy": [],
                        }
                    veh_tracks[vid]["xy"].extend([nx, ny])

                wt = backend.vehicle.getWaitingTime(vid)
                if wt > 0:
                    delays.append(wt)

        replay_obj = None
        if collect_replay:
            replay_obj = Replay(
                hz=replay_hz,
                vehicles=[ReplayVehicle(**v) for v in veh_tracks.values()],
            )

        return {
            "crossedByApproach": crossed_by_approach,
            "replay": replay_obj,
            "meanWaitingSec": round(sum(delays) / len(delays), 2) if delays else 0.0,
        }
    finally:
        backend.close()
