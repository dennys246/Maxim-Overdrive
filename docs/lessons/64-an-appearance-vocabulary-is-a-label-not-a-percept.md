---
version: 1
id: 64
slug: an-appearance-vocabulary-is-a-label-not-a-percept
title: An appearance vocabulary handed to an NPC is a label, not a percept
date: '2026-12-11'
section: Perception and the body
amended: []
---
**Giving NPCs a creator's declared appearance (a colour class, a pattern) through SEM hands them a label, not
something they sensed.** *Evidence:* the creator-content note's first draft proposed "perceivable attributes" in
closed vocabularies so that NPCs could see what a player buys (`docs/plans/creator_content_note.md`, CC1 at
`e6a0dbc`). The Bio-faithful lens (BF1, `docs/design/reviews/creator_content/round1_bio_faithful.md`) showed that an
NPC in a dark, smoky stall would still read `red` exactly and at full certainty. That breaks lesson 24 and
`sem_stimuli.md` §7.4 (table constants are never perceivable), and the person re-identification draft's rule that
features are sensed "through distance, light and smoke". *Consequence:* appearance NPCs perceive is a physical
read-out: optical properties in the physical spec, sensed through a sight row (Maxim's M11), which doesn't exist
yet. Until it does, NPCs perceive no appearance, and anything a seller draws is a player-only divergence from BS3,
named and bounded (the note's CC1, Q1 and Q2).
An integration that wants an embodied agent to notice something has to give it the physics that carries it, never
the word for it.
