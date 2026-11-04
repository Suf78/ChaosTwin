---
name: demo-and-submission
description: Use when doing final QA, filling in the accuracy table in README, recording the demo video, writing the submission text, and deploying to Vercel.
---

# Demo and Submission

## Final QA checklist
- [ ] `make check` passes (lint + typecheck + tests).
- [ ] `make bundle-validate` passes for all clips.
- [ ] No browser console errors on landing, workspace, plans, calibration pages.
- [ ] Loading, empty, and error states render correctly.
- [ ] Lighthouse accessibility >= 95, performance >= 85.
- [ ] `prefers-reduced-motion` honoured.
- [ ] Full demo walkthrough under 3 minutes.

## Accuracy table
Fill in `README.md` accuracy table with real measured numbers before submitting.

## Demo video
- Screen record at 1080p, 60 fps.
- Show: scroll hero -> "Try a sample" -> Split view -> Optimise -> delay drop.
- Under 3 minutes total. Add captions or narration.

## Vercel deploy
- `cd web && pnpm build` - confirm no build errors.
- `vercel --prod` from the `web/` directory.
- Confirm bundles in `web/public/data/` are served correctly.
- Test the deployed URL in a fresh incognito window.
