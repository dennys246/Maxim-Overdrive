---
version: 1
id: O183
slug: a-round-shows-source-and-no-history-in-round-1
title: A stage 1c round shows each part's source, and its goal claims a history only after round 1 (owner, 2026-12-16).
date: '2026-12-16'
who: owner
owner_section: []
---
**A stage 1c round shows each part's source, and its goal claims a history only after round 1 (owner, 2026-12-16).** The step 4 review (SF5 and NIT 1) found two problems. First, a round showed the parts list without `source`, while a `round-1` revision must write the whole list back, `source` included, so every revision guessed it. Second, the goal promised "what happened to your earlier revisions" in round 1, which has none. The owner chose to show `source` over ruling that a round's `source` is ignored. (1) **`texts_05.yaml` gains `round.part_line`,** which carries `source` (`0: legs (leg), source implied, 4 or more primitives, on floor`). The geometry call keeps its own line, because it doesn't write the list back. (2) **The goal reads "and, after the first round, what happened to your earlier revisions".** `texts_05.yaml` says it is never edited once a run has used it, and no recorded run had used it. O165b's dry run read it at SHA-256 `2d75ae76563d5d86ebe3e4d8fc737a07c4221522140a1344cf22494b1b59147d`, so `step4_dry_run.md` describes the rounds as R saw them before this change.
