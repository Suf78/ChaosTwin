# ChaosTwin: Product Requirements Document

Version 1.0 | Hackathon: Meta Global AI Developer Hackathon | Track: Indie (primary) | Theme: "Build for Your World"

## 1. One line

ChaosTwin turns a plain traffic video of a messy Indian junction into a calibrated digital twin, then uses AI to find a better signal plan and proves it with a before and after simulation.

## 2. Problem

- Indian junctions have mixed traffic (cars, bikes, autos, buses, trucks) with weak lane discipline. Standard traffic tools assume orderly lanes and fail here.
- Real sensors (loop detectors, radar) are expensive. A phone or CCTV clip is cheap.
- City engineers rarely get to test a signal change before painting or reprogramming. Mistakes cost commuters hours.

## 3. Solution

1. Upload a short junction video.
2. SAM 3.1 (Meta Model API) finds and tracks every vehicle class from text prompts like "auto rickshaw".
3. Muse Spark reads the scene: junction layout, approaches, stop lines, odd behaviour.
4. We calibrate an Eclipse SUMO simulation from the measured flows and speeds. This is the digital twin.
5. An AI planner proposes signal timings. SUMO evaluates each one. The best plan is shown as "Reality vs Twin" and "Before vs After".

## 4. Target users

| User | Need | What they get |
|---|---|---|
| Student / hackathon judge | Understand the idea in 30 seconds | 3D hero plus a guided demo with sample clips |
| Traffic engineer (city or consultant) | Cheap what-if testing | Upload clip, get calibrated twin and ranked signal plans |
| Civic hacker / researcher | Open, reproducible pipeline | Documented data contracts and open fallback model |

## 5. Goals and non-goals

Goals (must win the hackathon):
- Works end to end on 2 to 3 sample clips with real numbers.
- Visible wow: the reality to twin transition and the chaos to order story.
- Uses Meta tech deeply and honestly: SAM 3.1 plus Muse Spark.
- Runs on free tiers.

Non-goals (do not build in 1 to 2 days):
- Live camera streaming, multi-junction city networks, auth, payments, real controller integration.
- Perfect calibration. We show an honest error bar instead.
- Mobile app.

## 6. Scoring plan (judging fit)

The published criteria are creativity, technical ambition, and whether it works (Indie), plus technical execution and production readiness (Startup). No bonus points were published, so we optimise for the stated criteria.

| Criterion | How ChaosTwin scores | Proof in the demo |
|---|---|---|
| Creativity | Digital twin for Indian mixed traffic from plain video | Reality vs Twin split screen |
| Technical ambition | Perception, calibration and optimisation loop in one product | Architecture slide and live pipeline log |
| Does it work | Real clip in, measured numbers out, SUMO-verified improvement | Before vs After table with real delay numbers |
| Production readiness | Typed data contracts, retries, cost budget, caching | README, TECHNICAL.md, error states |
| Sponsor tech | SAM 3.1 plus Muse Spark; Baseten/Modal as optional GPU fallback | "Powered by" strip and API usage log |

## 7. User stories

- As a judge, I open the site and in 10 seconds I see a 3D junction go from chaos to order.
- As an engineer, I pick a sample clip and watch vehicles get detected and counted per approach.
- As an engineer, I click a vehicle in the first frame to fix a missed detection (box or point prompt).
- As an engineer, I see the twin run beside the real video with matching flow.
- As an engineer, I compare the current signal plan to the AI plan: average delay, queue length, throughput.
- As a developer, I can rerun the pipeline on my own clip with one command (see README).

## 8. Functional requirements

Priority: P0 must ship, P1 should ship, P2 only if time remains.

| ID | Requirement | Priority |
|---|---|---|
| F1 | Landing page with 3D hero and CTA to the demo | P0 |
| F2 | Sample clip picker (2 to 3 prepared clips, precomputed results) | P0 |
| F3 | Detection overlay: boxes or masks per vehicle class, toggle per class | P0 |
| F4 | Per-approach counts and flow charts (vehicles per minute by class) | P0 |
| F5 | Twin view: SUMO replay in 2D top view synced to video time | P0 |
| F6 | Signal plan comparison: baseline vs AI plan with delay, queue, throughput | P0 |
| F7 | AI explanation panel: Muse Spark explains why the plan helps, in plain words | P0 |
| F8 | Calibration report: simulated vs observed flow with error percentage | P1 |
| F9 | Click-to-fix prompt (box or point) for missed vehicles | P1 |
| F10 | Upload your own clip (live pipeline) with progress states | P1 |
| F11 | Export report as Markdown or JSON | P2 |
| F12 | Kannada language toggle for key labels | P2 |

## 9. Non-functional requirements

- First meaningful paint under 2.5 s on a mid laptop. 3D hero must degrade gracefully (poster image, fewer instances) on weak GPUs and with reduced motion.
- Precomputed demo works with no network calls to Meta at view time (zero risk during judging).
- Live pipeline respects rate limits and shows clear error and retry states.
- Accessibility: WCAG AA text contrast, keyboard navigable, colour never the only signal (shape and label too).
- Privacy: do not upload videos with identifiable faces or plates unless blurred. Use contributor model variants only for non-private data.

## 10. Success metrics (for the demo)

- Detection count within 15 percent of a manual count on a 60 second sample.
- Calibrated simulation within 15 percent of observed per-approach flow (target; report the real number even if worse).
- AI plan reduces simulated average delay by at least 10 percent versus baseline on at least one clip (report honestly, including a clip where it does not).
- Full demo walkthrough in under 3 minutes.

## 11. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| SAM 3.1 tracks max 16 objects per frame | Dense junctions undercount | Per class passes, crop tiles per approach, time slicing; or use open weights `facebook/sam3.1` on a free GPU as fallback; state limit openly |
| Object IDs break on occlusion | Double counting | Count by crossing a stop line zone and dedupe by time and position, not raw IDs |
| Credits run out | Live path stops | Precompute all demo data first; cache every response by hash; budget in TECHNICAL.md |
| SUMO calibration takes time | Misses deadline | Minimal network (one junction), fixed vehicle type presets, calibrate flows only |
| Only 1 to 2 days | Scope creep | Cut list in section 12; precompute first, live second |
| Partner credit amounts unconfirmed | Budget surprise | Check the participant dashboard before spending; assume small credits |

## 12. Scope cut order (if time runs short)

Cut in this order: F12, F11, F10, F9, F8. Never cut F1 to F7.

## 13. Timeline (hard deadline: submissions due Nov 4, 9 PM ET, which is Nov 5, 6:30 AM IST)

| When (IST) | Milestone |
|---|---|
| Nov 3 night | Repo scaffold, API key check, run SAM 3.1 on one clip, save raw output |
| Nov 4 morning | Parse, count, SUMO network, calibration, plan search, export `results.json` |
| Nov 4 afternoon | Frontend: hero, player, charts, twin view, comparison |
| Nov 4 evening | Polish, record demo video, write submission, deploy |
| Nov 5 early | Buffer and submit before 6:30 AM IST. Aim to submit by 3 AM IST |

Check the official rules page for exact submission requirements (demo video, repo link, etc.) and confirm the deadline in your own time zone.

## 14. Open questions

- Which junction clips are legal to use? Prefer your own phone recordings from a footbridge or rooftop, or openly licensed datasets (for example the Pune CCTV count dataset, check its license).
- Exact credit allotment for your team (check the dashboard).
