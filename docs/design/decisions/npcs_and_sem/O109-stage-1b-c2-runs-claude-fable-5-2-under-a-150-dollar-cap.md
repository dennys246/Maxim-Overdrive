---
version: 1
id: O109
slug: stage-1b-c2-runs-claude-fable-5-2-under-a-150-dollar-cap
title: Stage 1b's C2 runs Claude Fable 5.2 through Anthropic's API under a 150 dollar spend cap (owner, 2026-12-02).
date: '2026-12-02'
who: owner
owner_section: []
---
**Stage 1b's C2 runs Claude Fable 5.2 through Anthropic's API under a 150 dollar spend cap (owner, 2026-12-02).** `docs/design/research/specgen_spike/stage1b_plan.md` §9 leaves C2's provider, model and spend cap to the owner before §5 runs. Provider: Anthropic; model: `claude-fable-5-2`, at effort `high`; cap: 150 US dollars for the whole C2 run, enforced by the client before each call from the token counts the API reports, not from the invoice. Why this model: C2 is the ceiling diagnostic (O97), so it runs the strongest model available, to separate "the local model is too small" from "the task or the primitive set is wrong". Why this cap: iteration 4's R B2 run measured about 2,600 prompt tokens and 340 reply tokens per attempt over 2.6 attempts per sample; C2's 178 samples at up to four attempts, with an assumed 3,000 output tokens of the model's always-on thinking per attempt, come to about 65 dollars likely and 100 at worst, so the cap leaves room for that assumption being low. The thinking size is measured by a probe on tuning prompts before the test run. What the owner accepted with it: the sealed test prompts go to Anthropic, which keeps them 30 days for this model; and C2 can't be replayed bit for bit, since the model takes no seed or temperature, so its header records the model and date. C2 still decides nothing (plan §6), is never the caller candidate (O58), and its outputs never become examples or training data (O97). The recommending session runs on an Anthropic model; it named that conflict before the owner chose.
