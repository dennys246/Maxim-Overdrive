---
version: 1
id: O165d
slug: the-view-s-grid-cells-stay-spaced
title: The view's grid cells stay one space apart, at about twice the tokens (owner, 2026-12-12).
date: '2026-12-12'
who: owner
owner_section: []
---
**The view's grid cells stay one space apart, at about twice the tokens (owner, 2026-12-12).** Step 2's S-3 check
(`docs/design/reviews/specgen_stage1c/step2_exit_test.md`) tokenized grid rows with the served model's tokenizer.
Unspaced, runs of "." (up to 24 cells in a token) and the letters a to f merged in 237 of 300 random rows. Spaced,
nothing merged in 691 rows. The plan said to space the cells if they merged, so they were spaced.

The S-3 review then had the cost measured: about two tokens per digit cell and one per empty cell. Three 30 × 30 views
take up to 5,844 tokens spaced, against 3,234 unspaced. At `engine-1` a prompt has 12,288 tokens, and stage 1b's
longest R prompt was 10,082 without a view, so a large object's spaced view won't fit there.

The owner keeps the spacing: a cell the model can count is worth the tokens. Where `view-1` doesn't fit, plan
question 12's `view-1a` fallback and `engine-2`'s larger context carry the run.
