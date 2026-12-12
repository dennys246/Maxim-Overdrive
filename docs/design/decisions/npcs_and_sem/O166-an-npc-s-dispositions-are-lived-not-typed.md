---
version: 1
id: O166
slug: an-npc-s-dispositions-are-lived-not-typed
title: 'An NPC''s dispositions are lived, not typed (owner, 2026-12-12): creators author body, life, innate temperament and world; never a persona prompt or initial disposition for a shipped NPC.'
date: '2026-12-12'
who: owner
owner_section: []
---
**An NPC's dispositions are lived, not typed (owner, 2026-12-12): creators author body, life, innate temperament and
world; never a persona prompt or initial disposition for a shipped NPC.** The owner asked for a no-code tool to make
and iterate on Maxim NPCs (`docs/plans/npc_authoring_note.md`). The author recommended this rule, and the owner
accepted it after asking why. It has four reasons:
- A typed persona is a second source of truth beside what the NPC learned, so its words and its conduct can
  disagree.
- Asked "why?", an NPC without the memory confabulates.
- A hand-set `trust` is a number the NPC never sensed.
- Prompt text never learns.

What a person is born with may be set: the body, and innate temperament within measured ranges. What a person
learned must have happened to them. The fast path is *sketch to life*: a typed description makes a generator propose
formative episodes, the creator edits them, and the NPC lives them. Maxim's language path still needs some persona
text (OD-B2). Under this rule that text carries a role and a voice, never a disposition. The author recorded the
cost when the rule was made: authoring a life is slower than typing a persona, and Maxim has not yet shown that a
lived life changes conduct (`deferred/persona_convergence_crucible.md`, at Maxim `c56fb0e03`). *Author's proposal, not yet
ruled:* revisit the rule if Exp 64 returns a null on its shipped path.
