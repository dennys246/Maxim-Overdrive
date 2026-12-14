---
version: 1
id: O135
slug: slice-2-build-rulings-on-data-bounds-and-review-rounds
title: Slice 2's build-review rulings on the data's bounds, the log's tick bound and the end of its rounds (owner, 2026-12-14).
date: '2026-12-14'
who: owner
owner_section: []
---
**Slice 2's build-review rulings on the data's bounds, the log's tick bound and the end of its rounds (owner, 2026-12-14).** The build review's delta 4 (`docs/design/reviews/slice2_build/delta4_trust.md`) found three choices that were the owner's, put to them with a recommendation each; they took each recommendation. (1) The slices' data reader bounds every number it takes (`config.BOUNDS`, a plausible span for each field, a guard on authored data and not a physics bar), and the log reader builds a world from a log's data, so the world's own checks refuse by name: 72 single-value changes in each slice had passed the reader and crashed replay, and a tuning typo (a radiant fraction of 3) would have crashed a live playtest at its first kindle. (2) A session log is at most two hours of play (72,000 ticks, `logbook.MAX_TICK`), and the server stops there: a day's bound let a log ask about 41 minutes of replay, where two hours' asks about 3.4. (3) The rounds end after one more delta: delta 5 reviews the fold that answers delta 4; its BLOCKERs fold, and anything smaller becomes a backlog row or a known gap with its trigger, recorded as this ruling's, rather than another round (the charter's "until a round folds no code" had produced five rounds, each finding smaller things in the last fold). (4) Delta 5 found no BLOCKER; the owner then ruled that its four SHOULD-FIX findings with fixes the reviewers had verified (`burnout_fraction` at 1 crashing a session, no test holding `MAX_TICK`, the log's `tick_s` unchecked, a fire overhead taking the fan's flow) fold too, with no delta 6, each fault planted out to prove its test; the rest are recorded (`docs/design/reviews/slice2_build/delta5_folds.md`).
