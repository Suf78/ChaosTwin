"""Twin calibration and replay export (Phase 4).

Calibrates demandScale and speedFactorScale on the first half of the clip
(<= 30 SUMO runs), then reports per-approach error on the unseen second half.
"""
from __future__ import annotations

import json
import logging

from pipeline.config import PIPELINE_DATA_DIR, SUMO_CALIB_MAX_ITER, SUMO_REPLAY_HZ
from pipeline.schemas.models import (
    ApproachCalib,
    CalibrationSchema,
    ObservedSchema,
)
from pipeline.twin.demand_gen import ALL_APPROACHES, generate_routes
from pipeline.twin.replay_export import run_sumo_simulation

log = logging.getLogger(__name__)


def _observed_by_approach(
    observed: ObservedSchema, bin_start: int, bin_end: int
) -> dict[str, int]:
    totals = {a: 0 for a in ALL_APPROACHES}
    for f in observed.flows:
        if bin_start <= f.bin < bin_end and f.approach in totals:
            totals[f.approach] += f.count
    return totals


def _compute_approach_errors(
    obs_counts: dict[str, int],
    sim_counts: dict[str, int],
    window_sec: float,
) -> tuple[list[ApproachCalib], float]:
    scale_to_vph = 3600.0 / max(1.0, window_sec)
    per_app: list[ApproachCalib] = []
    tot_obs = 0.0
    tot_abs_err = 0.0

    for app in ALL_APPROACHES:
        obs_vph = round(obs_counts.get(app, 0) * scale_to_vph, 1)
        sim_vph = round(sim_counts.get(app, 0) * scale_to_vph, 1)
        if obs_vph > 0:
            err_pct = round(abs(sim_vph - obs_vph) / obs_vph * 100.0, 2)
        elif sim_vph == 0:
            err_pct = 0.0
        else:
            err_pct = 100.0

        per_app.append(
            ApproachCalib(
                approach=app,
                observedVph=obs_vph,
                simulatedVph=sim_vph,
                errorPct=err_pct,
            )
        )
        tot_obs += obs_vph
        tot_abs_err += abs(sim_vph - obs_vph)

    overall_err = round((tot_abs_err / tot_obs) * 100.0, 2) if tot_obs > 0 else 0.0
    return per_app, overall_err


def calibrate(meta: dict, force: bool = False) -> dict:
    """Calibrate SUMO sublane twin on first half and evaluate on unseen second half."""
    clip_hash = meta["clipHash"]
    out_dir = PIPELINE_DATA_DIR / clip_hash
    calib_path = out_dir / "calibration.json"
    replay_path = out_dir / "replay.json"

    if calib_path.exists() and replay_path.exists() and not force:
        log.info("calibration.json and replay.json already exist for %s", clip_hash[:8])
        return json.loads(calib_path.read_text())

    obs_path = out_dir / "observed.json"
    if not obs_path.exists():
        raise FileNotFoundError(f"observed.json missing at {obs_path}. Run sam_detect first.")

    observed = ObservedSchema.model_validate(json.loads(obs_path.read_text()), by_alias=True)
    turn_path = out_dir / "turn_ratios.json"
    turn_ratios = json.loads(turn_path.read_text()) if turn_path.exists() else None

    all_bins = sorted({f.bin for f in observed.flows})
    num_bins = (all_bins[-1] + 1) if all_bins else 1
    mid_bin = max(1, num_bins // 2)
    half1_sec = mid_bin * observed.bin_sec
    half2_sec = max(observed.bin_sec, (num_bins - mid_bin) * observed.bin_sec)

    obs_half1 = _observed_by_approach(observed, 0, mid_bin)
    obs_half2 = _observed_by_approach(observed, mid_bin, num_bins)

    # Candidate grid (<= 30 total SUMO runs)
    max_runs = min(30, SUMO_CALIB_MAX_ITER)
    candidates = [
        (d_scale, s_scale)
        for d_scale in (0.9, 1.0, 1.15, 1.3, 1.5)
        for s_scale in (0.85, 1.0, 1.15)
    ][:max_runs]

    best_params = {"demandScale": 1.0, "speedFactorScale": 1.0, "lateralResolution": 0.4}
    best_err = float("inf")
    sim_dir = out_dir / "sumo"
    sim_dir.mkdir(parents=True, exist_ok=True)

    calib_seeds = [42]
    for idx, (d_scale, s_scale) in enumerate(candidates):
        rou_path = sim_dir / f"calib_{idx}.rou.xml"
        generate_routes(
            observed,
            rou_path,
            seed=calib_seeds[0],
            demand_scale=d_scale,
            bin_range=(0, mid_bin),
            turn_ratios=turn_ratios,
        )
        res = run_sumo_simulation(
            routes_path=rou_path,
            duration_sec=float(half1_sec) + 15.0,
            seed=calib_seeds[0],
            lateral_resolution=0.4,
            speed_factor_scale=s_scale,
            collect_replay=False,
        )
        _, err = _compute_approach_errors(
            obs_half1, res["crossedByApproach"], float(half1_sec)
        )
        if err < best_err:
            best_err = err
            best_params = {
                "demandScale": d_scale,
                "speedFactorScale": s_scale,
                "lateralResolution": 0.4,
            }

    log.info("Best first-half calibration params=%s (train err=%.2f%%)", best_params, best_err)

    # Evaluate on unseen second half across 3 seeds
    eval_seeds = [101, 202, 303]
    agg_sim_half2 = {a: 0.0 for a in ALL_APPROACHES}
    for s in eval_seeds:
        rou_h2 = sim_dir / f"eval_h2_{s}.rou.xml"
        generate_routes(
            observed,
            rou_h2,
            seed=s,
            demand_scale=best_params["demandScale"],
            bin_range=(mid_bin, num_bins),
            turn_ratios=turn_ratios,
        )
        res_h2 = run_sumo_simulation(
            routes_path=rou_h2,
            duration_sec=float(half2_sec) + 15.0,
            seed=s,
            lateral_resolution=best_params["lateralResolution"],
            speed_factor_scale=best_params["speedFactorScale"],
            collect_replay=False,
        )
        for a in ALL_APPROACHES:
            agg_sim_half2[a] += res_h2["crossedByApproach"].get(a, 0)

    mean_sim_half2 = {a: round(agg_sim_half2[a] / len(eval_seeds), 2) for a in ALL_APPROACHES}
    per_app_unseen, overall_unseen_err = _compute_approach_errors(
        obs_half2,
        {k: round(v) for k, v in mean_sim_half2.items()},
        float(half2_sec),
    )

    calib = CalibrationSchema(
        schemaVersion=1,
        seeds=eval_seeds,
        params=best_params,
        perApproach=per_app_unseen,
        overallErrorPct=overall_unseen_err,
    )
    calib_payload = calib.model_dump(by_alias=True)
    calib_path.write_text(json.dumps(calib_payload, indent=2))
    log.info(
        "Saved unseen-half calibration.json (overallErrorPct=%.2f%%) to %s",
        overall_unseen_err,
        calib_path,
    )

    # Export full-clip replay with calibrated parameters
    duration_sec = float(meta.get("durationSec", num_bins * observed.bin_sec))
    full_rou = sim_dir / "full_calibrated.rou.xml"
    generate_routes(
        observed,
        full_rou,
        seed=eval_seeds[0],
        demand_scale=best_params["demandScale"],
        bin_range=(0, num_bins),
        turn_ratios=turn_ratios,
    )
    full_res = run_sumo_simulation(
        routes_path=full_rou,
        duration_sec=duration_sec,
        seed=eval_seeds[0],
        lateral_resolution=best_params["lateralResolution"],
        speed_factor_scale=best_params["speedFactorScale"],
        replay_hz=SUMO_REPLAY_HZ,
        collect_replay=True,
    )
    replay_payload = full_res["replay"].model_dump(by_alias=True)
    replay_path.write_text(json.dumps(replay_payload, indent=2))
    log.info(
        "Saved replay.json (%d vehicles) to %s",
        len(replay_payload["vehicles"]),
        replay_path,
    )
    return calib_payload
