---
version: 1
id: a-player-cannot-put-a-fire-out-from-6-1b-to-phase-2
slug: a-player-cannot-put-a-fire-out-from-6-1b-to-phase-2
title: A player cannot put a fire out from 6.1b to Phase 2
date: '2026-12-14'
kind: physics
gate: 'none: no code yet; 5b''s `douse` lands with this gap (bodies.md §10)'
closes_at: 'fire step 6.2''s water sink; pulled forward, as a fire step''s decision, if slice 2 or step 8''s exit script needs a working `douse` (O173 R4)'
---
`douse` removes a heat source. At 6.1b the sources go, and until 6.2's water sink a `douse` is applied and fruitless
(`torch_pilot.md` §9.4), so a player can put out a 5b-era sphere fire and, from 6.1b to 6.2, nothing (`bodies.md`
§10). NPCs are affected alike: their `douse` gets `accepted` and changes nothing, so no run inside the window may
seed lived NPC memory (D-BF5). Accepted by the owner (O173 R4). Trigger to revisit: slice 2's or step 8's exit script needs a working `douse`.
