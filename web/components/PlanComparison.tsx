"use client";

import React from "react";
import { Sparkles, Clock, Users, ArrowUpRight, ArrowDownRight, CheckCircle2, AlertTriangle, ShieldCheck } from "lucide-react";

interface PlanComparisonProps {
  bundle: any;
  selectedPlanId: string;
  onSelectPlan: (planId: string) => void;
}

export function PlanComparison({ bundle, selectedPlanId, onSelectPlan }: PlanComparisonProps) {
  const plans = bundle?.plans || [];
  const selectedPlan = plans.find((p: any) => p.id === selectedPlanId) || plans[0];
  const baselinePlan = plans.find((p: any) => p.source === "baseline") || plans[0];
  const explanation = bundle?.explanation || {};
  const calibration = bundle?.calibration || {};
  const perApproachCalib = calibration?.perApproach || [];

  // Compute deltas against baseline
  const delayDelta = baselinePlan
    ? ((selectedPlan.metrics.meanDelaySec - baselinePlan.metrics.meanDelaySec) / baselinePlan.metrics.meanDelaySec) * 100
    : 0;

  const queueDelta = baselinePlan
    ? ((selectedPlan.metrics.meanQueue - baselinePlan.metrics.meanQueue) / baselinePlan.metrics.meanQueue) * 100
    : 0;

  const throughputDelta = baselinePlan
    ? ((selectedPlan.metrics.throughputVph - baselinePlan.metrics.throughputVph) / baselinePlan.metrics.throughputVph) * 100
    : 0;

  return (
    <div className="space-y-6">
      {/* Plan Selector Buttons */}
      <div className="bg-bg1 border border-line rounded-lg p-4">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-semibold tracking-wider text-text-hi uppercase font-mono flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-agent" /> Signal Timing Optimization
          </h2>
          <span className="text-xs font-mono text-text-lo">Cycle: {selectedPlan?.cycleSec}s</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {plans.map((p: any) => {
            const isSelected = p.id === selectedPlanId;
            const isRecommended = p.id === bundle?.recommendedPlanId;
            return (
              <button
                key={p.id}
                onClick={() => onSelectPlan(p.id)}
                className={`p-3 rounded-lg border text-left transition relative flex flex-col justify-between ${
                  isSelected
                    ? "bg-bg3 border-twin shadow-lg shadow-twin/10"
                    : "bg-bg2/60 border-line hover:border-text-mid"
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs font-mono font-medium text-text-hi">
                      {p.label}
                    </span>
                    {isRecommended && (
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-agent/20 text-agent border border-agent/30 font-semibold">
                        RECOMMENDED
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-text-lo font-mono">
                    Cycle: {p.cycleSec}s | Source: {p.source === "search" ? "GRID SEARCH" : p.source.toUpperCase()}
                  </div>
                </div>

                <div className="mt-3 pt-2 border-t border-line/60 flex items-center justify-between text-xs font-mono">
                  <span className="text-text-mid">Avg Delay:</span>
                  <span className={`font-bold ${isRecommended ? "text-good" : "text-text-hi"}`}>
                    {p.metrics.meanDelaySec}s
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Metric 1: Mean Delay */}
        <div className="bg-bg1 border border-line rounded-lg p-4">
          <div className="text-xs font-mono text-text-lo mb-1 flex items-center justify-between">
            <span>AVG WAIT DELAY</span>
            <Clock className="w-3.5 h-3.5" />
          </div>
          <div className="text-2xl font-bold font-mono text-text-hi">
            {selectedPlan?.metrics?.meanDelaySec} <span className="text-xs font-normal text-text-mid">sec/veh</span>
          </div>
          <div className="mt-2 text-xs font-mono flex items-center gap-1">
            {delayDelta < 0 ? (
              <span className="text-good font-semibold flex items-center">
                <ArrowDownRight className="w-3.5 h-3.5" /> {Math.abs(delayDelta).toFixed(1)}% delay
              </span>
            ) : delayDelta > 0 ? (
              <span className="text-alert font-semibold flex items-center">
                <ArrowUpRight className="w-3.5 h-3.5" /> +{delayDelta.toFixed(1)}%
              </span>
            ) : (
              <span className="text-text-lo">Baseline Reference</span>
            )}
          </div>
        </div>

        {/* Metric 2: P95 Delay */}
        <div className="bg-bg1 border border-line rounded-lg p-4">
          <div className="text-xs font-mono text-text-lo mb-1 flex items-center justify-between">
            <span>95TH PERCENTILE DELAY</span>
            <Clock className="w-3.5 h-3.5" />
          </div>
          <div className="text-2xl font-bold font-mono text-text-hi">
            {selectedPlan?.metrics?.p95DelaySec} <span className="text-xs font-normal text-text-mid">sec</span>
          </div>
          <div className="mt-2 text-xs font-mono text-text-lo">
            Worst-case queue clearance
          </div>
        </div>

        {/* Metric 3: Queue Length */}
        <div className="bg-bg1 border border-line rounded-lg p-4">
          <div className="text-xs font-mono text-text-lo mb-1 flex items-center justify-between">
            <span>MEAN QUEUE LENGTH</span>
            <Users className="w-3.5 h-3.5" />
          </div>
          <div className="text-2xl font-bold font-mono text-text-hi">
            {selectedPlan?.metrics?.meanQueue} <span className="text-xs font-normal text-text-mid">veh/app</span>
          </div>
          <div className="mt-2 text-xs font-mono flex items-center gap-1">
            {queueDelta < 0 ? (
              <span className="text-good font-semibold flex items-center">
                <ArrowDownRight className="w-3.5 h-3.5" /> {Math.abs(queueDelta).toFixed(1)}% queue
              </span>
            ) : (
              <span className="text-text-lo">Current approach load</span>
            )}
          </div>
        </div>

        {/* Metric 4: Throughput */}
        <div className="bg-bg1 border border-line rounded-lg p-4">
          <div className="text-xs font-mono text-text-lo mb-1 flex items-center justify-between">
            <span>THROUGHPUT</span>
            <ArrowUpRight className="w-3.5 h-3.5 text-good" />
          </div>
          <div className="text-2xl font-bold font-mono text-text-hi">
            {selectedPlan?.metrics?.throughputVph} <span className="text-xs font-normal text-text-mid">VPH</span>
          </div>
          <div className="mt-2 text-xs font-mono text-good flex items-center gap-1 font-semibold">
            {throughputDelta > 0 ? `+${throughputDelta.toFixed(1)}% capacity` : "Baseline flow"}
          </div>
        </div>
      </div>

      {/* Phase Timing Allocation Visualizer */}
      <div className="bg-bg1 border border-line rounded-lg p-4">
        <h3 className="text-xs font-mono font-semibold text-text-hi uppercase tracking-wider mb-3">
          Phase Split Allocations (Cycle: {selectedPlan?.cycleSec}s)
        </h3>
        <div className="space-y-2">
          {selectedPlan?.phases?.map((ph: any) => {
            const pct = Math.round((ph.greenSec / selectedPlan.cycleSec) * 100);
            return (
              <div key={ph.approach} className="flex items-center gap-3 text-xs font-mono">
                <span className="w-24 capitalize text-text-mid">{ph.approach}:</span>
                <div className="flex-1 bg-bg0 h-4 rounded overflow-hidden flex border border-line">
                  <div
                    className="bg-twin h-full transition-all duration-300"
                    style={{ width: `${pct}%` }}
                  />
                </div>
                <span className="w-16 text-right font-bold text-text-hi">{ph.greenSec}s ({pct}%)</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Signal Plan Search Explanation & Engineering Checklist */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 bg-bg1 border border-line rounded-lg p-5">
          <div className="flex items-center gap-2 mb-3">
            <Sparkles className="w-4 h-4 text-agent" />
            <h3 className="text-sm font-semibold font-mono text-text-hi uppercase">
              Signal Plan Search
            </h3>
          </div>
          <p className="text-sm text-text-mid leading-relaxed">
            {explanation.text}
          </p>

          <div className="mt-4 pt-4 border-t border-line/60">
            <h4 className="text-xs font-mono text-text-lo uppercase mb-2 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-reality" /> Field Deployment Cautions
            </h4>
            <ul className="space-y-1.5">
              {explanation.cautions?.map((caution: string, idx: number) => (
                <li key={idx} className="text-xs text-text-mid flex items-start gap-2">
                  <span className="text-reality">•</span>
                  <span>{caution}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Digital Twin Calibration Report */}
        <div className="lg:col-span-5 bg-bg1 border border-line rounded-lg p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold font-mono text-text-hi uppercase flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-good" /> Twin Calibration Error
              </h3>
              <span className="px-2 py-0.5 rounded text-xs font-mono bg-good/10 text-good border border-good/30 font-bold">
                {calibration.overallErrorPct}% Error
              </span>
            </div>
            <p className="text-xs text-text-lo mb-3">
              Measured vs simulated VPH per approach on the unseen second half. Note: the SUMO twin uses --lefthand (Indian left-hand traffic), whereas Coldwater, Michigan drives on the right, so these figures are a smoke test only.
            </p>

            <div className="space-y-2">
              {perApproachCalib.map((app: any) => (
                <div key={app.approach} className="p-2 rounded bg-bg2 border border-line text-xs font-mono flex items-center justify-between">
                  <span className="capitalize text-text-hi font-medium">{app.approach}:</span>
                  <div className="flex items-center gap-3">
                    <span className="text-text-lo">Obs: {app.observedVph}</span>
                    <span className="text-twin">Sim: {app.simulatedVph}</span>
                    <span className="text-good font-bold">{app.errorPct}% err</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-line/60 text-[11px] font-mono text-text-lo flex justify-between">
            <span>
              Count Confidence:{" "}
              {typeof bundle?.observed?.quality?.countConfidence === "number" &&
              bundle.observed.quality.countConfidence > 0
                ? `${(bundle.observed.quality.countConfidence * 100).toFixed(1)}%`
                : "not measured"}
            </span>
            <span>
              Saturated Frames:{" "}
              {typeof bundle?.observed?.quality?.saturatedFramePct === "number"
                ? `${bundle.observed.quality.saturatedFramePct.toFixed(1)}%`
                : "not measured"}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
