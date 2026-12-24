"""SUMO demand generator from observed binned flows (Phase 4)."""
from __future__ import annotations

import random
import xml.etree.ElementTree as ET
from pathlib import Path

from pipeline.classes import to_class_id
from pipeline.schemas.models import ObservedSchema

OPPOSITE_OUT = {
    "north": "south_out",
    "south": "north_out",
    "east": "west_out",
    "west": "east_out",
}

ALL_APPROACHES = ("north", "south", "east", "west")


def _pick_out_edge(
    src_app: str,
    turn_ratios: dict[str, dict[str, float]] | None,
    rng: random.Random,
) -> str:
    if turn_ratios and src_app in turn_ratios and turn_ratios[src_app]:
        targets = list(turn_ratios[src_app].keys())
        weights = list(turn_ratios[src_app].values())
        chosen = rng.choices(targets, weights=weights, k=1)[0]
        return f"{chosen}_out"
    # Default: 70% straight, 15% left, 15% right
    straight = OPPOSITE_OUT[src_app]
    others = [f"{a}_out" for a in ALL_APPROACHES if a != src_app and f"{a}_out" != straight]
    r = rng.random()
    if r < 0.70 or not others:
        return straight
    return rng.choice(others)


def generate_routes(
    observed: ObservedSchema,
    out_rou_path: Path,
    seed: int = 42,
    demand_scale: float = 1.0,
    bin_range: tuple[int, int] | None = None,
    turn_ratios: dict[str, dict[str, float]] | None = None,
    time_offset_sec: float = 0.0,
) -> tuple[Path, dict[str, int]]:
    """Write a SUMO routes.rou.xml file from observed flows and return expected counts per approach."""
    rng = random.Random(seed)
    bin_sec = observed.bin_sec

    if bin_range is None:
        all_bins = sorted({f.bin for f in observed.flows})
        b_start = all_bins[0] if all_bins else 0
        b_end = (all_bins[-1] + 1) if all_bins else 1
    else:
        b_start, b_end = bin_range

    vehicles: list[tuple[float, str, str, str, str]] = []
    expected_by_approach: dict[str, int] = {a: 0 for a in ALL_APPROACHES}
    idx = 0

    for flow in observed.flows:
        if flow.bin < b_start or flow.bin >= b_end:
            continue
        scaled_count = max(0, round(flow.count * demand_scale))
        if scaled_count == 0:
            continue

        cls_id = to_class_id(flow.vehicle_class)
        in_edge = f"{flow.approach}_in"
        bin_t0 = (flow.bin - b_start) * bin_sec + time_offset_sec

        for _ in range(scaled_count):
            depart = round(bin_t0 + rng.uniform(0.0, max(0.5, float(bin_sec) - 0.1)), 2)
            out_edge = _pick_out_edge(flow.approach, turn_ratios, rng)
            vehicles.append((depart, f"veh_{idx:05d}", cls_id, in_edge, out_edge))
            expected_by_approach[flow.approach] = expected_by_approach.get(flow.approach, 0) + 1
            idx += 1

    vehicles.sort(key=lambda v: v[0])

    root = ET.Element("routes")
    for depart, vid, cls_id, in_edge, out_edge in vehicles:
        veh_el = ET.SubElement(
            root,
            "vehicle",
            {
                "id": vid,
                "type": cls_id,
                "depart": f"{depart:.2f}",
                "departLane": "best",
                "departSpeed": "max",
            },
        )
        ET.SubElement(veh_el, "route", {"edges": f"{in_edge} {out_edge}"})

    out_rou_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_rou_path, encoding="utf-8", xml_declaration=True)
    return out_rou_path, expected_by_approach
