"""Signal plan generation and scoring stage (Phase 5).

Evaluates baseline (assumed fixed-time), Webster formula, and grid-search plans
in SUMO. Chooses the search candidate on 3 selection seeds and reports all plans
on 5 different evaluation seeds. Never invents numbers or labels search as 'ai'.
"""
from __future__ import annotations

import json
import logging

from pipeline.config import (
    PIPELINE_DATA_DIR,
    PLAN_ALL_RED_SEC,
    WEBSTER_SAT_FLOW_PCU_PER_HR,
    WEBSTER_STARTUP_LOST_TIME_SEC,
)
from pipeline.planner.search import (
    YELLOW_SEC,
    evaluate_plan_over_seeds,
    search_best_splits,
)
from pipeline.planner.webster import compute_webster_timing
from pipeline.schemas.models import (
    CalibrationSchema,
    Explanation,
    ObservedSchema,
    Phase,
    Plan,
    PlansSchema,
)

log = logging.getLogger(__name__)

SELECT_SEEDS = [11, 22, 33]
REPORT_SEEDS = [101, 202, 303, 404, 505]


def generate_and_score(
    meta: dict,
    force: bool = False,
    sat_flow_pcu_per_hr: float | None = None,
    startup_lost_time_sec: float | None = None,
    lost_time_sec: float | None = None,
) -> dict:
    clip_hash = meta["clipHash"]
    out_dir = PIPELINE_DATA_DIR / clip_hash
    plans_path = out_dir / "plans.json"

    if plans_path.exists() and not force:
        log.info("plans.json already exists for %s", clip_hash[:8])
        return json.loads(plans_path.read_text())

    observed = ObservedSchema.model_validate(
        json.loads((out_dir / "observed.json").read_text()), by_alias=True
    )
    calib = CalibrationSchema.model_validate(
        json.loads((out_dir / "calibration.json").read_text()), by_alias=True
    )
    turn_path = out_dir / "turn_ratios.json"
    turn_ratios = json.loads(turn_path.read_text()) if turn_path.exists() else None

    duration_sec = float(meta.get("durationSec", 60.0))
    sim_duration = duration_sec + 25.0  # allow late departures to clear junction
    d_scale = float(calib.params.get("demandScale", 1.0))
    s_scale = float(calib.params.get("speedFactorScale", 1.0))
    lat_res = float(calib.params.get("lateralResolution", 0.4))

    work_dir = out_dir / "sumo" / "planner"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Assumed baseline fixed-time plan (90s cycle: 40s NS, 3s Y, 2s AR, 40s EW, 3s Y, 2s AR)
    base_g_ns = 40
    base_g_ew = 40
    base_offset_ew = base_g_ns + YELLOW_SEC + PLAN_ALL_RED_SEC
    baseline_metrics = evaluate_plan_over_seeds(
        observed=observed,
        work_dir=work_dir,
        plan_tag="baseline",
        green_ns=base_g_ns,
        green_ew=base_g_ew,
        duration_sec=sim_duration,
        seeds=REPORT_SEEDS,
        demand_scale=d_scale,
        speed_factor_scale=s_scale,
        lateral_resolution=lat_res,
        turn_ratios=turn_ratios,
    )
    baseline_plan = Plan(
        id="baseline",
        label="Baseline Fixed-Time (Assumed 90s)",
        source="baseline",
        cycleSec=90,
        phases=[
            Phase(approach="north", greenSec=base_g_ns, offsetSec=0),
            Phase(approach="south", greenSec=base_g_ns, offsetSec=0),
            Phase(approach="east", greenSec=base_g_ew, offsetSec=base_offset_ew),
            Phase(approach="west", greenSec=base_g_ew, offsetSec=base_offset_ew),
        ],
        metrics=baseline_metrics,
    )

    # 2. Webster equisaturation plan
    effective_sat_flow = (
        sat_flow_pcu_per_hr
        if sat_flow_pcu_per_hr is not None
        else float(meta.get("websterSatFlowPcuPerHr", WEBSTER_SAT_FLOW_PCU_PER_HR))
    )
    effective_startup_lost = (
        startup_lost_time_sec
        if startup_lost_time_sec is not None
        else float(meta.get("websterStartupLostTimeSec", WEBSTER_STARTUP_LOST_TIME_SEC))
    )
    effective_lost_time = (
        lost_time_sec if lost_time_sec is not None else meta.get("websterLostTimeSec")
    )
    if effective_lost_time is not None:
        effective_lost_time = float(effective_lost_time)

    webster_cfg = compute_webster_timing(
        observed,
        duration_sec=duration_sec,
        sat_flow_pcu_per_hr=effective_sat_flow,
        startup_lost_time_sec=effective_startup_lost,
        lost_time_sec=effective_lost_time,
    )
    webster_metrics = evaluate_plan_over_seeds(
        observed=observed,
        work_dir=work_dir,
        plan_tag="webster",
        green_ns=webster_cfg["greenNs"],
        green_ew=webster_cfg["greenEw"],
        duration_sec=sim_duration,
        seeds=REPORT_SEEDS,
        demand_scale=d_scale,
        speed_factor_scale=s_scale,
        lateral_resolution=lat_res,
        turn_ratios=turn_ratios,
    )
    webster_plan = Plan(
        id="webster",
        label=f"Webster Formula ({webster_cfg['cycleSec']}s)",
        source="webster",
        cycleSec=webster_cfg["cycleSec"],
        phases=webster_cfg["phases"],
        metrics=webster_metrics,
    )

    # 3. Grid search plan: select on 3 seeds, report on 5 unseen seeds
    best_search = search_best_splits(
        observed=observed,
        work_dir=work_dir,
        duration_sec=sim_duration,
        select_seeds=SELECT_SEEDS,
        demand_scale=d_scale,
        speed_factor_scale=s_scale,
        lateral_resolution=lat_res,
        turn_ratios=turn_ratios,
    )
    search_metrics = evaluate_plan_over_seeds(
        observed=observed,
        work_dir=work_dir,
        plan_tag="search_best",
        green_ns=best_search["greenNs"],
        green_ew=best_search["greenEw"],
        duration_sec=sim_duration,
        seeds=REPORT_SEEDS,
        demand_scale=d_scale,
        speed_factor_scale=s_scale,
        lateral_resolution=lat_res,
        turn_ratios=turn_ratios,
    )
    search_plan = Plan(
        id="grid-search-opt",
        label=f"Grid Search Plan ({best_search['cycleSec']}s)",
        source="search",
        cycleSec=best_search["cycleSec"],
        phases=best_search["phases"],
        metrics=search_metrics,
    )

    plans = [baseline_plan, webster_plan, search_plan]
    best_plan = min(plans, key=lambda p: p.metrics.mean_delay_sec)

    # Template explanation filled strictly from SUMO evaluation numbers
    base_d = baseline_plan.metrics.mean_delay_sec
    best_d = best_plan.metrics.mean_delay_sec
    if best_plan.id == "baseline" or base_d <= 0:
        summary_line = (
            f"Evaluated across 5 unseen SUMO seeds ({REPORT_SEEDS}), none of the candidate plans "
            f"beat the assumed {baseline_plan.cycle_sec}s baseline (mean delay {base_d:.2f}s, "
            f"p95 {baseline_plan.metrics.p95_delay_sec:.2f}s)."
        )
    else:
        drop_pct = round(((base_d - best_d) / base_d) * 100.0, 1)
        summary_line = (
            f"Evaluated across 5 unseen SUMO seeds ({REPORT_SEEDS}), '{best_plan.label}' achieved "
            f"the lowest mean delay of {best_d:.2f}s (p95 {best_plan.metrics.p95_delay_sec:.2f}s, "
            f"throughput {best_plan.metrics.throughput_vph:.1f} vph), a {drop_pct:.1f}% reduction "
            f"vs. the assumed baseline ({base_d:.2f}s)."
        )

    cautions = [
        "Baseline timings are assumed (40s/40s green, 3s yellow, 2s all-red) because no on-site signal log was provided.",
        f"Webster calculation uses saturation flow = {webster_cfg['satFlowAssumptionPcuPerHr']:.0f} PCU/hr, lost time = {webster_cfg['lostTimeSec']:.1f}s (Y={webster_cfg['Y']:.3f}).",
        "Scoring includes uninserted-vehicle horizon penalties so gridlocked plans cannot rank well.",
    ]
    if webster_cfg["oversaturated"]:
        cautions.insert(0, f"Junction is oversaturated under Webster assumptions (Y={webster_cfg['Y']:.3f} >= 1.0).")

    plans_obj = PlansSchema(
        plans=plans,
        recommendedPlanId=best_plan.id,
        explanation=Explanation(text=summary_line, cautions=cautions),
    )
    payload = plans_obj.model_dump(by_alias=True)
    plans_path.write_text(json.dumps(payload, indent=2))
    log.info("Saved validated plans.json (recommended=%s) to %s", best_plan.id, plans_path)
    return payload
