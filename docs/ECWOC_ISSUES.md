# ECWoC Starter Issues Guide (For Project Admins)

Elite Coders Winter of Code (ECWoC) expects repositories to have **pre-created, labeled GitHub issues** categorized by difficulty tier before the coding phase starts.

Use this curated list to create your initial GitHub issues and apply the corresponding labels (`good first issue`, `Level 1`, `Level 2`, `Level 3`, `enhancement`, `testing`, `documentation`).

---

## Recommended GitHub Labels to Create

| Label | Color (Hex) | Description |
|---|---|---|
| `Level 1` | `#0e8a16` | Beginner-friendly task (3 ECWoC points) |
| `Level 2` | `#fbca04` | Intermediate feature or bug fix (7 ECWoC points) |
| `Level 3` | `#d93f0b` | Advanced architecture, simulation, or perception task (10 ECWoC points) |
| `good first issue` | `#7057ff` | Good for newcomers |

---

## Level 1 Issues (3 Points — `good first issue`, `Level 1`)

### 1. `[Docs]: Sync .env.example with current key-free YOLO-World + SUMO workflow`
- **Area:** `docs`
- **Description:** `.env.example` currently highlights `NEXT_PUBLIC_DEFAULT_CLIP=sample-1` and legacy API sections as primary, whereas the current pipeline runs key-free with `YOLOv8s-Worldv2` and bundles `sample-2`. Clarify which variables are optional/legacy vs. active for SUMO and web flags.
- **Acceptance Criteria:**
  - Update `.env.example` comments and default clip reference cleanly without removing valid config keys.
  - Verify `make check` passes.

### 2. `[Test]: Add edge-case unit tests for canonical vehicle class mapping`
- **Area:** `pipeline/classes.py`, `pipeline/tests/test_classes.py`
- **Description:** Expand `test_classes.py` to cover whitespace, mixed casing, unknown class labels, and PCU weight lookups for all 5 canonical classes (`car`, `motorcycle`, `auto_rickshaw`, `bus`, `truck`).
- **Acceptance Criteria:**
  - All new test cases pass with `python -m pytest pipeline/tests/test_classes.py`.
  - `python -m ruff check pipeline/` passes.

### 3. `[Web]: Add keyboard navigation & ARIA labels to signal plan comparison cards`
- **Area:** `web/components/PlanComparison.tsx`
- **Description:** Audit `PlanComparison.tsx` for keyboard focus states, `aria-label` attributes on interactive plan selectors, and screen-reader announcements when switching between Baseline, Webster, and Grid Search plans.
- **Acceptance Criteria:**
  - Interactive elements are reachable via `Tab` and activatable via `Enter`/`Space`.
  - `cd web && pnpm lint && pnpm build` passes.

---

## Level 2 Issues (7 Points — `Level 2`, `enhancement`)

### 4. `[Web]: Add CSV / JSON export button for calibrated signal plan metrics`
- **Area:** `web/components/PlanComparison.tsx`
- **Description:** Allow traffic engineers viewing the web dashboard to download the currently loaded signal plan comparison table (`meanDelaySec`, `p95DelaySec`, `meanQueue`, `throughputVph`, green splits) as a CSV file directly from the browser using the loaded `results.json` data.
- **Acceptance Criteria:**
  - Export uses only data from `results.json` (no hardcoded metrics).
  - Works cleanly in modern browsers with proper filename (`<clip>-signal-plans.csv`).
  - `pnpm lint` and `pnpm build` pass.

### 5. `[Pipeline]: Add CLI --dry-run flag to validate scene.json and video metadata before running perception`
- **Area:** `pipeline/run.py`, `pipeline/tests/`
- **Description:** Add a `--dry-run` option to `python -m pipeline.run` that validates the input video, `scene.json` schema, and SUMO network availability without running YOLO-World inference or SUMO calibration.
- **Acceptance Criteria:**
  - Exits with code 0 and prints a clear validation summary on valid inputs, or a clear error message on missing/invalid `scene.json`.
  - Unit tests added in `pipeline/tests/`.
  - `make check` passes.

### 6. `[Web]: Respect prefers-reduced-motion in Three.js hero and animated transitions`
- **Area:** `web/components/CatchyHero.tsx`
- **Description:** Ensure that when `prefers-reduced-motion: reduce` is enabled in the user's OS/browser, `CatchyHero` pauses continuous 3D motion / animations and renders a clean static view without console errors.
- **Acceptance Criteria:**
  - Verified with browser reduced-motion emulation.
  - Proper Three.js geometry/material disposal on unmount preserved.
  - `pnpm lint` and `pnpm build` pass.

---

## Level 3 Issues (10 Points — `Level 3`, `enhancement`)

### 7. `[Pipeline]: Support right-hand traffic network generation flag alongside --lefthand`
- **Area:** `sumo/`, `pipeline/twin/`
- **Description:** Currently the SUMO network is fixed to `--lefthand` for Indian junctions. Add a configurable `trafficSide: "left" | "right"` option in scene/twin configuration so right-hand-drive clips (like the Coldwater smoke test or US/EU intersections) can be simulated accurately with matching lane geometry.
- **Acceptance Criteria:**
  - Backward-compatible with existing `schemaVersion: 2` or cleanly documented if schema is updated.
  - Unit tests covering both left-hand and right-hand twin configuration.
  - `make check` passes.

### 8. `[Pipeline]: Add multi-clip batch runner and aggregated accuracy summary report`
- **Area:** `pipeline/analytics/evaluate.py`, `pipeline/run.py`
- **Description:** Allow running `evaluate.py` across multiple clips that have `data/ground_truth.csv` entries and generating a Markdown/JSON summary table of crossing count error, unseen-half twin error, and delay improvements.
- **Acceptance Criteria:**
  - Never fabricates metrics when `ground_truth.csv` is missing (`not measured`).
  - Unit tests with golden fixtures in `pipeline/tests/`.
  - `make check` passes.
