"use client";

import React from "react";
import { FileVideo, CheckCircle2 } from "lucide-react";

export function TrafficDatasetSection() {
  return (
    <section id="smoke-test-clip" className="bg-bg1 border border-line rounded-lg p-6 space-y-4">
      <div>
        <h2 className="text-base font-semibold font-mono text-text-hi uppercase flex items-center gap-2">
          <FileVideo className="w-5 h-5 text-twin" /> Smoke Test Clip
        </h2>
        <p className="text-xs text-text-mid mt-1">
          Fixed-camera 4-way intersection clip used to smoke-test the ChaosTwin pipeline. All detections and SUMO replays on this page are precomputed.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
        <div className="bg-bg2 border border-line rounded p-4 space-y-3 font-mono text-xs">
          <div className="text-text-hi font-bold">
            Coldwater, Michigan Public Webcam (Smoke Test)
          </div>
          <p className="text-text-mid font-sans text-xs">
            Downtown Coldwater, Michigan, USA (CBPU Fiber Webcam). Used solely as a pipeline smoke test, not an Indian junction benchmark.
          </p>
          <div className="space-y-1 text-text-lo text-[11px]">
            <div>• Bundle: <code className="text-twin">web/public/data/778e1096.../results.json</code></div>
            <div>• Scene overlay: <code className="text-text-hi">scene_overlay.jpg</code> (4 stop lines + homography)</div>
            <div>• Note: Right-hand US traffic vs. <code className="text-text-hi">--lefthand</code> SUMO network.</div>
          </div>
        </div>

        <div className="bg-bg2 border border-line rounded p-4 space-y-3">
          <h3 className="text-xs font-mono text-text-hi font-bold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-good" /> Ingestion &amp; Transcode Specs
          </h3>
          <p className="text-xs text-text-mid">
            Standardized to 10 FPS H.264 MP4 with faststart flags.
          </p>
          <div className="bg-bg0 p-2.5 rounded border border-line font-mono text-[11px] text-text-mid space-y-1">
            <div>Duration: <span className="text-text-hi">50.01 sec</span></div>
            <div>Resolution: <span className="text-text-hi">1920 x 1080</span></div>
            <div>Sample Rate: <span className="text-twin">10 fps (500 frames total)</span></div>
            <div>Crossings Recorded: <span className="text-reality">18 (smoke test)</span></div>
          </div>
        </div>
      </div>
    </section>
  );
}
