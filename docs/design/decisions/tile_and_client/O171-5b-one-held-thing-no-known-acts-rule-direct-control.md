---
version: 1
id: O171
slug: 5b-one-held-thing-no-known-acts-rule-direct-control
title: 'Step 5b''s input 2: one held thing, no rule on known acts, direct control (owner, 2026-12-12).'
date: '2026-12-12'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2, §3
- log: client_rendering
  path: docs/design/client_rendering.md
  cell: §3
- log: fire_model
  path: docs/design/fire_model.md
  cell: §5.4
also_in:
- client_rendering
- fire_model
wordings:
- log: fire_model
  ruling: 'Grabbing and dropping a held thing, as body acts, come with step 5b, not Phase 4; 5b edits §5.4 in place'
- log: client_rendering
  ruling: 'Direct control: WASD moves; M1, M2 and shift+M1 do the held thing''s acts at the cursor; left click stops sending `move_to` (amends T2; whether player click-to-move survives is not ruled)'
---
**Step 5b's input 2: one held thing, no rule on known acts, direct control (owner, 2026-12-12).** Source: the owner
accepted, in conversation after PR #133, the three recommendations made on the open questions of the 5b brief's input 2,
the second without reservation. This record, not the brief, is the ruling. Lines marked *(author's reading)* are the
author's, not the owner's.
- **R1, scope.** Step 5b builds the narrower idea: one held thing per body (the actor table's held item), grabbing and
  dropping it as body acts, the acts a held thing allows, and their receipts. Under the ruled model those acts are body
  acts named the same for every actor (`fire_model.md` §5.4). This brings grabbing and dropping forward from Phase 4,
  where §5.4 places `carry` and `drop`; 5b edits that sentence in place. The inventory, the 1–0 bar and the sense key
  (2026-12-03) are a later extension, in which a bar slot chooses which stowed thing is held; 5b declines them, citing
  this record. Which step builds them is not ruled.
- **R2, no rule on known acts.** The world keeps no record of which acts an actor knows. *(author's reading:)* It
  refuses no act as unknown; every act a held thing allows is open to whoever holds it, and the world decides what it
  does. Knowing lives in the learner: Maxim for an NPC (OD-C19, L5), the person for a player. A player-side display rule
  (an act's key shown once the act has been seen) stays possible as client UI, since it changes no world state; it is
  not ruled.
- **R3, direct control.** WASD moves; M1, M2 and shift+M1 do the held thing's acts, aimed at the point under the cursor.
  Left click no longer sends `move_to`, which amends T2. Whether the player keeps click-to-move on another binding or
  loses it is not ruled; if it goes, T2 changes in substance, not only in binding. *(author's reading:)* `move_to` stays
  an intent on the wire; what NPCs route by is not ruled here (OD-C17). `client_rendering.md` §3 changes in place in the
  client step that first sends a held thing's act (checklist "Step 8" carries the trigger), not before, so its table
  keeps describing the shipped client. *(author's reading:)* For 5b's contract, an act aimed at the world carries its
  point, as `kindle` does.
