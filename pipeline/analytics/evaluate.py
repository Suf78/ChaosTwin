"""Evaluation of detector counts against ground_truth.csv (Phase 3)."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from pipeline.classes import to_class_id
from pipeline.schemas.models import FlowRecord, QualityReport, TrackRecord


def load_ground_truth_counts(csv_path: Path) -> dict[str, int]:
    """Load per-class hand counts from CSV (supports `class,count` or `approach,class,count`)."""
    if not csv_path.exists():
        return {}

    totals: dict[str, int] = defaultdict(int)
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_cls = row.get("class") or row.get("vehicle_class") or ""
            raw_cnt = row.get("count") or "0"
            if not raw_cls:
                continue
            totals[to_class_id(raw_cls)] += int(float(raw_cnt))
    return dict(totals)


def compute_error_table(
    flows: list[FlowRecord],
    ground_truth: dict[str, int],
) -> list[dict[str, float | int | str]]:
    """Compute per-class predicted count, ground truth count, and error %."""
    pred_by_class: dict[str, int] = defaultdict(int)
    for flow in flows:
        pred_by_class[to_class_id(flow.vehicle_class)] += flow.count

    all_classes = sorted(set(pred_by_class.keys()) | set(ground_truth.keys()))
    rows: list[dict[str, float | int | str]] = []
    for cls in all_classes:
        pred = pred_by_class.get(cls, 0)
        gt = ground_truth.get(cls, 0)
        abs_err = abs(pred - gt)
        if gt > 0:
            err_pct = round((abs_err / gt) * 100.0, 2)
        elif pred == 0:
            err_pct = 0.0
        else:
            err_pct = 100.0
        rows.append(
            {
                "class": cls,
                "predicted": pred,
                "ground_truth": gt,
                "abs_error": abs_err,
                "error_pct": err_pct,
            }
        )
    return rows


def estimate_id_break_rate(tracks: list[TrackRecord]) -> float:
    """Estimate % of tracks with frame gaps (ID fragmentation indicator)."""
    if not tracks:
        return 0.0
    broken = 0
    for trk in tracks:
        if len(trk.frames) < 2:
            continue
        has_gap = any(
            (trk.frames[i] - trk.frames[i - 1]) > 1
            for i in range(1, len(trk.frames))
        )
        if has_gap:
            broken += 1
    return round((broken / len(tracks)) * 100.0, 2)


def build_quality_report(
    flows: list[FlowRecord],
    tracks: list[TrackRecord],
    ground_truth_path: Path | None = None,
    has_object_cap: bool = False,
) -> tuple[QualityReport, list[dict[str, float | int | str]]]:
    """Build QualityReport from measured errors (never fabricated)."""
    gt_counts = (
        load_ground_truth_counts(ground_truth_path)
        if ground_truth_path is not None
        else {}
    )
    error_rows = compute_error_table(flows, gt_counts) if gt_counts else []

    if error_rows:
        gt_rows = [r for r in error_rows if int(r["ground_truth"]) > 0]
        if gt_rows:
            mean_err_pct = sum(float(r["error_pct"]) for r in gt_rows) / len(gt_rows)
            confidence = round(max(0.0, min(1.0, 1.0 - (mean_err_pct / 100.0))), 4)
        else:
            confidence = 0.0
    else:
        # Ground truth not provided yet -> 0.0 (not measured)
        confidence = 0.0

    report = QualityReport(
        saturatedFramePct=0.0,
        idBreakEstimate=estimate_id_break_rate(tracks),
        countConfidence=confidence,
    )
    return report, error_rows


def format_error_table(rows: list[dict[str, float | int | str]]) -> str:
    """Format per-class error table for console output."""
    if not rows:
        return "No ground_truth.csv found — per-class error not measured."
    header = f"{'Class':<16} {'Predicted':>10} {'GroundTruth':>12} {'AbsErr':>8} {'Error%':>8}"
    sep = "-" * len(header)
    lines = [header, sep]
    for r in rows:
        lines.append(
            f"{r['class']!s:<16} {int(r['predicted']):>10} "
            f"{int(r['ground_truth']):>12} {int(r['abs_error']):>8} "
            f"{float(r['error_pct']):>7.2f}%"
        )
    return "\n".join(lines)
