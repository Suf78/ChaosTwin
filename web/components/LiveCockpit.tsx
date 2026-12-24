"use client";

import React, { useState, useRef } from "react";
import { Play, Terminal, Cpu, Sparkles, Cloud, ShieldCheck, Key, RefreshCw, CheckCircle2 } from "lucide-react";

export function LiveCockpit() {
  const [activeTab, setActiveTab] = useState<"sam" | "muse" | "modal">("sam");
  const [concept, setConcept] = useState<string>("auto rickshaw");
  const [apiKey, setApiKey] = useState<string>("");
  const [isStreaming, setIsStreaming] = useState<boolean>(false);
  const [terminalLogs, setTerminalLogs] = useState<string[]>([]);
  const [telemetry, setTelemetry] = useState<any>({});

  const terminalEndRef = useRef<HTMLDivElement | null>(null);

  const startLiveStream = async () => {
    if (isStreaming) return;
    setIsStreaming(true);
    setTerminalLogs([`[Client] Establishing live stream connection for ${activeTab.toUpperCase()}...`]);
    setTelemetry({});

    try {
      const res = await fetch("/api/live/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: activeTab,
          concept,
          userApiKey: apiKey || undefined,
        }),
      });

      if (!res.body) {
        setTerminalLogs((prev) => [...prev, "[Error] No readable stream received from server."]);
        setIsStreaming(false);
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop() || "";

        for (const block of lines) {
          if (!block.trim()) continue;
          const matchEvent = block.match(/event:\s*(.+)/);
          const matchData = block.match(/data:\s*(.+)/);

          if (matchData) {
            try {
              const parsed = JSON.parse(matchData[1]);

              if (activeTab === "sam") {
                if (parsed.delta) {
                  setTerminalLogs((prev) => [...prev, parsed.delta]);
                  setTelemetry({
                    lastFrame: parsed.frame,
                    class: parsed.class,
                    time: parsed.timestamp_sec,
                  });
                } else if (parsed.usage) {
                  setTelemetry((prev: any) => ({ ...prev, usage: parsed.usage }));
                  setTerminalLogs((prev) => [
                    ...prev,
                    `[Vision Completed] ${parsed.usage.video_frames_processed} frames processed. Rate: ${parsed.usage.fps || 10} fps`,
                  ]);
                }
              } else if (activeTab === "muse") {
                if (parsed.delta) {
                  setTerminalLogs((prev) => [...prev, parsed.delta]);
                } else if (parsed.usage) {
                  setTelemetry(parsed.usage);
                  setTerminalLogs((prev) => [
                    ...prev,
                    `[Reasoning Completed] In tokens: ${parsed.usage.input_tokens}, Reasoning tokens: ${parsed.usage.reasoning_tokens}`,
                  ]);
                }
              } else if (activeTab === "modal") {
                if (parsed.message) {
                  setTerminalLogs((prev) => [...prev, `[SUMO Physics] ${parsed.message}`]);
                } else if (parsed.active_vehicles) {
                  setTerminalLogs((prev) => [
                    ...prev,
                    `[SUMO Step #${parsed.step}] Active: ${parsed.active_vehicles} veh | Speed: ${parsed.mean_speed_mps} m/s | Lateral Shifts: ${parsed.sublane_lateral_maneuvers}`,
                  ]);
                  setTelemetry(parsed);
                } else if (parsed.status === "success") {
                  setTelemetry((prev: any) => ({ ...prev, ...parsed }));
                  setTerminalLogs((prev) => [
                    ...prev,
                    `[Simulation Done] Time: ${parsed.execution_time_sec}s | Sublane Steps: ${parsed.steps_simulated || 300} | Error: ${parsed.overall_calibration_error}`,
                  ]);
                }
              }
            } catch (e) {
              setTerminalLogs((prev) => [...prev, matchData[1]]);
            }
          }
        }
      }
    } catch (err: any) {
      setTerminalLogs((prev) => [...prev, `[Exception] ${err.message}`]);
    } finally {
      setIsStreaming(false);
    }
  };

  return (
    <section id="live-cockpit" className="bg-bg1 border border-line rounded-lg p-6 space-y-5">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold font-mono text-text-hi uppercase flex items-center gap-2">
              <Terminal className="w-5 h-5 text-twin" /> Live Action Cockpit
            </h2>
            <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-good/20 text-good border border-good/30 font-semibold animate-pulse">
              LIVE SSE STREAMING
            </span>
          </div>
          <p className="text-xs text-text-mid mt-1">
            Execute real-time streaming inference: computer vision tracking, chain-of-thought signal optimization, and SUMO physics simulation.
          </p>
        </div>

        {/* Tab switchers */}
        <div className="flex items-center gap-1 bg-bg0 p-1 rounded border border-line">
          <button
            onClick={() => setActiveTab("sam")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              activeTab === "sam" ? "bg-twin text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Cpu className="w-3.5 h-3.5" /> 1. Vision Perception
          </button>
          <button
            onClick={() => setActiveTab("muse")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              activeTab === "muse" ? "bg-agent text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" /> 2. AI Signal Optimizer
          </button>
          <button
            onClick={() => setActiveTab("modal")}
            className={`px-3 py-1.5 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              activeTab === "modal" ? "bg-reality text-bg0 font-bold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <Cloud className="w-3.5 h-3.5" /> 3. SUMO Simulation
          </button>
        </div>
      </div>

      {/* Control Configuration Bar */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-3 bg-bg2 p-3 rounded-lg border border-line text-xs font-mono">
        {/* Concept input (for SAM & Muse) */}
        <div className="md:col-span-4 flex items-center gap-2">
          <span className="text-text-lo">Prompt:</span>
          {activeTab === "sam" ? (
            <select
              value={concept}
              onChange={(e) => setConcept(e.target.value)}
              className="bg-bg0 border border-line rounded px-2.5 py-1.5 text-text-hi w-full focus:outline-none focus:border-twin"
            >
              <option value="auto rickshaw">auto rickshaw (single concept)</option>
              <option value="motorcycle">motorcycle</option>
              <option value="bus">bus</option>
              <option value="car">car</option>
              <option value="truck">truck</option>
            </select>
          ) : activeTab === "muse" ? (
            <input
              type="text"
              value={concept}
              onChange={(e) => setConcept(e.target.value)}
              placeholder="e.g. MG Road heavy two-wheeler saturation"
              className="bg-bg0 border border-line rounded px-2.5 py-1.5 text-text-hi w-full focus:outline-none focus:border-twin"
            />
          ) : (
            <span className="text-reality font-bold">NVIDIA T4 16GB • SUMO 1.26</span>
          )}
        </div>

        {/* Optional Live Key Input */}
        <div className="md:col-span-5 flex items-center gap-2">
          <Key className="w-3.5 h-3.5 text-text-lo" />
          <input
            type="password"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            placeholder="API Key / HF Token (Optional: offline demo runs automatically)"
            className="bg-bg0 border border-line rounded px-2.5 py-1.5 text-text-hi w-full focus:outline-none focus:border-twin"
          />
        </div>

        {/* Run action button */}
        <div className="md:col-span-3 flex items-center justify-end">
          <button
            onClick={startLiveStream}
            disabled={isStreaming}
            className={`w-full px-4 py-2 rounded font-bold text-xs font-mono flex items-center justify-center gap-2 transition ${
              isStreaming
                ? "bg-bg3 text-text-lo cursor-not-allowed"
                : activeTab === "sam"
                ? "bg-twin text-bg0 hover:opacity-90 shadow-md shadow-twin/10"
                : activeTab === "muse"
                ? "bg-agent text-bg0 hover:opacity-90 shadow-md shadow-agent/10"
                : "bg-reality text-bg0 hover:opacity-90 shadow-md shadow-reality/10"
            }`}
          >
            {isStreaming ? (
              <>
                <RefreshCw className="w-3.5 h-3.5 animate-spin" /> STREAMING...
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5" />
                EXECUTE LIVE {activeTab === "sam" ? "VISION STREAM" : activeTab === "muse" ? "REASONING STREAM" : "SUMO SIMULATION"}
              </>
            )}
          </button>
        </div>
      </div>

      {/* Streaming Terminal Output */}
      <div className="relative rounded-lg border border-line bg-black p-4 font-mono text-xs overflow-hidden shadow-2xl">
        <div className="flex items-center justify-between border-b border-line/60 pb-2 mb-3 text-[11px] text-text-lo">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-alert inline-block" />
            <span className="w-2.5 h-2.5 rounded-full bg-reality inline-block" />
            <span className="w-2.5 h-2.5 rounded-full bg-good inline-block" />
            <span className="ml-2 text-text-mid font-semibold">
              LIVE SSE STREAM: {activeTab === "sam" ? "Vision Detection Stream" : activeTab === "muse" ? "Signal Reasoning Stream" : "SUMO Sublane Simulation Logs"}
            </span>
          </div>

          <div className="flex items-center gap-3">
            {telemetry?.lastFrame !== undefined && (
              <span className="text-twin">Frame: #{telemetry.lastFrame} ({telemetry.time}s)</span>
            )}
            {telemetry?.usage && (
              <span className="text-good font-bold">Cost: ${telemetry.usage.cost_usd}</span>
            )}
            {telemetry?.active_vehicles && (
              <span className="text-reality">Vehicles: {telemetry.active_vehicles}</span>
            )}
          </div>
        </div>

        {/* Live log lines */}
        <div className="h-64 overflow-y-auto space-y-1 text-text-hi leading-relaxed scrollbar-thin">
          {terminalLogs.length === 0 ? (
            <div className="text-text-lo/60 italic pt-6 text-center">
              Click &quot;EXECUTE LIVE {activeTab.toUpperCase()}&quot; to trigger real-time token-by-token streaming action.
            </div>
          ) : (
            terminalLogs.map((log, idx) => (
              <div
                key={idx}
                className={
                  log.startsWith("[Client]") || log.startsWith("[Modal")
                    ? "text-twin"
                    : log.startsWith("<thought>") || log.startsWith("</thought>")
                    ? "text-agent font-bold"
                    : log.includes("<|box;")
                    ? "text-good"
                    : "text-text-mid"
                }
              >
                {log}
              </div>
            ))
          )}
          <div ref={terminalEndRef} />
        </div>
      </div>
    </section>
  );
}
