---
version: 1
id: O81
slug: slice-week-4-starts-now-beside-step-1a-owner-2026-11-24-this
title: Slice week 4 starts now, beside step 1a (owner, 2026-11-24); this amends O79's order.
date: '2026-11-24'
legacy:
  rows:
  - log: boundaries
    position: 44
who: owner
owner_section: []
---
**Slice week 4 starts now, beside step 1a (owner, 2026-11-24); this amends O79's order.** Step 5 (`phase1/slice-week4`) no longer waits for step 4, so the slice's 2026-12-18 verdict isn't squeezed by the records work. Two rules keep step 4's migration alone. (1) Until step 4 merges, the slice branch writes no record file (lessons, decisions, Known gaps, backlog) and opens no PR. Its tuning, logs and verdict note live in `spikes/slice/` and `docs/plans/`, and its record edits are its last commits, made after merging `main` once step 4 has merged, in the paths step 4 moved them to. (2) The ids O79 left open are capped: step 1a takes lesson numbers 43 to 45 and B55 to B57, and step 5 takes lesson number 46 and B58 to B60. Step 6 (5a PR 4b) still follows step 5.
