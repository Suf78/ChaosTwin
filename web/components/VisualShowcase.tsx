"use client";

import React, { useState } from "react";
import Image from "next/image";
import { Layers, Cpu, Eye, Sparkles, ExternalLink } from "lucide-react";

export function VisualShowcase() {
  const [selectedAsset, setSelectedAsset] = useState<"arch" | "split" | "banner">("arch");

  const assets = {
    arch: {
      title: "Full-Stack System Architecture Blueprint",
      subtitle: "Computer Vision Tracking -> Eclipse SUMO Sublane Physics -> AI Signal Reasoning",
      src: "/assets/architecture.jpg",
      tags: ["Vision Tracking", "Eclipse SUMO 1.26", "AI Reasoning", "Sublane Model"],
    },
    split: {
      title: "Reality vs. Calibrated Digital Twin",
      subtitle: "Bustling Indian Junction with Vehicle Bounding Boxes vs. Synchronized Cyber-Cyan Twin",
      src: "/assets/reality_vs_twin.jpg",
      tags: ["Heterogeneous Traffic", "Auto Rickshaws", "Sublane Platoons", "Signal Phases"],
    },
    banner: {
      title: "ChaosTwin System Overview",
      subtitle: "Turn a plain traffic video into a digital twin, then let AI find a better signal plan.",
      src: "/assets/hero_banner.jpg",
      tags: ["-45.7% Delay Drop", "Bangalore CBD", "Cyber-Physical Twin", "Autonomous Flow"],
    },
  };

  const current = assets[selectedAsset];

  return (
    <section id="system-architecture" className="bg-bg1 border border-line rounded-lg p-6 space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold font-mono text-text-hi uppercase flex items-center gap-2">
              <Layers className="w-5 h-5 text-twin" /> System Architecture &amp; Visual Blueprint
            </h2>
            <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-agent/20 text-agent border border-agent/30 font-semibold">
              SPECIFICATION COMPLIANT
            </span>
          </div>
          <p className="text-xs text-text-mid mt-1">
            Engineering blueprints and high-fidelity visual representations of the ChaosTwin digital twin pipeline.
          </p>
        </div>

        {/* Switchers */}
        <div className="flex items-center gap-1 bg-bg0 p-1 rounded border border-line">
          <button
            onClick={() => setSelectedAsset("arch")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              selectedAsset === "arch" ? "bg-twin text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Cpu className="w-3.5 h-3.5" /> 1. Architecture Blueprint
          </button>
          <button
            onClick={() => setSelectedAsset("split")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              selectedAsset === "split" ? "bg-reality text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Eye className="w-3.5 h-3.5" /> 2. Reality vs. Twin
          </button>
          <button
            onClick={() => setSelectedAsset("banner")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              selectedAsset === "banner" ? "bg-agent text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" /> 3. Overview Banner
          </button>
        </div>
      </div>

      {/* Main Image Display */}
      <div className="space-y-3">
        <div className="relative rounded-lg overflow-hidden border border-line bg-black shadow-2xl group">
          <img
            src={current.src}
            alt={current.title}
            className="w-full h-auto max-h-[620px] object-contain mx-auto block"
          />
          <div className="absolute top-3 left-3 bg-bg0/85 backdrop-blur px-3 py-1 rounded border border-line text-xs font-mono text-text-hi">
            {current.title}
          </div>
        </div>

        {/* Details & Tags */}
        <div className="flex flex-wrap items-center justify-between gap-3 bg-bg2 p-3 rounded-lg border border-line text-xs font-mono">
          <span className="text-text-mid">{current.subtitle}</span>
          <div className="flex flex-wrap gap-1.5">
            {current.tags.map((tag) => (
              <span key={tag} className="px-2 py-0.5 rounded bg-bg0 border border-line text-text-lo text-[11px]">
                {tag}
              </span>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
