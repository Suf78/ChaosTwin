"use client";

import React, { useState } from "react";
import { Database, FileVideo, FileSpreadsheet, ExternalLink, Code2, CheckCircle2 } from "lucide-react";

export function TrafficDatasetSection() {
  const [activeTab, setActiveTab] = useState<"video" | "csv">("video");

  // Sample records from the downloaded traffic.csv
  const sampleCsvRows = [
    { dateTime: "2015-11-01 00:00:00", junction: 1, vehicles: 15, id: "20151101001" },
    { dateTime: "2015-11-01 01:00:00", junction: 1, vehicles: 13, id: "20151101011" },
    { dateTime: "2015-11-01 02:00:00", junction: 1, vehicles: 10, id: "20151101021" },
    { dateTime: "2015-11-01 03:00:00", junction: 1, vehicles: 7, id: "20151101031" },
    { dateTime: "2015-11-01 04:00:00", junction: 1, vehicles: 9, id: "20151101041" },
    { dateTime: "2015-11-01 05:00:00", junction: 1, vehicles: 6, id: "20151101051" },
    { dateTime: "2015-11-01 06:00:00", junction: 1, vehicles: 9, id: "20151101061" },
    { dateTime: "2015-11-01 07:00:00", junction: 1, vehicles: 8, id: "20151101071" },
    { dateTime: "2015-11-01 08:00:00", junction: 1, vehicles: 11, id: "20151101081" },
  ];

  return (
    <section id="dataset-section" className="bg-bg1 border border-line rounded-lg p-6 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold font-mono text-text-hi uppercase flex items-center gap-2">
            <Database className="w-5 h-5 text-twin" /> Real-World Traffic Dataset from GitHub
          </h2>
          <p className="text-xs text-text-mid mt-1">
            Integrated traffic video and junction flow datasets cloned directly from open-source GitHub repositories.
          </p>
        </div>

        <div className="flex items-center gap-1 bg-bg0 p-1 rounded border border-line">
          <button
            onClick={() => setActiveTab("video")}
            className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              activeTab === "video" ? "bg-twin text-bg0 font-semibold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <FileVideo className="w-3.5 h-3.5" /> CCTV Video Dataset
          </button>
          <button
            onClick={() => setActiveTab("csv")}
            className={`px-3 py-1 rounded text-xs font-mono transition flex items-center gap-1.5 ${
              activeTab === "csv" ? "bg-reality text-bg0 font-semibold" : "text-text-mid hover:text-text-hi"
            }`}
          >
            <FileSpreadsheet className="w-3.5 h-3.5" /> Junction Flow CSV
          </button>
        </div>
      </div>

      {activeTab === "video" ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          <div className="bg-bg2 border border-line rounded p-4 space-y-3 font-mono text-xs">
            <div className="flex items-center justify-between text-text-hi font-bold">
              <span>imkevinabraham/traffic_analysis</span>
              <a
                href="https://github.com/imkevinabraham/traffic_analysis"
                target="_blank"
                rel="noreferrer"
                className="text-twin hover:underline flex items-center gap-1"
              >
                GitHub <ExternalLink className="w-3 h-3" />
              </a>
            </div>
            <p className="text-text-mid font-sans text-xs">
              Repository contains raw urban traffic intersection video feeds and OpenCV detection tracking modules.
            </p>
            <div className="space-y-1 text-text-lo text-[11px]">
              <div>• File: <code className="text-text-hi">data/traffic_analysis_dataset/traffic.mp4</code> (18 MB, 720p, 58.4s)</div>
              <div>• File: <code className="text-text-hi">data/traffic_analysis_dataset/track_kalman.mp4</code> (1.3 MB, 800p, 20.8s)</div>
              <div>• Ingested into: <code className="text-twin">data/clips/sample-1.mp4</code> &amp; <code className="text-twin">sample-2.mp4</code></div>
            </div>
          </div>

          <div className="bg-bg2 border border-line rounded p-4 space-y-3">
            <h3 className="text-xs font-mono text-text-hi font-bold flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-good" /> Ingestion &amp; Transcode Pipeline
            </h3>
            <p className="text-xs text-text-mid">
              Standardized to 10 FPS H.264 MP4 with faststart flags. Verified compatible with standard video perception streaming specs.
            </p>
            <div className="bg-bg0 p-2.5 rounded border border-line font-mono text-[11px] text-text-mid space-y-1">
              <div>Duration: <span className="text-text-hi">58.38 sec</span></div>
              <div>Resolution: <span className="text-text-hi">1280 x 720</span></div>
              <div>Sample Rate: <span className="text-twin">10 fps (584 frames total)</span></div>
              <div>Vehicle Density: <span className="text-reality">Mixed Heterogeneous</span></div>
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-3 pt-2">
          <div className="flex items-center justify-between text-xs font-mono text-text-mid">
            <span>
              Source: <code className="text-reality">ayushabrol13/Traffic-Congestion-Estimation</code> (traffic.csv)
            </span>
            <span className="text-text-lo">Showing first 9 junction readings</span>
          </div>

          <div className="overflow-x-auto border border-line rounded bg-bg0">
            <table className="w-full text-left font-mono text-xs">
              <thead className="bg-bg2 text-text-hi border-b border-line">
                <tr>
                  <th className="p-2.5">DateTime</th>
                  <th className="p-2.5">Junction</th>
                  <th className="p-2.5">Vehicles Count</th>
                  <th className="p-2.5">Record ID</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line/60 text-text-mid">
                {sampleCsvRows.map((row) => (
                  <tr key={row.id} className="hover:bg-bg2/40">
                    <td className="p-2.5 text-text-hi">{row.dateTime}</td>
                    <td className="p-2.5 text-twin">Junction #{row.junction}</td>
                    <td className="p-2.5 text-reality font-bold">{row.vehicles}</td>
                    <td className="p-2.5 text-text-lo">{row.id}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </section>
  );
}
