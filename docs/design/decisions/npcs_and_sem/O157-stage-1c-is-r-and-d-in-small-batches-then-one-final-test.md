---
version: 1
id: O157
slug: stage-1c-is-r-and-d-in-small-batches-then-one-final-test
title: Stage 1c is R&D in small batches, then one final test of readiness on local and hosted models (owner, 2026-12-11).
date: '2026-12-11'
who: owner
owner_section: []
---
**Stage 1c is R&D in small batches, then one final test of readiness on local and hosted models (owner,
2026-12-11).** The owner stepped back from a sealed test per question to spend money and labels where they decide
something. This replaces O156 (3)'s per-test adoption rule.

1. **R&D:** each step (thinking, a parts list, look and revise, then decomposition if placement still matters)
   runs both pipelines on the same small dev batches, about 20 prompts. The owner labels the C1 candidates and
   keeps a mechanism if its yes rate isn't lower and its objects look better. That is recorded as a judgement,
   never as a statistical result. R&D runs on local models only.
2. **The final test:** one sealed set, drawn by a separate session from object types no R&D batch used, decides
   readiness for the pipeline R&D ends with, in a local lane and a hosted lane. Each lane is ready if it meets
   stage 1b's rule 1 (O106: precision's lower bound at least 0.8, calls per good object at most 10). It also
   reports latency and, for the hosted lane, dollars per good object.
3. **J0** runs only before the final test, and only if its label load needs a judge. The owner's 60 re-labels for
   J0's bar are accepted.
4. **Stage 1b's two open items** (`serve.py`'s exemption from B47's scan, five unmarked slow tests) move to stage
   1c's build.

Why: about 20 prompts can't resolve effects near 0.10, and a sealed set of about 170 per question would have
spent labels and hosted money on every step. Judgement is enough to steer R&D cheaply. The final test then says
honestly whether the result is good enough, though not which step made it so.
