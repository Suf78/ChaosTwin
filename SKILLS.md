# SKILLS: ChaosTwin

Skills are reusable playbooks for AI agents. In Google Antigravity, each lives at `.agents/skills/<name>/SKILL.md` (some versions read `.agent/skills/`; if yours does, copy or symlink the folder). Each file has YAML frontmatter with `name` and `description`; the agent loads a skill when the description matches the task.

| Skill | Use when | Path |
|---|---|---|
| `sam-video-detection` | Calling SAM 3.1, parsing output, handling the 16 object cap | `.agents/skills/sam-video-detection/SKILL.md` |
| `sumo-twin-calibration` | Building the SUMO network, vehicle types, calibration, replay export | `.agents/skills/sumo-twin-calibration/SKILL.md` |
| `signal-plan-search` | Generating and scoring signal plans, writing the explanation | `.agents/skills/signal-plan-search/SKILL.md` |
| `r3f-hero-scene` | Building the 3D hero, scroll animation, performance | `.agents/skills/r3f-hero-scene/SKILL.md` |
| `ui-tokens-and-components` | Building any UI with the design tokens, charts, accessibility | `.agents/skills/ui-tokens-and-components/SKILL.md` |
| `demo-and-submission` | Final QA, accuracy table, demo video, submission text, deploy | `.agents/skills/demo-and-submission/SKILL.md` |

## How to add a skill

1. Create `.agents/skills/<kebab-name>/SKILL.md`.
2. Frontmatter: `name` (matches folder) and a `description` that says when to use it.
3. Body: goal, inputs, steps, checks, pitfalls. Keep it under 150 lines.
4. Add it to the table above.

## Global rule

Skills never override `AGENTS.md` or the docs in `docs/`. If a skill conflicts with them, fix the skill.
