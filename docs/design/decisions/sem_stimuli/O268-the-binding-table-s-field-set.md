---
version: 1
id: O268
slug: the-binding-table-s-field-set
title: 'The binding table is {version, bindings}, each {sensor, row, sites, receptor} (owner, 2026-12-28).'
date: '2026-12-28'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.2
---
**The binding table is `{version, bindings}`, each binding `{sensor, row, sites, receptor}` (owner, 2026-12-28).**
Source: the owner, relayed by the coordinating session: "agreed on all ten, no other session on agents-stimuli", item
4, the author's recommendation, found building agent line part 1 (`phase1/agents-stimuli`).
`sem_stimuli.md` §3.2 called the table "plain data" and named no field, so part 1 could not write its format, its
golden or its digest without choosing them. Settled:
- **Fields.** A document `{version, bindings}`; each binding names the Maxim `sensor`, the stimulus `row`, its
  `sites` (a non-empty list of at most 256 sites in the row's site set, each once, each an `{id}` object as an
  archetype lists one) and its `receptor` class. A table holds at most 768 bindings, every receptor class of v1's rows
  bound alone at every point a site set holds. The `join` line that carries a table holds it within the intent log's
  line budget too, which the largest table these counts admit exceeds; agent line part 4 refuses such a table on
  §3.2's logged path, `bindings_invalid`, never the recorder's `over_budget` (delta review, Wire N-WI-1).
  Bindings keep list order, which is the order a `BoundFrame`'s values follow, and a sensor is bound once.
- **No pooling or mode field.** Pooling is fixed by receptor class (§3.2), so a field for it could only disagree
  with the class. A `single` class takes exactly one site.
- **`bindings_digest`** is the table document's `sha256/c14n-1:` digest.
- **Its format** is the declarative `binding table` v1 in `core/stimuli/schema.py`, held by others (the intent
  log carries it in a `join`), with a golden under `tests/fixtures/formats/v1/` and a gate-registry row. Its
  validation against the body refuses with `bindings_invalid`, a new refusal code.
