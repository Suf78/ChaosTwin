"use client";

import React from "react";
import { ShieldCheck, Activity, Cpu, AlertCircle } from "lucide-react";

interface CalibrationAccuracyProps {
  bundle: any;
}

export function CalibrationAccuracy({ bundle }: CalibrationAccuracyProps) {
  const calib = bundle?.calibration || {};
  const perApproach = calib?.perApproach || [];
  const quality = bundle?.observed?.quality || {};
  const provenance = bundle?.provenance || {};
  const models = provenance?.models || {};

  const countConf = quality?.countConfidence;
  const countConfLabel =
    typeof countConf === "number" && countConf > 0
      ? `${(countConf * 100).toFixed(1)}%`
      : "not measured";

  return (
    <section
      id="calibration-accuracy"
      className="bg-bg1 border border-line rounded-lg p-6 space-y-6"
    >
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-base font-bold font-mono text-text-hi uppercase flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-twin" /> Calibration &amp; Accuracy Report
          </h2>
          <p className="text-xs text-text-mid mt-1">
            SUMO parameters calibrated on the first half of the clip and evaluated on the unseen second half across seeds{" "}
            <span className="font-mono text-text-hi">
              [{Array.isArray(calib?.seeds) ? calib.seeds.join(", ") : "not measured"}]
            </span>
            . The SUMO network is built with <code className="text-text-hi">--lefthand</code> for Indian left-hand traffic, whereas Michigan drives on the right, so the Coldwater delay figures are a smoke test and do not represent that junction.
          </p>
        </div>

        <div className="px-3 py-1.5 rounded bg-bg2 border border-line font-mono text-xs">
          Unseen Overall Error:{" "}
          <span className="text-twin font-bold">
            {typeof calib?.overallErrorPct === "number"
              ? `${calib.overallErrorPct.toFixed(2)}%`
              : "not measured"}
          </span>
        </div>
      </div>

      {/* Per-Approach Table */}
      <div className="overflow-x-auto border border-line rounded-lg">
        <table className="w-full text-left font-mono text-xs">
          <thead className="bg-bg2 text-text-lo uppercase border-b border-line">
            <tr>
              <th className="px-4 py-2.5">Approach</th>
              <th className="px-4 py-2.5 text-right">Observed (vph)</th>
              <th className="px-4 py-2.5 text-right">Simulated (vph)</th>
              <th className="px-4 py-2.5 text-right">Error (%)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line/60">
            {perApproach.map((row: any) => (
              <tr key={row.approach} className="hover:bg-bg2/40">
                <td className="px-4 py-2.5 capitalize text-text-hi font-semibold">
                  {row.approach}
                </td>
                <td className="px-4 py-2.5 text-right text-text-mid">
                  {typeof row.observedVph === "number" ? row.observedVph.toFixed(1) : "not measured"}
                </td>
                <td className="px-4 py-2.5 text-right text-twin">
                  {typeof row.simulatedVph === "number" ? row.simulatedVph.toFixed(1) : "not measured"}
                </td>
                <td className="px-4 py-2.5 text-right font-bold text-good">
                  {typeof row.errorPct === "number" ? `${row.errorPct.toFixed(2)}%` : "not measured"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Quality & Provenance Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 font-mono text-xs">
        <div className="bg-bg2/60 border border-line rounded-lg p-4 space-y-2">
          <div className="text-text-lo uppercase flex items-center gap-1.5">
            <Activity className="w-3.5 h-3.5 text-reality" /> Perception Quality
          </div>
          <div className="flex justify-between">
            <span className="text-text-mid">Count Confidence:</span>
            <span className={countConf > 0 ? "text-good font-bold" : "text-reality font-bold"}>
              {countConfLabel}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-text-mid">ID Break Rate:</span>
            <span className="text-text-hi">
              {typeof quality?.idBreakEstimate === "number"
                ? `${quality.idBreakEstimate.toFixed(1)}%`
                : "not measured"}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-text-mid">Saturated Frames:</span>
            <span className="text-text-hi">
              {typeof quality?.saturatedFramePct === "number"
                ? `${quality.saturatedFramePct.toFixed(1)}%`
                : "not measured"}
            </span>
          </div>
        </div>

        <div className="bg-bg2/60 border border-line rounded-lg p-4 space-y-2">
          <div className="text-text-lo uppercase flex items-center gap-1.5">
            <AlertCircle className="w-3.5 h-3.5 text-twin" /> Calibrated Twin Params
          </div>
          {Object.entries(calib?.params || {}).map(([k, v]) => (
            <div key={k} className="flex justify-between">
              <span className="text-text-mid">{k}:</span>
              <span className="text-text-hi font-semibold">{String(v)}</span>
            </div>
          ))}
        </div>

        <div className="bg-bg2/60 border border-line rounded-lg p-4 space-y-2">
          <div className="text-text-lo uppercase flex items-center gap-1.5">
            <Cpu className="w-3.5 h-3.5 text-agent" /> Provenance
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-text-mid">Perception:</span>
            <span className="text-text-hi text-right">{models.perception || "not recorded"}</span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-text-mid">Planner:</span>
            <span className="text-text-hi text-right">{models.reasoning || "not recorded"}</span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-text-mid">Simulation:</span>
            <span className="text-text-hi text-right">{models.simulation || "not recorded"}</span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-text-mid">API Cost:</span>
            <span className="text-good font-bold">
              ${typeof provenance.costUsd === "number" ? provenance.costUsd.toFixed(2) : "0.00"}
            </span>
          </div>
        </div>
      </div>
    </section>
  );
}
