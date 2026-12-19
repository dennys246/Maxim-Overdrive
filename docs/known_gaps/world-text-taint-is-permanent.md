---
version: 1
id: world-text-taint-is-permanent
slug: world-text-taint-is-permanent
title: A world string's carried taint is permanent, so a declining guest's words on an object keep NPCs off remote models for good.
date: '2026-12-19'
kind: trust boundary
gate: 'none: no taint or inference code exists yet for a strict red gate to target (added 2026-12-19, TF-1)'
closes_at: 'unscheduled: it closes when an object can be removed or its text erased, which no step plans yet'
---
**A world string's carried taint is permanent, so a declining guest's words on an object keep NPCs off remote models
for good.** `inference_gateway.md` §6 saves each world string's carried set, keyed by its region (TB-1). No region is
ever removed: region ids are given from 1 and never reused (`src/simcore/core/grid.py`, `RegionEntry`), and a
destroy keeps the region's row. So the counts are: 0 paths remove a carried set; every NPC that perceives the string
gains the set, however many times; and `purge(S)` (O26, O54) clears S from an NPC only until that NPC perceives the
string again. One guest G who declined `third_party` and labelled one object in a public room leaves every NPC that
walks past it ineligible for `third_party` for the rest of the save. The owner's unlock path (O54, erase what S said)
can't reach world text. Clearing the set while the text stays would send G's words to a remote model, so the gap
fails closed: it costs remote capacity, not privacy. Found by the inference fold's status check (Trust boundary, TF-1);
the owner chose to state it, not to clear it (2026-12-19).
