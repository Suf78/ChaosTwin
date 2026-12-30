## Summary

<!-- Briefly describe what this PR does and why. -->

Closes #<!-- issue number -->

## Type of Change

- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Documentation / tests / CI update
- [ ] Breaking change / schema change (requires `schemaVersion` bump and `docs/TECHNICAL.md` update)

## Area(s) Touched

- [ ] `pipeline/` (Python)
- [ ] `sumo/` (SUMO network / vTypes)
- [ ] `web/` (Next.js / React / Three.js)
- [ ] `docs/` / Repo config

## Verification & Checks

- [ ] `make check` passes (`ruff check pipeline/`, `pytest pipeline/tests`, `validate_bundle`)
- [ ] If `web/` changed: `cd web && pnpm lint && pnpm build` passes
- [ ] Added or updated unit tests for new logic or bug fixes
- [ ] No `.env`, API keys, raw private videos, or hardcoded metrics added

## Screenshots / Recordings (Required for UI changes)

<!-- Attach before/after screenshots or a short screen recording if you changed web/ -->
