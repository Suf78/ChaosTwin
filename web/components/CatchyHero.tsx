"use client";

import React, { useState } from "react";
import { Play, Zap, ShieldCheck, TrendingDown, Sparkles, Cpu, Activity, Compass, Network, Layers, GitCompare } from "lucide-react";

interface CatchyHeroProps {
  onExploreDemo: () => void;
  onExploreLive: () => void;
  bundle?: any;
}

export function CatchyHero({ onExploreDemo, onExploreLive, bundle }: CatchyHeroProps) {
  const [activeMode, setActiveMode] = useState<"flow" | "physics" | "brain">("flow");

  const plans = bundle?.plans || [];
  const basePlan = plans.find((p: any) => p.source === "baseline") || plans[0];
  const recPlan = plans.find((p: any) => p.id === bundle?.recommendedPlanId) || plans[plans.length - 1];
  const baseDelay = basePlan?.metrics?.meanDelaySec;
  const recDelay = recPlan?.metrics?.meanDelaySec;
  const delayDropPct =
    typeof baseDelay === "number" && typeof recDelay === "number" && baseDelay > 0
      ? (((baseDelay - recDelay) / baseDelay) * 100).toFixed(1)
      : null;

  const calibErr =
    typeof bundle?.calibration?.overallErrorPct === "number"
      ? `${bundle.calibration.overallErrorPct.toFixed(1)}%`
      : "not measured";
  const throughputLabel =
    typeof recPlan?.metrics?.throughputVph === "number"
      ? `${recPlan.metrics.throughputVph.toFixed(0)} Veh/Hr`
      : "not measured";
  const countConf = bundle?.observed?.quality?.countConfidence;
  const countConfLabel =
    typeof countConf === "number" && countConf > 0
      ? `${(countConf * 100).toFixed(1)}%`
      : "not measured";

  // Mode definitions with their corresponding visual assets and metrics from results.json
  const modes = {
    flow: {
      title: "Arterial Trajectories",
      subtitle: "Vision Perception & Flow Tracking",
      imgSrc: "/assets/hero_banner.jpg",
      badgeColor: "border-twin text-twin",
      badgeText: "CYBER-PHYSICAL ARTERIAL CORRIDORS",
      metric1: {
        label: "Wait Delay Reduction",
        value: delayDropPct ? `-${delayDropPct}%` : "not measured",
        sub: typeof recDelay === "number" && typeof baseDelay === "number" ? `${recDelay}s vs ${baseDelay}s` : "SUMO eval",
        icon: TrendingDown,
        color: "text-good",
      },
      metric2: { label: "Unseen Twin Error", value: calibErr, sub: "2nd-half holdout", icon: ShieldCheck, color: "text-twin" },
      metric3: { label: "Signal Planner", value: recPlan?.source === "search" ? "Grid Search" : "Webster / Search", sub: `${plans.length || 0} plans scored`, icon: Sparkles, color: "text-agent" },
      footerText: "Real-time trajectory tracking across 4 approaches using YOLO-World + ByteTrack.",
      stats: `${throughputLabel} • 4 Approaches`,
    },
    physics: {
      title: "Sublane Physics",
      subtitle: "Eclipse SUMO 1.26.0 Sublane Micro-Simulation",
      imgSrc: "/assets/reality_vs_twin.jpg",
      badgeColor: "border-reality text-reality",
      badgeText: "SUMO SUBLANE PHYSICS ENGINE",
      metric1: {
        label: "Lateral Resolution",
        value: bundle?.calibration?.params?.lateralResolution ? `${bundle.calibration.params.lateralResolution}m` : "0.4m",
        sub: "Sublane width",
        icon: Activity,
        color: "text-reality",
      },
      metric2: { label: "Evaluated Throughput", value: throughputLabel, sub: "5 unseen seeds", icon: ShieldCheck, color: "text-twin" },
      metric3: { label: "Count Confidence", value: countConfLabel, sub: "vs ground_truth.csv", icon: Layers, color: "text-good" },
      footerText: "Micro-sublane modeling simulates two-wheeler creeping, auto squeeze, and bus dwell times.",
      stats: "Left-hand drive calibrated • Eclipse SUMO 1.26.0",
    },
    brain: {
      title: "Signal Plan Search",
      subtitle: "Webster Formula + SUMO Grid Search",
      imgSrc: "/assets/architecture.jpg",
      badgeColor: "border-agent text-agent",
      badgeText: "FULL-STACK ARCHITECTURE BLUEPRINT",
      metric1: { label: "Plans Evaluated", value: `${plans.length || 0} Plans`, sub: "3 select / 5 report seeds", icon: Network, color: "text-agent" },
      metric2: { label: "Recommended Cycle", value: recPlan?.cycleSec ? `${recPlan.cycleSec}s` : "not measured", sub: recPlan?.label || "SUMO", icon: Cpu, color: "text-twin" },
      metric3: { label: "API Cost / Clip", value: "$0.00", sub: "Local / Open weights", icon: Sparkles, color: "text-good" },
      footerText: "Evaluates baseline, Webster, and grid-search phase splits in SUMO before asphalt deployment.",
      stats: "YOLO-World + Eclipse SUMO 1.26.0 + Webster/Search",
    },
  };

  const current = modes[activeMode];

  return (
    <section className="relative overflow-hidden pt-8 pb-14 bg-gradient-to-b from-bg1 via-bg0 to-bg0 border-b border-line">
      {/* Background ambient lighting */}
      <div className="absolute top-0 left-1/4 w-96 h-96 bg-twin/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute top-20 right-1/4 w-96 h-96 bg-reality/10 rounded-full blur-3xl pointer-events-none" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 relative z-10 space-y-8">
        {/* Top Badges */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-bg2 border border-line text-twin shadow-sm">
              <span className="w-2 h-2 rounded-full bg-good animate-pulse" />
              Autonomous Traffic Optimization • 2026
            </span>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-bg2 border border-line text-text-mid">
              <Cpu className="w-3.5 h-3.5 text-reality" /> Vision Tracker + AI Reasoning + SUMO
            </span>
          </div>

          <div className="text-xs font-mono text-text-lo hidden sm:flex items-center gap-2">
            <span>Bangalore Arterial Corridors</span>
            <span>•</span>
            <span className="text-good font-semibold">Sublane Physics Calibrated</span>
          </div>
        </div>

        {/* Catchy Headline */}
        <div className="text-center max-w-4xl mx-auto space-y-4">
          <h1 className="text-4xl sm:text-6xl font-black tracking-tight text-text-hi leading-[1.1]">
            Turn Messy Traffic Video into a{" "}
            <span className="bg-gradient-to-r from-twin via-agent to-reality bg-clip-text text-transparent">
              Digital Twin &amp; AI Signal Plan
            </span>
          </h1>
          <p className="text-base sm:text-lg text-text-mid max-w-2xl mx-auto font-normal leading-relaxed">
            Indian junctions mix autos, bikes, buses, and cars with zero lane discipline.
            ChaosTwin watches plain surveillance video, builds a calibrated sublane digital twin, and scores signal plans in Eclipse SUMO before touching asphalt.
          </p>

          {/* Action CTAs */}
          <div className="pt-2 flex flex-wrap items-center justify-center gap-3">
            <button
              onClick={onExploreDemo}
              className="px-6 py-3 rounded-lg bg-twin text-bg0 font-bold text-sm hover:opacity-90 transition shadow-xl shadow-twin/20 flex items-center gap-2"
            >
              <Play className="w-4 h-4 fill-bg0" /> Explore Interactive Demo
            </button>
            <button
              onClick={onExploreLive}
              className="px-5 py-3 rounded-lg bg-bg2 border border-line text-text-hi hover:border-agent transition text-sm font-medium flex items-center gap-2"
            >
              <Zap className="w-4 h-4 text-agent" /> Watch Live AI Streaming
            </button>
            <a
              href="#system-architecture"
              className="px-4 py-3 rounded-lg text-text-mid hover:text-text-hi transition text-xs font-mono"
            >
              View System Blueprint &rarr;
            </a>
          </div>
        </div>

        {/* HERO INTERACTIVE SHOWCASE BANNER */}
        <div className="relative rounded-xl border border-line overflow-hidden bg-black shadow-2xl max-w-5xl mx-auto">
          {/* Main Hero Graphic that changes when switching modes */}
          <div className="relative w-full h-[360px] sm:h-[480px] md:h-[520px] overflow-hidden bg-bg0">
            <img
              key={current.imgSrc}
              src={current.imgSrc}
              alt={current.title}
              className="w-full h-full object-cover filter brightness-105 contrast-110 transition-opacity duration-300"
            />

            {/* Glowing HUD Scanline Grid Overlay */}
            <div className="absolute inset-0 bg-gradient-to-t from-bg0 via-transparent to-transparent opacity-80 pointer-events-none" />

            {/* Top Interactive Mode Toggles */}
            <div className="absolute top-4 left-4 right-4 flex flex-wrap items-center justify-between gap-3 pointer-events-auto">
              <div className="flex items-center gap-1.5 bg-bg0/90 backdrop-blur p-1 rounded-lg border border-line shadow-xl">
                <button
                  onClick={() => setActiveMode("flow")}
                  className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
                    activeMode === "flow" ? "bg-twin text-bg0 font-bold shadow-md" : "text-text-mid hover:text-text-hi"
                  }`}
                >
                  <Compass className="w-3.5 h-3.5" /> Arterial Trajectories
                </button>
                <button
                  onClick={() => setActiveMode("physics")}
                  className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
                    activeMode === "physics" ? "bg-reality text-bg0 font-bold shadow-md" : "text-text-mid hover:text-text-hi"
                  }`}
                >
                  <Activity className="w-3.5 h-3.5" /> Sublane Physics
                </button>
                <button
                  onClick={() => setActiveMode("brain")}
                  className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
                    activeMode === "brain" ? "bg-agent text-bg0 font-bold shadow-md" : "text-text-mid hover:text-text-hi"
                  }`}
                >
                  <Network className="w-3.5 h-3.5" /> AI Signal Reasoning
                </button>
              </div>

              <div className={`bg-bg0/90 backdrop-blur px-3 py-1 rounded-lg border font-mono text-xs hidden sm:flex items-center gap-2 shadow-xl ${current.badgeColor}`}>
                <span className="w-2 h-2 rounded-full bg-current animate-pulse" />
                <span>{current.badgeText}</span>
              </div>
            </div>

            {/* Dynamic Telemetry Overlay based on Active Mode */}
            <div className="absolute bottom-4 left-4 right-4 flex flex-wrap items-center justify-between gap-3 pointer-events-auto">
              {/* Telemetry Card 1 */}
              <div className="bg-bg0/95 backdrop-blur border border-line rounded-lg p-3 font-mono text-xs flex items-center gap-3 shadow-2xl">
                <div className="w-9 h-9 rounded bg-bg2 border border-line flex items-center justify-center font-bold">
                  <current.metric1.icon className={`w-5 h-5 ${current.metric1.color}`} />
                </div>
                <div>
                  <div className="text-[10px] text-text-lo uppercase">{current.metric1.label}</div>
                  <div className={`text-base font-black ${current.metric1.color}`}>{current.metric1.value} <span className="text-xs font-normal text-text-lo">({current.metric1.sub})</span></div>
                </div>
              </div>

              {/* Telemetry Card 2 */}
              <div className="bg-bg0/95 backdrop-blur border border-line rounded-lg p-3 font-mono text-xs flex items-center gap-3 shadow-2xl hidden sm:flex">
                <div className="w-9 h-9 rounded bg-bg2 border border-line flex items-center justify-center font-bold">
                  <current.metric2.icon className={`w-5 h-5 ${current.metric2.color}`} />
                </div>
                <div>
                  <div className="text-[10px] text-text-lo uppercase">{current.metric2.label}</div>
                  <div className={`text-base font-black ${current.metric2.color}`}>{current.metric2.value} <span className="text-xs font-normal text-text-lo">({current.metric2.sub})</span></div>
                </div>
              </div>

              {/* Telemetry Card 3 */}
              <div className="bg-bg0/95 backdrop-blur border border-line rounded-lg p-3 font-mono text-xs flex items-center gap-3 shadow-2xl hidden md:flex">
                <div className="w-9 h-9 rounded bg-bg2 border border-line flex items-center justify-center font-bold">
                  <current.metric3.icon className={`w-5 h-5 ${current.metric3.color}`} />
                </div>
                <div>
                  <div className="text-[10px] text-text-lo uppercase">{current.metric3.label}</div>
                  <div className={`text-base font-black ${current.metric3.color}`}>{current.metric3.value} <span className="text-xs font-normal text-text-lo">({current.metric3.sub})</span></div>
                </div>
              </div>
            </div>
          </div>

          {/* Interactive Mode Description Footer */}
          <div className="bg-bg2/95 border-t border-line px-4 py-3 flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
            <div className="flex items-center gap-2">
              <span className="text-text-lo uppercase text-[10px]">Active HUD Mode:</span>
              <span className="text-text-hi font-bold">
                {current.footerText}
              </span>
            </div>

            <div className="flex items-center gap-2 text-text-lo text-[11px]">
              <span>{current.stats}</span>
            </div>
          </div>
        </div>

        {/* 3 Value Pillars */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-5xl mx-auto pt-2">
          <div className="p-4 rounded-lg bg-bg1 border border-line space-y-1">
            <div className="text-xs font-mono text-reality font-bold flex items-center gap-1.5">
              <span>01</span> • Plain Video Ingest
            </div>
            <p className="text-xs text-text-mid">
              Uses standard 720p/1080p CCTV or drone video footage. Eliminates expensive inductive loop sensors and radar hardware.
            </p>
          </div>

          <div className="p-4 rounded-lg bg-bg1 border border-line space-y-1">
            <div className="text-xs font-mono text-twin font-bold flex items-center gap-1.5">
              <span>02</span> • Micro-Sublane Physics
            </div>
            <p className="text-xs text-text-mid">
              Simulates two-wheeler stop-line creeping, auto-rickshaw lateral squeeze, and bus dwell saturation in Eclipse SUMO 1.26.
            </p>
          </div>

          <div className="p-4 rounded-lg bg-bg1 border border-line space-y-1">
            <div className="text-xs font-mono text-agent font-bold flex items-center gap-1.5">
              <span>03</span> • AI Signal Optimization
            </div>
            <p className="text-xs text-text-mid">
              Neural signal optimizer proposes asymmetric phase allocations, simulated in the digital twin and deployed via NTCIP/JSON APIs.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
