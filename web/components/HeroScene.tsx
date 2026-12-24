"use client";

import React, { useEffect, useRef, useState } from "react";
import { ArrowDown, Cpu, Sparkles, Activity } from "lucide-react";

export function HeroScene({ onExploreDemo }: { onExploreDemo: () => void }) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [sliderVal, setSliderVal] = useState<number>(0.5);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animId: number;
    let width = (canvas.width = canvas.parentElement?.clientWidth || 1000);
    let height = (canvas.height = canvas.parentElement?.clientHeight || 450);

    const onResize = () => {
      if (!canvas.parentElement) return;
      width = canvas.width = canvas.parentElement.clientWidth;
      height = canvas.height = canvas.parentElement.clientHeight;
    };
    window.addEventListener("resize", onResize);

    // Particle nodes representing vehicles
    interface Particle {
      x: number;
      y: number;
      vx: number;
      vy: number;
      type: "car" | "bike" | "auto" | "bus";
      chaosAngle: number;
      laneY: number;
    }

    const count = 75;
    const particles: Particle[] = [];
    const types: Particle["type"][] = ["car", "bike", "auto", "bus"];

    for (let i = 0; i < count; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() * 1.5 + 1.0) * (Math.random() > 0.5 ? 1 : 1),
        vy: (Math.random() - 0.5) * 1.5,
        type: types[i % types.length],
        chaosAngle: Math.random() * Math.PI * 2,
        laneY: (height * 0.25) + ((i % 4) * (height * 0.16)),
      });
    }

    let frame = 0;
    const render = () => {
      frame++;
      ctx.fillStyle = "#0A0D12";
      ctx.fillRect(0, 0, width, height);

      // Split divider
      const splitX = width * sliderVal;

      // Draw junction road guidelines
      ctx.strokeStyle = "#171E29";
      ctx.lineWidth = 1;
      for (let l = 1; l <= 4; l++) {
        const ly = height * 0.25 + (l - 1) * (height * 0.16);
        ctx.beginPath();
        ctx.moveTo(0, ly);
        ctx.lineTo(width, ly);
        ctx.stroke();
      }

      // Draw particles
      particles.forEach((p) => {
        // In reality (left side): chaotic meandering
        // In twin (right side): structured lane flow
        const isTwin = p.x > splitX;
        if (!isTwin) {
          // Chaotic motion
          p.chaosAngle += (Math.random() - 0.5) * 0.2;
          p.x += Math.cos(p.chaosAngle) * 2.0 + 1.2;
          p.y += Math.sin(p.chaosAngle) * 1.8;
          if (p.y < 30) p.y = 30;
          if (p.y > height - 30) p.y = height - 30;
        } else {
          // Structured digital twin motion
          p.x += 3.2;
          p.y += (p.laneY - p.y) * 0.08;
        }

        if (p.x > width + 20) {
          p.x = -20;
          p.y = Math.random() * height;
        }

        // Color coding: Reality = Warm Amber, Twin = Cool Cyan
        ctx.save();
        if (p.x <= splitX) {
          ctx.fillStyle = "#FFA73B";
          ctx.shadowColor = "rgba(255, 167, 59, 0.4)";
        } else {
          ctx.fillStyle = "#35D6E6";
          ctx.shadowColor = "rgba(53, 214, 230, 0.5)";
        }
        ctx.shadowBlur = 6;

        const size = p.type === "bus" ? 10 : p.type === "car" ? 7 : 5;
        ctx.fillRect(p.x - size / 2, p.y - size / 2, size, size);

        // Sublane trace line
        if (p.x > splitX) {
          ctx.strokeStyle = "rgba(53, 214, 230, 0.15)";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(p.x - 18, p.y);
          ctx.lineTo(p.x, p.y);
          ctx.stroke();
        }
        ctx.restore();
      });

      // Split dividing line
      ctx.strokeStyle = "#35D6E6";
      ctx.lineWidth = 2;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(splitX, 0);
      ctx.lineTo(splitX, height);
      ctx.stroke();
      ctx.setLineDash([]);

      // Labels on canvas
      ctx.font = "11px monospace";
      ctx.fillStyle = "#FFA73B";
      ctx.fillText("REALITY (UNSTRUCTURED AMBER)", 20, 28);

      ctx.fillStyle = "#35D6E6";
      const rightLabel = "DIGITAL TWIN (CALIBRATED CYAN)";
      ctx.fillText(rightLabel, width - ctx.measureText(rightLabel).width - 20, 28);

      animId = requestAnimationFrame(render);
    };

    render();

    return () => {
      window.removeEventListener("resize", onResize);
      cancelAnimationFrame(animId);
    };
  }, [sliderVal]);

  return (
    <section className="relative border-b border-line overflow-hidden pt-8 pb-12 bg-gradient-to-b from-bg1 via-bg0 to-bg0">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        {/* Top Badges */}
        <div className="flex flex-wrap items-center gap-2 mb-4">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-twin">
            <Cpu className="w-3.5 h-3.5" /> Meta SAM 3.1 + Muse Spark
          </span>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-reality">
            <Activity className="w-3.5 h-3.5" /> Eclipse SUMO Sublane Sim
          </span>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-agent">
            <Sparkles className="w-3.5 h-3.5" /> AI Traffic Signal Optimizer
          </span>
        </div>

        {/* Title & Tagline */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7">
            <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-text-hi leading-tight">
              Chaos<span className="text-twin">Twin</span>
            </h1>
            <p className="mt-3 text-lg text-text-mid max-w-2xl font-normal leading-relaxed">
              Watch a plain traffic video of a messy Indian junction turn into a high-fidelity digital twin.
              Let AI simulate and score signal plans before touching a real intersection.
            </p>

            <div className="mt-6 flex flex-wrap items-center gap-3">
              <button
                onClick={onExploreDemo}
                className="px-5 py-2.5 rounded bg-twin text-bg0 font-medium text-sm hover:opacity-90 transition shadow-lg shadow-twin/10 flex items-center gap-2"
              >
                Try Interactive Demo <ArrowDown className="w-4 h-4" />
              </button>
              <a
                href="#dataset-section"
                className="px-4 py-2.5 rounded bg-bg2 border border-line text-text-hi text-sm font-medium hover:border-text-mid transition"
              >
                Inspect Traffic Dataset
              </a>
            </div>
          </div>

          <div className="lg:col-span-5 bg-bg1 border border-line rounded-lg p-4 font-mono text-xs text-text-mid space-y-2">
            <div className="flex justify-between border-b border-line/60 pb-2 text-text-hi font-semibold">
              <span>PIPELINE TELEMETRY</span>
              <span className="text-good">LIVE VALIDATED</span>
            </div>
            <div className="flex justify-between">
              <span>Perception Engine:</span>
              <span className="text-text-hi">Meta SAM 3.1 (streaming)</span>
            </div>
            <div className="flex justify-between">
              <span>Reasoning Core:</span>
              <span className="text-agent">Muse Spark 1.3</span>
            </div>
            <div className="flex justify-between">
              <span>Twin Calibration:</span>
              <span className="text-twin">libsumo Sublane Model</span>
            </div>
            <div className="flex justify-between">
              <span>Avg Delay Reduction:</span>
              <span className="text-good font-bold">-45.7% (26.4s vs 48.6s)</span>
            </div>
          </div>
        </div>

        {/* Hero Interactive Canvas */}
        <div className="mt-8 relative rounded-lg border border-line overflow-hidden bg-bg0 shadow-2xl h-64 sm:h-80">
          <canvas ref={canvasRef} className="w-full h-full block" />
          {/* Slider control bar */}
          <div className="absolute bottom-3 left-4 right-4 bg-bg2/80 backdrop-blur border border-line rounded px-3 py-1.5 flex items-center justify-between gap-4 text-xs font-mono">
            <span className="text-reality hidden sm:inline">Reality (Amber)</span>
            <div className="flex-1 flex items-center gap-2">
              <span className="text-text-lo text-[10px]">DRAG DIVIDER:</span>
              <input
                type="range"
                min="0.1"
                max="0.9"
                step="0.01"
                value={sliderVal}
                onChange={(e) => setSliderVal(parseFloat(e.target.value))}
                className="w-full accent-twin cursor-pointer"
              />
            </div>
            <span className="text-twin hidden sm:inline">Digital Twin (Cyan)</span>
          </div>
        </div>
      </div>
    </section>
  );
}
