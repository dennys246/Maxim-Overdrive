---
version: 1
id: O111
slug: stage-1b-freezes-a-second-time-for-c2-and-the-pack-pin
title: Stage 1b's instrument is frozen a second time, for C2's client and the pack pin, before any test prompt is run (owner, 2026-12-03).
date: '2026-12-03'
who: owner
owner_section: []
---
**Stage 1b's instrument is frozen a second time, for C2's client and the pack pin, before any test prompt is run (owner, 2026-12-03).** `docs/design/research/specgen_spike/stage1b_plan.md` §7 freezes the instrument once (fb4392e, 2026-11-30), and `freeze.write` refuses to overwrite its manifest. The owner rules one more freeze, written by removing the old manifest and writing the new one in a single commit, with the same sealed test file hash (`1588ab05…5913`), since the file is unchanged and still unopened. Why: the final test can't run on the first freeze. The frozen scorer admitted no model but R and S, so C2's runs could not be scored; nothing bound a test run to pack 4 (O107); and the C2 rulings (O109, O110) put what C2 is asked, its reply reading and its spend ledger in a new frozen module, `hosted.py`, and change frozen files (`instrument.*`, `runset`, `reply`, `loop`, `check`, `outcomes`, `scorer`, `freeze`). Each change was reviewed before this freeze (`docs/design/reviews/specgen_stage1b/c2_*.md`), and none changes a B-arm or A3 verdict on any committed run: rescoring every tuning run set on the old and new trees gave byte-identical output (C2 delta 1, Executor). Consequences: every tuning run now reports its tree as moved when rescored and needs `--rescore-on-this-tree`; the tuning results stand as recorded. `freeze.write`'s refusal stays, so any further freeze is again an owner's ruling.
