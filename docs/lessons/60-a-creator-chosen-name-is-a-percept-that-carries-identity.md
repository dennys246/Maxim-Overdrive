---
version: 1
id: 60
slug: a-creator-chosen-name-is-a-percept-that-carries-identity
title: A creator-chosen name is a percept, and it can carry who made the object
date: '2026-12-07'
section: Perception and the body
amended: []
---
**Keeping an object's maker out of NPC percepts isn't enough while the maker names the object.** *Evidence:* the
content-identity review's draft said an NPC learns who made something "only by perceiving the act", because no SEM row
carries the spec id or provenance. The Bio-faithful lens (BF1, `docs/design/reviews/content_identity/`) showed the name
defeats that: an imagined object's name is chosen by its creator (`imagination.parse`, the region name rule), and
`adapters/sem/bridge.py::to_maxim_entity` passes the region name unchanged as the Maxim `Entity`'s name; pymaxim 1.3.5
names each tool `{entity.name}_{affordance}` (`maxim/tools/discovery.py`). So an NPC bound to that entity reads the
name, and a crate named `vex_made_this` tells it who made the crate. Today `to_maxim_entity` runs only under tests and
Phase 1 has no NPCs, so the channel opens with the agent line. *Consequence:* `SpecId` and provenance, core state that
is never perceivable, stay out of percepts by rule (`ip_and_licensing.md` §6 item 6) and by the content store step's
leak scan, and a creator-chosen name is treated as text an NPC reads, under `npcs_and_sem.md` O14's gates, not as a
neutral label.
An integration that hides a fact from an embodied agent has to check every channel the agent does perceive, names
included, before it claims the fact is hidden.
