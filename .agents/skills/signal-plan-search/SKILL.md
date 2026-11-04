---
name: signal-plan-search
description: Use when generating signal plan candidates with Muse Spark, scoring them with SUMO, selecting the best plan, and writing the plain-language explanation.
---

# Signal Plan Search

## Goal
Produces `plans.json` with scored candidates and an `explanation` block.

## Steps
1. Send observed flows + current plan JSON to Muse Spark (structured output). Get <= 8 candidates.
2. Always add a Webster formula baseline candidate.
3. Validate each: cycle 40-120 s, min green 7 s, all-red 2 s.
4. Run each candidate x 3 seeds in SUMO. Record mean delay, p95 delay, mean queue, throughput.
5. Pick best by mean delay; p95 as tiebreak.
6. Send only numeric SUMO results to Spark; get 3-5 sentence explanation + cautions.
7. Numbers in the UI come from SUMO only. Spark never invents metrics.

## Pitfalls
- Set `max_output_tokens >= 4000` for Spark (reasoning tokens share the budget).
- Never let Spark output numbers that appear directly in the UI.
