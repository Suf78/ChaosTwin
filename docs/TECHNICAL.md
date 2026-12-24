# ChaosTwin: Technical Design

Status: verified against Meta Model API docs and SUMO release notes as of Nov 3, 2026. Re-check model names and limits at `dev.meta.ai` before coding; they change.

## 1. Design principle

**Precompute first, live second.** The pipeline runs offline (Python) and writes a single typed `results` bundle per clip. The web app only reads bundles. A live upload path reuses the same pipeline. This makes the demo immune to API outages and rate limits.

## 2. Layered architecture

```
L6  Presentation   Next.js 16 + React 19 + React Three Fiber (hero, player, charts)
L5  API / Delivery Next.js route handlers (read bundles, start live jobs, SSE progress)
L4  Decision       Planner: Muse Spark proposes signal plans, SUMO scores them
L3  Twin           Eclipse SUMO 1.26 (network, routes, calibration, replay export)
L2  Analytics      Track parsing, zone counting, flow and speed estimation
L1  Perception     Meta Model API: SAM 3.1 (find/track), Muse Spark 1.3 (scene reasoning)
L0  Ingest         Clip validation, transcode to H.264 MP4 faststart, frame sampling
    Cross-cutting  Cache, config, logging, cost meter, schemas, tests
```

Rules: a layer calls only the layer directly below it. Data crosses layers only as the JSON contracts in section 6.

## 3. Technology stack (pin exact versions at install time)

| Area | Choice | Notes |
|---|---|---|
| Frontend | Next.js 16.2, React 19, TypeScript | App Router |
| 3D | three.js, `@react-three/fiber` v9, `@react-three/drei` v10, `@react-three/postprocessing` | InstancedMesh, `frameloop="demand"` |
| Motion | GSAP (ScrollTrigger) plus Lenis smooth scroll | Drives one `progress` value 0 to 1 |
| Styling | Tailwind CSS v4 with CSS variables as design tokens | See FRONTEND_DESIGN.md |
| State | Zustand | Playback time, selected class, selected plan |
| Charts | visx or uPlot | Pick one; uPlot is lighter for time series |
| Fonts | `next/font`: Bricolage Grotesque, Geist, Geist Mono | Self hosted by Next |
| Backend pipeline | Python 3.12 with `openai` SDK (Responses API), `meta-sam-parser` >= 0.0.6, numpy, pandas, pyarrow | Parser older than these versions drops records when confidence is on |
| TS parser (optional) | `@meta-sam/parser` >= 0.0.13 | If decoding masks in the browser |
| Simulation | Eclipse SUMO 1.26.0 with libsumo, sumolib, TraCI | Local install, free |
| Video tools | ffmpeg | Transcode, faststart, frame sampling |
| Hosting | Vercel free tier for web; bundles as static JSON in `/public/data` | No server needed at demo time |
| GPU fallback | `facebook/sam3.1` open weights on free Colab/Kaggle GPU; Baseten or Modal credits if available | Access is gated; request early. No Transformers integration for 3.1 |
| Dev environment | Google Antigravity with AGENTS.md and `.agents/skills` | See AGENTS.md and SKILLS.md |

## 4. Meta Model API contract (verified)

- Base URL: `https://api.meta.ai/v1`. OpenAI SDK compatible. Key in env var `MODEL_API_KEY`.
- **Files API:** `POST /v1/files` with `purpose=user_data`. Synchronous. Returns an id like `file-...`.
- **SAM 3.1** model id `sam-3.1`, called via the **Responses API** (`POST /v1/responses`) with `stream: true`. Read server-sent events; collect `response.output_text.delta` until `response.completed`.
  - Input: one user message with an `input_text` part (a short noun phrase) and an `input_video` part (`video_url` or `file_id`) or `input_image`.
  - **One concept per request.** No lists, commas or "and". Use phrases such as `car`, `motorcycle`, `auto rickshaw`, `bus`, `truck`. Negation and commands are unreliable.
  - Alternative prompts (cannot mix with a phrase): box or point prompt, for user click fixes. Example grammar: `<0f>1<|box;x1=..;y1=..;x2=..;y2=..;w=..;h=..|>`.
  - Metadata options: `propagation_direction` (both, forward, backward; box and point only), `include_confidence: "true"` (a string; adds `c=`), `mask_encoding` (`lossless` default, or `one_bit` which is smaller).
  - Video limits: MP4 or MOV, H.264, H.265 or MPEG-4 (no WebM or VP9). Max 15,000 frames (about 10 minutes at 25 fps). Up to 16 tracked objects per frame for video. Faststart advised.
  - Output grammar: one line per frame, `<Nf>id<|box;x1;y1;x2;y2;w;h[;c]|><|mask;...;data=H,W,<enc>base85|>,id...`. Frame markers can skip and need not ascend. Object ids are stable inside one response but not dense, and may break after exit, full occlusion or very long clips. An empty stream means zero matches (not an error).
  - `usage.video_frames_processed` reports billed frames.
  - SAM only locates things. It does not reason about the scene.
- **Muse Spark 1.3** model id `muse-spark-1.3`: 1M context, 128K output, video via `input_file` (`file_id`) or `input_video` (MP4 only), structured output, tool calling, prompt caching. Reasoning tokens share the output budget, so set `max_output_tokens` to at least 4000. Audio understanding is degraded in 1.3 (not needed here).
  - `muse-spark-1.3-contributor` is cheaper but lets Meta train on prompts. Use only for non private clips.
- Other models available but not required: Muse Wonder 1.0, Muse Image 1.0, Muse Voice Transcribe, Muse Code (terminal coding agent).
- Rate limits: 3,000 requests per minute per team for SAM and Spark. Use exponential backoff with jitter, honour `Retry-After` on 429, read `x-ratelimit-*` headers.

### 4.1 Pricing and budget

| Item | Price | Notes |
|---|---|---|
| SAM 3.1 video | $0.20 per 1k frames, minimum 50 frames per request | Billed on frames processed |
| SAM 3.1 image | $2.50 per 1k images | Use for click fixes |
| Muse Spark 1.3 | $1.25 in, $4.25 out per 1M tokens; $0.15 cached input | |

Worked example: a 60 s clip sampled to 10 fps is 600 frames. 5 classes x 600 frames = 3,000 frames = about $0.60. Four approach crops per class (to beat the 16 object cap) multiplies by 4 = about $2.40 per clip. Budget about $10 for the whole project. Check actual credits in the dashboard before running anything large. Cache every response on disk by `sha256(video) + prompt + options`.

## 5. Pipeline stages

### Stage 0: Ingest
1. Validate duration (60 to 120 s recommended, hard cap 600 s), resolution (720p is enough) and codec.
2. `ffmpeg` to H.264 MP4 with faststart; sample to a fixed fps (10 recommended) so frame budget is predictable.
3. Hash the clip. Everything downstream is keyed by this hash.

### Stage 1: Perception
1. **Scene pass (Spark):** send a few keyframes or the clip. Ask for structured JSON: approaches (names like north, south), approximate stop line polygons in normalised coordinates, notable behaviours, vehicle classes present. Validate with a JSON schema; retry once on invalid output.
2. **Detection pass (SAM 3.1):** for each class in a fixed list (`car`, `motorcycle`, `auto rickshaw`, `bus`, `truck`) run one request per class, per spatial tile if the 16 object cap is hit. Save raw SSE text to `raw/` for replay.
3. **Cap handling:** if a frame returns exactly 16 objects for a class, mark the frame `saturated=true`, and rerun that class on tiles (for example one tile per approach, built by cropping and re-encoding the video region with ffmpeg). Merge tile outputs with non max suppression in analytics. Report the share of saturated frames in the quality report.
4. **Click fixes:** for a missed vehicle the user clicks in a frame; send a box or point prompt on an image or short video segment; merge as `source: "user"`.

### Stage 2: Analytics
1. Parse with `meta-sam-parser`. Key every record by `(class, frame_marker, object_id)`. Never assume dense ids or ascending frames.
2. Convert boxes to centroids in normalised coordinates, then to ground-plane metres using a 4-point homography the user (or Spark) provides. If no homography, report pixel based speeds as relative only.
3. **Counting:** count a vehicle when its track crosses a stop line segment, with a refractory window so a broken track does not count twice. Also fall back to "new cluster in the entry zone" for fragments.
4. **Flow and speed:** per approach, per class, per 10 s bin: counts, mean speed, queue length estimate (vehicles inside the queue zone with speed below a threshold).
5. Output `observed.json` (section 6.2).

### Stage 3: Twin (SUMO)
1. **Network:** a single junction. Build the nodes and edges from the scene description or draw by hand in netedit once; commit the `.net.xml`. For real junctions, osmWebWizard plus `netconvert` is the fastest route, then trim.
2. **Vehicle types:** define 5 SUMO `vType`s matching the classes. For lane-less behaviour use the sublane model (`lateralResolution`) and tune `minGapLat`, `latAlignment`, `sigma`, `speedFactor`. Two wheelers get small width and high lateral flexibility; autos and buses larger.
3. **Demand:** generate routes from observed per approach, per class flows (Poisson or fixed spacing). Turn ratios come from tracks leaving the exit zones.
4. **Calibration (simple, 1 day safe):** compare simulated vs observed flow and mean speed per approach, adjust demand scale and `speedFactor` with a small grid or coordinate search (maximum 30 runs, each runs seconds with libsumo). Objective: weighted absolute percent error. Store the final error in the calibration report.
5. **Replay export:** run once with TraCI or libsumo and log vehicle positions at 5 Hz to `replay.json` (compact arrays) for the frontend. Also log delays per vehicle, queue lengths per approach, and throughput.

### Stage 4: Decision (planner)
1. **Candidate generation:** Spark receives the observed flows and the current plan as JSON and returns up to 8 candidate plans (cycle length, green splits, offsets) as structured JSON. Validate against hard limits: cycle 40 to 120 s, minimum green 7 s, all red clearance 2 s.
2. **Evaluation:** SUMO runs every candidate with 3 random seeds. Metrics: mean delay, 95th percentile delay, mean queue, throughput. Pick the best by mean delay, tie break on 95th percentile.
3. **Explanation:** Spark gets only the numeric results and writes a plain language explanation (3 to 5 sentences) plus a caution list. Never let Spark invent numbers; the UI shows numbers from SUMO only.
4. Also include a classic baseline (Webster formula) as a candidate so the AI plan is compared to an honest benchmark.

### Stage 5: Bundle
Write `data/<clipHash>/results.json` (contract 6.4) plus `video.mp4` and `poster.jpg`. The web app reads these files only.

## 6. Data contracts (JSON, versioned with `schemaVersion`)

### 6.1 scene.json
```
{ schemaVersion: 1, clipHash, fps, width, height, durationSec,
  approaches: [{ id, label, stopLine: [[x,y],[x,y]], entryZone: [[x,y]...], queueZone: [[x,y]...] }],
  homography: [[...],[...],[...]] | null,
  notes: string[] }
```
Coordinates are normalised 0 to 1.

### 6.2 observed.json
```
{ schemaVersion: 1, binSec: 10,
  classes: ["car","motorcycle","auto_rickshaw","bus","truck"],
  flows: [{ approach, class, bin, count, meanSpeedMps|null }],
  queues: [{ approach, bin, vehicles }],
  tracks: [{ class, id, frames: number[], boxes: number[][] }],   // optional, for overlay
  quality: { saturatedFramePct, idBreakEstimate, countConfidence } }
```

### 6.3 calibration.json
```
{ schemaVersion: 1, seeds: [..], params: { demandScale, speedFactor, minGapLat, ... },
  perApproach: [{ approach, observedVph, simulatedVph, errorPct }], overallErrorPct }
```

### 6.4 results.json (what the UI reads)
```
{ schemaVersion: 2, clip: { id, title, location, durationSec },
  scene, observed, calibration,
  replay: { hz: 5, vehicles: [{ id, class, t0, xy: number[] }] },   // packed
  plans: [{ id, label, source: "baseline"|"webster"|"search"|"ai", cycleSec, phases: [{ approach, greenSec, offsetSec }],
            metrics: { meanDelaySec, p95DelaySec, meanQueue, throughputVph } }],
  recommendedPlanId, explanation: { text, cautions: string[] },
  provenance: { models: {...}, createdAt, costUsd } }
```
Keep `results.json` under 5 MB per clip: pack replay positions as integers in decimetres, delta encoded.

## 7. Error handling and resilience

- Wrap every Meta call: timeout, backoff with jitter, 429 `Retry-After`, a circuit breaker after 5 consecutive failures, and clear typed errors.
- SSE parsing: tolerate partial lines; finish on `response.completed`; treat empty output as zero matches.
- Idempotent stages: skip when the output file for the hash exists unless `--force`.
- Validate every JSON with a schema at layer boundaries (zod in TS, pydantic in Python).
- The UI always shows a state: idle, running (with stage name), failed (with retry), done.

## 8. Security and privacy

- `MODEL_API_KEY` only in `.env`, never in git, never in the browser. Live calls go through server code only.
- Blur faces and plates in public sample clips if visible. Do not publish videos of identifiable people without consent.
- Contributor model variants only for non private data.
- Rate limit the live upload route (for example 3 jobs per IP per hour) to protect credits.

## 9. Testing

- Unit tests: SAM line parser (with golden fixtures including skipped, non ascending frames and `c=` present), zone counting, plan validator.
- Property tests: counting never exceeds distinct objects plus fragments.
- Contract tests: every bundle validates against the schema.
- Manual: count 60 seconds by hand and compare; record the result in the README accuracy table.
- Frontend: Playwright smoke test of hero load, clip select, plan switch; Lighthouse performance and accessibility check.

## 10. Observability

Structured logs (JSON lines) per stage with clipHash, duration, frames billed, tokens, estimated cost. A `cost.json` file accumulates spend. The UI "Under the hood" drawer shows the same numbers.

## 11. Repository layout (suggested)

```
chaostwin/
  AGENTS.md  README.md  GEMINI.md (optional)
  docs/        PRD.md TECHNICAL.md FRONTEND_DESIGN.md
  .agents/skills/<skill>/SKILL.md
  pipeline/    ingest/ perception/ analytics/ twin/ planner/ schemas/ tests/
  sumo/        network/ vtypes/ configs/
  web/         app/ components/ three/ lib/ public/data/
  data/        <clipHash>/ (gitignored raw, committed bundles)
```

## 12. Known limitations (state these in the demo)

- 16 tracked objects per frame limit; mitigated by tiling but not eliminated.
- Track IDs fragment; counts use stop line crossings with dedupe.
- Calibration is flow and speed only, not full behavioural calibration.
- Results are for one junction and one time window; not a citywide guarantee.
- Spark explanations are generated text; numbers come from SUMO.

## 13. Verification checklist before coding

- [ ] Confirm `MODEL_API_KEY` works with a tiny image request.
- [ ] Confirm credits and rate limits in the dashboard.
- [ ] Confirm model ids `sam-3.1` and `muse-spark-1.3` are still current.
- [ ] Confirm package versions with `pip index versions` and `npm view`.
- [ ] Confirm SUMO 1.26 installs and `libsumo` imports.
