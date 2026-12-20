---
version: 1
id: an-npcs-lateness-reaches-other-npcs-as-words
slug: an-npcs-lateness-reaches-other-npcs-as-words
title: An NPC's lateness reaches other NPCs as words
date: '2026-12-19'
kind: performance
gate: 'none: no listener code yet; the lateness meter (npcs_and_sem.md §4.4) measures it from Phase 4'
closes_at: 'model latency below the yield (npcs_and_sem.md §4.5), with OD-H5 for co-op'
---
A listener perceives the speech that happened, accounts and late turns included, and the gap itself only as a coarse
category from the perceived-time port (`npcs_and_sem.md` §6.6, DB-S5 option (a); §12.2, O27). At the design's own
latency (L = 3 s, §4.5) every live reply passes the yield, so a slow host's lateness enters other NPCs' memories as
fillers, accounts and late answers, and differs between machines of different speed. The alternative, hearing only
the modelled part of a gap, is the oracle BD-4 warned against. Recorded by the agent line's part 0.
