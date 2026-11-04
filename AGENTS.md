# AGENTS.md: ChaosTwin

Instructions for AI coding agents (Google Antigravity, Claude Code, Cursor, Codex). Read this first. Detailed specs live in `docs/`.

## Mission

Build ChaosTwin: video of an Indian junction in, calibrated SUMO digital twin and an AI signal plan out, shown in a Next.js app with a 3D hero. Hackathon deadline is hard. Ship the precomputed demo first.

## Source of truth (read before coding)

1. `docs/PRD.md` for what and why, priorities P0 to P2.
2. `docs/TECHNICAL.md` for architecture, API contracts, data schemas.
3. `docs/FRONTEND_DESIGN.md` for tokens, fonts, layout, hero and motion.
4. `.agents/skills/*/SKILL.md` for task playbooks.

If a doc and your memory disagree, the doc wins. If the doc is wrong, fix the doc in the same change.

## Stack (pinned in package files)

- Web: Next.js 16 (App Router), React 19, TypeScript strict, Tailwind v4, React Three Fiber v9, drei v10, GSAP ScrollTrigger, Lenis, Zustand.
- Pipeline: Python 3.12, `openai` SDK (Responses API), `meta-sam-parser` >= 0.0.6, pydantic, numpy, pandas, pyarrow, ffmpeg.
- Simulation: Eclipse SUMO 1.26 via libsumo.

## Commands (create these scripts; keep names stable)

- `make setup` installs web and pipeline dependencies.
- `make check` runs lint, typecheck, unit tests. Must pass before every commit.
- `make pipeline CLIP=<name>` runs the full pipeline for a clip.
- `make web` starts the dev server.
- `make bundle-validate` validates all `web/public/data/*/results.json` against schemas.

## Rules

### Always
- Work in small steps. After each step run `make check`.
- Validate all external data (API output, JSON files) with schemas at the boundary.
- Keep the layer rule: each layer calls only the layer below (see TECHNICAL.md section 2).
- Cache every Meta API call on disk; never pay twice for the same input.
- Write the plan to `docs/PLAN.md` for any task over 30 minutes; update it as you go.
- Use design tokens from `FRONTEND_DESIGN.md`. No hard coded colours or font names in components.
- Respect reduced motion and provide a 3D fallback.
- Keep the 3D scene on `frameloop="demand"`; no `setState` inside `useFrame`; dispose geometries, materials and textures on unmount.

### Ask first
- Adding a new runtime dependency.
- Changing a data contract (bump `schemaVersion` and update TECHNICAL.md).
- Any single API run expected to cost more than $2.
- Deleting data or committed bundles.

### Never
- Never commit `.env`, API keys, raw videos with identifiable people, or the `data/raw` cache.
- Never call Meta APIs from browser code.
- Never invent numbers in the UI. Metrics come from `results.json` only.
- Never pass a list of classes in one SAM prompt. One concept per request.
- Never assume SAM object ids are dense or frame markers ascend.
- Never use `--force`, `rm -rf`, or force push without explicit approval.
- Never claim accuracy not measured; read the accuracy table in README.

## Meta API cheatsheet

- Base URL `https://api.meta.ai/v1`, key in `MODEL_API_KEY`.
- SAM 3.1: model `sam-3.1`, `POST /v1/responses`, `stream: true`, parts `input_text` plus `input_video`/`input_image`.
- Muse Spark: model `muse-spark-1.3`, structured output, `max_output_tokens >= 4000`.
- Retry with exponential backoff and jitter; honour `Retry-After`.
- Full detail: TECHNICAL.md section 4.

## Code style

- TypeScript: strict, no `any`, functional components, named exports, files under 250 lines.
- Python: type hints, pydantic models, no global state, pure functions in `analytics/`.
- Comments explain why, not what. Small, descriptive commit messages (imperative mood).
- Tests live beside the code (`*.test.ts`, `test_*.py`). Golden fixtures in `pipeline/tests/fixtures/`.

## Definition of done (per task)

- `make check` passes.
- Behaviour matches the PRD requirement ID it implements (mention the ID in the commit).
- No console errors; loading, empty and error states exist.
- Lighthouse accessibility >= 95 on touched pages.
- Docs updated if behaviour, schema or commands changed.

## Agent roles (Antigravity multi agent or sequential)

| Role | Owns | Must not touch |
|---|---|---|
| Pipeline agent | `pipeline/`, `sumo/`, `schemas/` | `web/` |
| Frontend agent | `web/` | `pipeline/` except reading bundles |
| 3D agent | `web/three/`, hero scenes | data contracts |
| QA agent | tests, Lighthouse, accessibility, accuracy table | feature code (reports bugs instead) |
| Docs agent | `docs/`, `README.md` | code |

When handing off between roles, write a short note in `docs/PLAN.md` under "Handoffs".

## Priority order when time is short

P0 first (F1 to F7 in PRD). Precomputed demo before live upload. Never spend time on P2 until P0 is deployed.
