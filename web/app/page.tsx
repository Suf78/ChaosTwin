"use client";

import React, { useEffect, useState } from "react";
import { CatchyHero } from "@/components/CatchyHero";
import { PlayerView } from "@/components/PlayerView";
import { PlanComparison } from "@/components/PlanComparison";
import { CalibrationAccuracy } from "@/components/CalibrationAccuracy";
import { TrafficDatasetSection } from "@/components/TrafficDatasetSection";
import { LiveCockpit } from "@/components/LiveCockpit";
import { VisualShowcase } from "@/components/VisualShowcase";
import { Layers, Activity, Sparkles, Video, Database, Terminal } from "lucide-react";

export default function HomePage() {
  const [clips, setClips] = useState<any[]>([]);
  const [selectedClipHash, setSelectedClipHash] = useState<string>("3c5fa24c4f400406c2f84a4908b2294c9fcdcd7df360de283bd1ddb2d025d844");
  const [bundle, setBundle] = useState<any | null>(null);
  const [selectedPlanId, setSelectedPlanId] = useState<string>("ai-spark-opt");
  const [loading, setLoading] = useState<boolean>(true);

  // Load clips manifest
  useEffect(() => {
    fetch("/data/clips.json")
      .then((res) => res.json())
      .then((data) => {
        setClips(data);
        if (data.length > 0 && !selectedClipHash) {
          setSelectedClipHash(data[0].hash);
        }
      })
      .catch((err) => console.error("Failed to load clips manifest:", err));
  }, []);

  // Load results bundle for selected clip
  useEffect(() => {
    if (!selectedClipHash) return;
    setLoading(true);
    fetch(`/data/${selectedClipHash}/results.json`)
      .then((res) => res.json())
      .then((data) => {
        setBundle(data);
        if (data.recommendedPlanId) {
          setSelectedPlanId(data.recommendedPlanId);
        }
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load bundle:", err);
        setLoading(false);
      });
  }, [selectedClipHash]);

  const scrollToDemo = () => {
    const el = document.getElementById("workspace");
    if (el) el.scrollIntoView({ behavior: "smooth" });
  };

  const scrollToLive = () => {
    const el = document.getElementById("live-cockpit");
    if (el) el.scrollIntoView({ behavior: "smooth" });
  };

  const currentClip = clips.find((c) => c.hash === selectedClipHash);
  const selectedPlan = bundle?.plans?.find((p: any) => p.id === selectedPlanId) || bundle?.plans?.[0];

  return (
    <div className="min-h-screen bg-bg0 text-text-hi flex flex-col">
      {/* Top Navbar */}
      <header className="border-b border-line bg-bg1/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-7 h-7 rounded bg-twin/20 border border-twin/50 flex items-center justify-center font-bold text-twin text-sm">
              CT
            </div>
            <div className="font-bold text-base tracking-tight">
              Chaos<span className="text-twin">Twin</span>
            </div>
            <span className="hidden sm:inline-block px-2 py-0.5 rounded text-[11px] font-mono bg-bg2 border border-line text-text-lo">
              v1.0 • Traffic Digital Twin
            </span>
          </div>

          <div className="flex items-center gap-3 text-xs font-mono">
            <button
              onClick={scrollToLive}
              className="px-3 py-1.5 rounded bg-agent/20 border border-agent/40 text-agent hover:bg-agent/30 transition flex items-center gap-1.5 font-bold"
            >
              <Terminal className="w-3.5 h-3.5" /> Live Pipeline Cockpit
            </button>
            <button
              onClick={scrollToDemo}
              className="px-3 py-1.5 rounded bg-bg2 border border-line hover:border-twin transition text-text-hi flex items-center gap-1.5"
            >
              <Video className="w-3.5 h-3.5 text-reality" /> Sample Explorer
            </button>
            <a
              href="#dataset-section"
              className="hidden md:flex items-center gap-1.5 text-text-mid hover:text-text-hi transition"
            >
              <Database className="w-3.5 h-3.5 text-twin" /> GitHub Dataset
            </a>
          </div>
        </div>
      </header>

      {/* Catchy Modern Hero Section */}
      <CatchyHero onExploreDemo={scrollToDemo} onExploreLive={scrollToLive} bundle={bundle} />

      {/* Main Workspace */}
      <main id="workspace" className="max-w-7xl mx-auto px-4 sm:px-6 py-10 flex-1 w-full space-y-8">
        {/* Clip Selection Bar */}
        <div className="bg-bg1 border border-line rounded-lg p-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-text-lo uppercase">Select Sample Junction:</span>
            <div className="flex flex-wrap gap-2">
              {clips.map((c) => (
                <button
                  key={c.hash}
                  onClick={() => setSelectedClipHash(c.hash)}
                  className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-2 border ${
                    selectedClipHash === c.hash
                      ? "bg-bg3 border-twin text-twin font-semibold shadow-sm"
                      : "bg-bg2 border-line text-text-mid hover:text-text-hi"
                  }`}
                >
                  <Video className="w-3.5 h-3.5" />
                  <span>{c.title}</span>
                  <span className="text-[10px] text-text-lo">({c.durationSec}s)</span>
                </button>
              ))}
            </div>
          </div>

          <div className="text-xs font-mono text-text-lo">
            Location: <span className="text-text-mid">{bundle?.clip?.location || currentClip?.location || "Bangalore, India"}</span>
          </div>
        </div>

        {loading ? (
          <div className="h-64 flex items-center justify-center font-mono text-sm text-text-mid">
            Loading digital twin bundle...
          </div>
        ) : bundle ? (
          <div className="space-y-8">
            {/* Synchronized Player (Reality vs Twin) */}
            <PlayerView
              clipHash={selectedClipHash}
              bundle={bundle}
              selectedPlan={selectedPlan}
            />

            {/* Signal Optimization & Metrics */}
            <PlanComparison
              bundle={bundle}
              selectedPlanId={selectedPlanId}
              onSelectPlan={setSelectedPlanId}
            />

            {/* Calibration & Accuracy Report */}
            <CalibrationAccuracy bundle={bundle} />

            {/* LIVE ACTION COCKPIT: Vision Tracking + AI Reasoning + SUMO Simulation */}
            <LiveCockpit />

            {/* System Blueprint & Visual Showcase */}
            <VisualShowcase />

            {/* Traffic Dataset Section */}
            <TrafficDatasetSection />
          </div>
        ) : (
          <div className="h-64 flex items-center justify-center font-mono text-sm text-alert">
            Failed to load results bundle. Check web/public/data/.
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-line bg-bg1 py-6 mt-12 text-center text-xs font-mono text-text-lo">
        <div className="max-w-7xl mx-auto px-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            ChaosTwin — Cyber-Physical Traffic Digital Twin (Indie Track)
          </div>
          <div className="flex items-center gap-4 text-text-mid">
            <span>Vision Perception</span>
            <span>•</span>
            <span>AI Signal Reasoning</span>
            <span>•</span>
            <span>Eclipse SUMO 1.26 Sublane</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
