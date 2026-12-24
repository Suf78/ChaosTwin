"use client";

import React, { useEffect, useRef, useState } from "react";
import { Play, Pause, RotateCcw, Eye, Layers, Split, Volume2, ShieldAlert } from "lucide-react";

interface PlayerViewProps {
  clipHash: string;
  bundle: any;
  selectedPlan: any;
}

export function PlayerView({ clipHash, bundle, selectedPlan }: PlayerViewProps) {
  const [isPlaying, setIsPlaying] = useState<boolean>(true);
  const [currentTime, setCurrentTime] = useState<number>(0);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1.0);
  const [viewMode, setViewMode] = useState<"split" | "reality" | "twin">("split");
  const [activeClasses, setActiveClasses] = useState<Record<string, boolean>>({
    car: true,
    motorcycle: true,
    auto_rickshaw: true,
    bus: true,
    truck: true,
  });

  const normalizeClass = (cls: string) => cls.trim().toLowerCase().replace(/\s+/g, "_");
  const formatClassLabel = (cls: string) =>
    cls === "auto_rickshaw" ? "Auto Rickshaw" : cls.charAt(0).toUpperCase() + cls.slice(1);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const realityCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const twinCanvasRef = useRef<HTMLCanvasElement | null>(null);

  const duration = bundle?.clip?.durationSec || 58.0;
  const tracks = bundle?.observed?.tracks || [];
  const replayVehicles = bundle?.replay?.vehicles || [];
  const approaches = bundle?.scene?.approaches || [];
  const phases = selectedPlan?.phases || [];
  const cycleSec = selectedPlan?.cycleSec || 65;

  // Toggle vehicle classes
  const toggleClass = (cls: string) => {
    setActiveClasses((prev) => ({ ...prev, [cls]: !prev[cls] }));
  };

  // Class colors
  const classColors: Record<string, string> = {
    car: "#56B4E9",
    motorcycle: "#F0E442",
    auto_rickshaw: "#CC79A7",
    bus: "#009E73",
    truck: "#E69F00",
  };

  // Video time update
  const handleTimeUpdate = () => {
    if (videoRef.current) {
      setCurrentTime(videoRef.current.currentTime);
    }
  };

  // Reset and reload video when switching clips
  useEffect(() => {
    setCurrentTime(0);
    if (videoRef.current) {
      videoRef.current.currentTime = 0;
      videoRef.current.load();
      videoRef.current.play().catch(() => {
        // Autoplay policy might pause until user interacts
      });
    }
  }, [clipHash]);

  // Animation loop when video is paused or fallback timer
  useEffect(() => {
    let animId: number;
    let lastTs = performance.now();

    const loop = (ts: number) => {
      const dt = (ts - lastTs) / 1000;
      lastTs = ts;

      if (isPlaying && (!videoRef.current || videoRef.current.paused)) {
        setCurrentTime((t) => {
          const next = t + dt * playbackSpeed;
          return next > duration ? 0 : next;
        });
      }

      drawRealityOverlay();
      drawTwinSimulation();

      animId = requestAnimationFrame(loop);
    };

    animId = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(animId);
  }, [isPlaying, currentTime, playbackSpeed, activeClasses, selectedPlan]);

  // Draw SAM 3.1 Detections on Reality Canvas
  const drawRealityOverlay = () => {
    const canvas = realityCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    const fps = bundle?.scene?.fps || 10;
    const currentFrame = Math.floor(currentTime * fps);

    // Stop lines
    approaches.forEach((app: any) => {
      if (app.stopLine && app.stopLine.length >= 2) {
        ctx.strokeStyle = "rgba(255, 167, 59, 0.7)";
        ctx.lineWidth = 2;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(app.stopLine[0][0] * w, app.stopLine[0][1] * h);
        ctx.lineTo(app.stopLine[1][0] * w, app.stopLine[1][1] * h);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    });

    // Vehicle bounding boxes
    tracks.forEach((track: any) => {
      const clsKey = normalizeClass(track.class || "");
      if (!activeClasses[clsKey] || !track.frames?.length) return;
      const startF = track.frames[0];
      const endF = track.frames[track.frames.length - 1];
      if (currentFrame < startF || currentFrame > endF) return;

      let fIdx = track.frames.indexOf(currentFrame);
      if (fIdx < 0) {
        fIdx = track.frames.findIndex((f: number) => f >= currentFrame);
        if (fIdx < 0) fIdx = track.frames.length - 1;
      }

      if (track.boxes && track.boxes[fIdx]) {
        const [x1, y1, x2, y2] = track.boxes[fIdx];
        const color = classColors[clsKey] || "#FFA73B";

        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.strokeRect(x1 * w, y1 * h, (x2 - x1) * w, (y2 - y1) * h);

        // Label tag
        ctx.fillStyle = color;
        ctx.fillRect(x1 * w, Math.max(0, y1 * h - 14), 85, 14);
        ctx.fillStyle = "#0A0D12";
        ctx.font = "9px monospace";
        ctx.fillText(formatClassLabel(clsKey).substring(0, 13), x1 * w + 3, Math.max(10, y1 * h - 3));
      }
    });
  };

  // Draw SUMO 2D Digital Twin Simulation
  const drawTwinSimulation = () => {
    const canvas = twinCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const w = canvas.width;
    const h = canvas.height;

    // Dark grid background
    ctx.fillStyle = "#0d131a";
    ctx.fillRect(0, 0, w, h);

    // Road junction geometry
    ctx.fillStyle = "#16202c";
    // N-S road
    ctx.fillRect(w * 0.38, 0, w * 0.24, h);
    // E-W road
    ctx.fillRect(0, h * 0.38, w, h * 0.24);

    // Road markings & sublane dividers
    ctx.strokeStyle = "#243242";
    ctx.lineWidth = 1;
    ctx.setLineDash([6, 6]);
    // Center divider N-S
    ctx.beginPath();
    ctx.moveTo(w * 0.5, 0);
    ctx.lineTo(w * 0.5, h);
    ctx.stroke();
    // Center divider E-W
    ctx.beginPath();
    ctx.moveTo(0, h * 0.5);
    ctx.lineTo(w, h * 0.5);
    ctx.stroke();
    ctx.setLineDash([]);

    // Signal lights based on active plan phase
    const cyclePos = currentTime % cycleSec;
    let northGreen = false;
    let eastGreen = false;
    let southGreen = false;
    let westGreen = false;

    phases.forEach((p: any) => {
      const gStart = p.offsetSec;
      const gEnd = p.offsetSec + p.greenSec;
      const isActive = cyclePos >= gStart && cyclePos < gEnd;
      if (p.approach === "north") northGreen = isActive;
      if (p.approach === "east") eastGreen = isActive;
      if (p.approach === "south") southGreen = isActive;
      if (p.approach === "west") westGreen = isActive;
    });

    const drawSignal = (x: number, y: number, isGreen: boolean, label: string) => {
      ctx.fillStyle = isGreen ? "#4ADE80" : "#FF6A3D";
      ctx.shadowColor = isGreen ? "rgba(74, 222, 128, 0.8)" : "rgba(255, 106, 61, 0.8)";
      ctx.shadowBlur = 8;
      ctx.beginPath();
      ctx.arc(x, y, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;

      ctx.fillStyle = "#A9B5C6";
      ctx.font = "8px monospace";
      ctx.fillText(label, x - 12, y + 15);
    };

    drawSignal(w * 0.36, h * 0.36, northGreen, "N");
    drawSignal(w * 0.64, h * 0.36, eastGreen, "E");
    drawSignal(w * 0.64, h * 0.64, southGreen, "S");
    drawSignal(w * 0.36, h * 0.64, westGreen, "W");

    // Replay vehicles from SUMO twin
    const replayHz = bundle?.replay?.hz || 5;
    replayVehicles.forEach((veh: any) => {
      const clsKey = normalizeClass(veh.class || "");
      if (!activeClasses[clsKey]) return;
      const relTime = currentTime - veh.t0;
      if (relTime < 0) return;

      const stepIndex = Math.floor(relTime * replayHz);
      const coordIdx = stepIndex * 2;
      if (coordIdx + 1 < veh.xy.length) {
        const rawX = veh.xy[coordIdx] / 1000.0;
        const rawY = veh.xy[coordIdx + 1] / 1000.0;
        const px = rawX * w;
        const py = rawY * h;

        const color = classColors[clsKey] || "#35D6E6";
        ctx.fillStyle = color;
        ctx.shadowColor = "rgba(53, 214, 230, 0.4)";
        ctx.shadowBlur = 4;

        if (clsKey === "motorcycle") {
          ctx.beginPath();
          ctx.arc(px, py, 3, 0, Math.PI * 2);
          ctx.fill();
        } else if (clsKey === "auto_rickshaw") {
          ctx.beginPath();
          ctx.moveTo(px, py - 4);
          ctx.lineTo(px + 4, py + 4);
          ctx.lineTo(px - 4, py + 4);
          ctx.closePath();
          ctx.fill();
        } else if (veh.class === "bus") {
          ctx.fillRect(px - 5, py - 10, 10, 20);
        } else {
          ctx.fillRect(px - 4, py - 6, 8, 12);
        }
        ctx.shadowBlur = 0;
      }
    });

    // Watermark
    ctx.fillStyle = "rgba(53, 214, 230, 0.6)";
    ctx.font = "10px monospace";
    ctx.fillText("SUMO DIGITAL TWIN [SYNCHRONIZED]", 12, 20);
  };

  const handlePlayPause = () => {
    if (videoRef.current) {
      if (isPlaying) {
        videoRef.current.pause();
      } else {
        videoRef.current.play();
      }
    }
    setIsPlaying(!isPlaying);
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = parseFloat(e.target.value);
    setCurrentTime(val);
    if (videoRef.current) {
      videoRef.current.currentTime = val;
    }
  };

  return (
    <div className="bg-bg1 border border-line rounded-lg overflow-hidden flex flex-col shadow-xl">
      {/* View Mode & Filter Header */}
      <div className="p-3 bg-bg2/60 border-b border-line flex flex-wrap items-center justify-between gap-3">
        {/* View Switchers */}
        <div className="flex items-center gap-1 bg-bg0 p-1 rounded border border-line">
          <button
            onClick={() => setViewMode("split")}
            className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              viewMode === "split" ? "bg-twin text-bg0 font-semibold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Split className="w-3.5 h-3.5" /> Split (Reality vs Twin)
          </button>
          <button
            onClick={() => setViewMode("reality")}
            className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              viewMode === "reality" ? "bg-reality text-bg0 font-semibold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Eye className="w-3.5 h-3.5" /> Reality (Vision Detection)
          </button>
          <button
            onClick={() => setViewMode("twin")}
            className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              viewMode === "twin" ? "bg-twin text-bg0 font-semibold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Digital Twin (SUMO)
          </button>
        </div>

        {/* Vehicle Class Filter Chips */}
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-[10px] font-mono text-text-lo uppercase mr-1">Filter:</span>
          {Object.entries(classColors).map(([cls, color]) => (
            <button
              key={cls}
              onClick={() => toggleClass(cls)}
              className={`px-2 py-0.5 rounded text-xs font-mono border transition flex items-center gap-1.5 ${
                activeClasses[cls]
                  ? "bg-bg3 border-line text-text-hi"
                  : "opacity-40 bg-bg0 border-transparent text-text-lo"
              }`}
            >
              <span className="w-2 h-2 rounded-full inline-block" style={{ backgroundColor: color }} />
              <span>{formatClassLabel(cls)}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Screen Content */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-px bg-line h-[360px] sm:h-[440px] relative">
        {/* Reality Panel */}
        {(viewMode === "split" || viewMode === "reality") && (
          <div className={`relative bg-black h-full overflow-hidden ${viewMode === "reality" ? "col-span-2" : ""}`}>
            <video
              key={clipHash}
              ref={videoRef}
              src={`/data/${clipHash}/video.mp4`}
              poster={`/data/${clipHash}/poster.jpg`}
              className="w-full h-full object-cover"
              muted
              playsInline
              autoPlay
              loop
              onTimeUpdate={handleTimeUpdate}
              onPlay={() => setIsPlaying(true)}
              onPause={() => setIsPlaying(false)}
            />
            {/* Canvas overlay for detections */}
            <canvas
              ref={realityCanvasRef}
              width={640}
              height={360}
              className="absolute inset-0 w-full h-full pointer-events-none"
            />
            <div className="absolute top-2 left-2 bg-bg0/80 backdrop-blur px-2 py-0.5 rounded text-[10px] font-mono text-reality border border-reality/30">
              REALITY (VIDEO + VISION DETECTIONS)
            </div>
          </div>
        )}

        {/* Digital Twin Panel */}
        {(viewMode === "split" || viewMode === "twin") && (
          <div className={`relative bg-bg0 h-full overflow-hidden ${viewMode === "twin" ? "col-span-2" : ""}`}>
            <canvas
              ref={twinCanvasRef}
              width={640}
              height={360}
              className="w-full h-full object-cover block"
            />
            <div className="absolute top-2 left-2 bg-bg0/80 backdrop-blur px-2 py-0.5 rounded text-[10px] font-mono text-twin border border-twin/30 flex items-center gap-2">
              <span>TWIN (ECLIPSE SUMO 1.26)</span>
              <span className="text-text-lo">| Active Plan: {selectedPlan?.label}</span>
            </div>
          </div>
        )}
      </div>

      {/* Playback Controls & Timeline */}
      <div className="p-3 bg-bg2/90 border-t border-line flex flex-col gap-2">
        <div className="flex items-center gap-3">
          <input
            type="range"
            min="0"
            max={duration}
            step="0.1"
            value={currentTime}
            onChange={handleSeek}
            className="w-full accent-twin cursor-pointer h-1.5 bg-bg3 rounded"
          />
          <span className="text-xs font-mono text-text-mid whitespace-nowrap">
            {currentTime.toFixed(1)}s / {duration.toFixed(1)}s
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <button
              onClick={handlePlayPause}
              className="p-1.5 rounded bg-bg3 border border-line text-text-hi hover:text-twin transition"
            >
              {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
            </button>
            <button
              onClick={() => {
                setCurrentTime(0);
                if (videoRef.current) videoRef.current.currentTime = 0;
              }}
              className="p-1.5 rounded bg-bg3 border border-line text-text-hi hover:text-twin transition"
            >
              <RotateCcw className="w-4 h-4" />
            </button>

            {/* Speed selector */}
            <div className="flex items-center ml-2 bg-bg0 rounded border border-line p-0.5 text-xs font-mono">
              {[0.5, 1.0, 2.0].map((spd) => (
                <button
                  key={spd}
                  onClick={() => setPlaybackSpeed(spd)}
                  className={`px-2 py-0.5 rounded ${
                    playbackSpeed === spd ? "bg-bg3 text-twin font-bold" : "text-text-lo hover:text-text-hi"
                  }`}
                >
                  {spd}x
                </button>
              ))}
            </div>
          </div>

          <div className="text-xs font-mono text-text-lo flex items-center gap-3">
            <span className="hidden sm:inline">Replay Rate: {bundle?.replay?.hz || 5} Hz</span>
            <span className="inline-block w-2 h-2 rounded-full bg-good animate-pulse" />
            <span>CALIBRATED SYNC</span>
          </div>
        </div>
      </div>
    </div>
  );
}
