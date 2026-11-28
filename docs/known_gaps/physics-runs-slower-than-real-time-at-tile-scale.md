---
version: 1
id: physics-runs-slower-than-real-time-at-tile-scale
slug: physics-runs-slower-than-real-time-at-tile-scale
title: Physics runs slower than real time at tile scale.
date: unknown
legacy:
  position: 17
  group: '**Known gaps (tracked, not gated yet):**'
kind: performance
gate: unknown
closes_at: step 5a (B5)
---
**Physics runs slower than real time at tile scale.** `advance(0.5)` takes 0.7 s of CPU at 1.92×10⁶ cells (a
40×8×6 m tile at 0.1 m) lightly loaded, 1.4× real time (about 3.6× at 5×10⁶ by scaling); under heavy load 1.2–1.45 s
(2.3–2.9×) and 3.9 s at 5×10⁶ (7.7×). Main is the same (`process_time`, min of 2–5 runs; step 3b). 0.05 m is about
60× slower than 0.1 m. Step 5a owns it (B5); far cells never run coarser (D21).
