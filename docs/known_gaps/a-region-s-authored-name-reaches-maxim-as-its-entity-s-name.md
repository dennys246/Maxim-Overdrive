---
version: 1
id: a-region-s-authored-name-reaches-maxim-as-its-entity-s-name
slug: a-region-s-authored-name-reaches-maxim-as-its-entity-s-name
title: A region's authored name reaches Maxim as its entity's name
date: '2026-12-13'
kind: trust boundary
gate: 'none: no NPC acts through the bridge yet, so nothing can be tested to fail'
closes_at: 'unscheduled: no step yet lets an NPC act through `to_maxim_entity`; the first that does must close it, after Maxim answers how entities are addressed (OD-C16 Q6 on #1810, OD-C17 on #1971)'
---
**A region's authored name reaches Maxim as its entity's name.** `bridge.py::to_maxim_entity` builds each environment
region as a Maxim `Entity` named by the region's authored name. The name reaches an agent three ways (Maxim read at
`24c8c6847`): `generate_tools_for_entity` builds every tool's name from it (`sense_{name}`, `read_{name}_{sensor}`,
`{name}_{affordance}`); tool outputs carry `entity_name`, which the bridge fills with the region name; and the
`structure` modulator asks for its target by that name. An NPC that acts through this path is told every place's
name, against OD-C17's aim that an NPC learn places from its own motion and sight (O161, amended by O163). No NPC acts through it today (`RegionInstrument` is lab-only, never an NPC's input), so
the gap is latent. The world cannot close it alone: the fix needs a Maxim answer on how an agent's tools address an
entity it was not told the name of (OD-C16's follow-up on #1810, Q6). #1971 §4 names the second and third routes
and misses the first; the follow-up's pointer on #1971 adds it.
