---
version: 1
id: O270
slug: agent-line-part-1-s-scope-rulings
title: 'Agent line part 1: the held rows move to 5b PR (4), the surface, thermo_core and the tags (owner, 2026-12-28).'
date: '2026-12-28'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §2.1
---
**Agent line part 1: the held rows move to 5b PR (4), the agents surface, `thermo_core` and the tags (owner,
2026-12-28).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on all six"
and "agreed on all ten, no other session on agents-stimuli", the author's recommendations, found building
`phase1/agents-stimuli`.
- **The held rows wait whole for 5b PR (4).** `held_type` and `held_charged`, their order-rule plant and their value
  delivery move to PR (4) with their writer, storage and first reader, as O263 R2 set: declaring them with no
  producer would recreate what R2 removed. Part 1 declares neither row.
- **One home for the quanta.** `tests/test_warmth.py` reads the thermal rows' quanta from `core/stimuli/schema.py`.
- **The quantum gap's trigger** is agent line part 8, where the row first reaches a real NPC (O289), not part 1.
- **The agents surface, option (i).** `adapters/agents/streams.py`'s `npc_stream` takes a stream's fixed key as a
  whole number; the host resolves a stream's name to it. `RUN_SEED_LIMIT` and `STREAM_KEY_MAX` move to
  `core/checks.py`, so the agents package imports nothing of `core/agent_data.py`. `AGENTS_SURFACE` gains
  `refusals` (`sem_stimuli.md` §7.3, an erratum: `wire.py` refuses with its codes).
- **The digest joins the surface** (review round 1, ARCH-5 and WI-1; the owner: "agreed on (a)"). `AGENTS_SURFACE`
  gains `digest`, which imports only `refusals`: `wire.py` checks a frame's digests with `check_digest`, their one
  owner, so a scheme it doesn't know is refused by name, and holds `bindings_digest`, which the worker recomputes from
  its own table rather than comparing strings.
- **`thermo_core`** is `core_temperature`'s receptor class: single-site, no pooling, standing for central
  thermoreceptors.
- **The tags.** `sem_stimuli.md` said its tags were "as in `fire_model.md` §5.1", which does not define them; §2.1's
  `tag` row now does, once. `tissue_temperature` is ANALOG; `core_temperature` is ANALOG, one lumped node standing
  for an interior whose temperature varies by region, not OPEN.
