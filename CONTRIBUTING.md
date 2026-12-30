# Contributing to ChaosTwin

Thank you for your interest in contributing to **ChaosTwin**! We are excited to welcome open-source contributors, including participants from **Elite Coders Winter of Code (ECWoC)**.

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

---

## Table of Contents

- [Project Architecture](#project-architecture)
- [Quick Local Setup](#quick-local-setup)
- [ECWoC Contribution Workflow](#ecwoc-contribution-workflow)
- [Difficulty Levels (ECWoC)](#difficulty-levels-ecwoc)
- [Development & Code Standards](#development--code-standards)
- [Running Checks Before Opening a PR](#running-checks-before-opening-a-pr)
- [Pull Request Guidelines](#pull-request-guidelines)

---

## Project Architecture

```text
ChaosTwin/
├── pipeline/                # Python 3.12+ video-to-twin pipeline
│   ├── ingest/              # Stage 0: video probe, SHA-256 hash, 10 FPS transcode
│   ├── scene/               # Stage 1a: OpenCV click tool & homography transform
│   ├── perception/          # Stage 1b: YOLOv8s-Worldv2 + ByteTrack vehicle tracking
│   ├── analytics/           # Stage 2: stop-line counting, queue occupancy, speed, evaluation
│   ├── twin/                # Stage 3: Eclipse SUMO sublane network & calibration
│   ├── planner/             # Stage 4: Webster baseline & SUMO grid signal plan search
│   ├── bundle/              # Stage 5: schemaVersion 2 results.json exporter & validator
│   ├── schemas/             # Pydantic data contracts
│   └── tests/               # Pytest unit tests
├── sumo/                    # Eclipse SUMO network & Indian heterogeneous vType configs
├── web/                     # Next.js 15 + React 19 + TypeScript + Tailwind + Three.js UI
│   ├── app/                 # App Router pages & layout
│   ├── components/          # UI components (Player, PlanComparison, CalibrationAccuracy)
│   └── public/data/         # Precomputed results.json bundles, video.mp4, poster.jpg
├── docs/                    # PRD, TECHNICAL, FRONTEND_DESIGN, PLAN, and ECWOC_ISSUES
├── Makefile                 # Common setup, check, validate, and dev server commands
└── README.md                # Project overview & smoke-test details
```

---

## Quick Local Setup

### Prerequisites

- **Python 3.12+**
- **Node.js (LTS)** + **pnpm**
- **ffmpeg** and **ffprobe** on `PATH` (only required for running the full video ingest pipeline)
- **Eclipse SUMO 1.26.0** (`eclipse-sumo`, `libsumo`, `sumolib` — installed via `pipeline/requirements.txt`)

### 3-Step Setup

1. **Fork and clone the repository:**

   ```bash
   git clone https://github.com/<your-username>/ChaosTwin.git
   cd ChaosTwin
   ```

2. **Install dependencies:**

   ```bash
   make setup
   ```

   *(Or manually: `pip install -r pipeline/requirements.txt` and `cd web && pnpm install`)*

3. **Verify your environment and start the web app:**

   ```bash
   make check
   make web
   ```

   The web UI will be available at `http://localhost:3000`.

> **Note:** The web app is **key-free** and reads precomputed bundles from `web/public/data/`. You do **not** need any paid API keys to develop or test the frontend or run `make check`. If you plan to experiment with optional cloud/API features, copy `.env.example` to `.env` and never commit `.env`.

---

## ECWoC Contribution Workflow

1. **Find an Issue:** Browse open issues in the [Issues tab](https://github.com/Suf78/ChaosTwin/issues) (filtered by `good first issue`, `Level 1`, `Level 2`, or `Level 3`).
2. **Request Assignment:** Comment `/assign` (or `assign me`) on an unassigned issue to be assigned automatically by the bot.
   - Contributors are limited to **one active issue at a time** to keep reviews fast and avoid bottlenecks.
   - If you can no longer work on an issue, comment `/unassign` to release it for others.
3. **Create a Branch:** Always branch off `main` using a descriptive name:
   - `feat/<short-description>` for new features
   - `fix/<short-description>` for bug fixes
   - `docs/<short-description>` for documentation updates
   - `test/<short-description>` for tests
   - *(Never commit directly to `main`.)*
4. **Make Atomic Changes:** Keep each PR focused on a single issue. Avoid unrelated formatting or refactoring changes.
5. **Run Local Checks:** Verify linting, unit tests, bundle validation, and web build before pushing.
6. **Open a Pull Request:** Target `main`, fill out the PR template completely, link the issue (`Closes #<issue-number>`), and include screenshots/recordings for any UI changes.

---

## Difficulty Levels (ECWoC)

| Label | Points | Scope |
|---|---|---|
| `Level 1` (`good first issue`) | 3 pts | Documentation, accessibility fixes, UI polish, unit tests, small bug fixes |
| `Level 2` | 7 pts | New analytics metrics, UI components/charts, validation improvements, moderate bug fixes |
| `Level 3` | 10 pts | Core SUMO/planner enhancements, new perception/tracking features, architectural improvements |

---

## Development & Code Standards

### Python (`pipeline/`)
- Python 3.12+ with type hints and Pydantic models for data contracts.
- Keep functions in `pipeline/analytics/` pure (no global state or side effects).
- Lint with `ruff` (`python -m ruff check pipeline/`).
- Add unit tests in `pipeline/tests/` (`test_*.py`) for any new logic or bug fix.
- Never assume SAM/tracker object IDs are dense or frame markers are strictly ascending.

### TypeScript / Next.js (`web/`)
- Strict TypeScript (`no any`).
- Functional React components with named exports; keep files concise and modular (ideally under 250 lines).
- Never hardcode simulated or accuracy numbers in UI components — all metrics must come from `results.json`.
- Respect `prefers-reduced-motion` and maintain keyboard/screen-reader accessibility.
- Never call external paid APIs from browser code.

### Commit Messages
Use clear, imperative commit messages, e.g.:
- `Add unit tests for Webster oversaturation guard`
- `Fix mobile overflow in PlanComparison table`

---

## Running Checks Before Opening a PR

Run all checks from the repository root:

```bash
# Python lint, unit tests, and results.json schema validation
make check
```

If you modified anything in `web/`, also run:

```bash
cd web
pnpm lint
pnpm build
```

---

## Pull Request Guidelines

- Reference the issue in your PR description (`Closes #123`).
- Explain **what** changed and **why**.
- Attach before/after screenshots or a short screen recording for UI updates.
- Ensure all GitHub Actions CI checks pass.
- Respond to review feedback promptly and politely.
