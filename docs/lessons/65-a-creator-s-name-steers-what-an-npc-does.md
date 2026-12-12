---
version: 1
id: 65
slug: a-creator-s-name-steers-what-an-npc-does
title: A creator's name steers what an NPC does, not only what it learns
date: '2026-12-11'
section: Perception and the body
amended: []
---
**Lesson 60 found that a creator-chosen name tells an NPC who made an object. Combined with lesson 62, the same name
also steers what the NPC does.** *Evidence:* the creator-content review (BF3,
`docs/design/reviews/creator_content/round1_bio_faithful.md`) read Maxim `origin/main` `b96c6bc09`. Tools are still
named `{entity.name}_{affordance}`, and the drive table still favours tools whose names contain words such as "warm",
"fire" or "blanket" (`maxim/decisions/nac.py`, `maxim/tools/discovery.py`). A marketplace crate named
`warm_blanket_chest` would pull every cold NPC toward it, whatever its physics. *Consequence:* once strangers name
things, NPCs bind engine kind names only, never a creator's name (`docs/plans/creator_content_note.md` CC2). Maxim's
name-matched drive steering is a Phase 3 pushback candidate, filed when a design binds creator content to NPCs (the
note's §5).
Any channel an agent's action selection reads by string is a channel content authors can steer.
