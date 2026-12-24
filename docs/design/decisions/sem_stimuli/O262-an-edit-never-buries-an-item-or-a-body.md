---
version: 1
id: O262
slug: an-edit-never-buries-an-item-or-a-body
title: 'A topology edit that would bury a resting item or block a standing body is refused (owner, 2026-12-22).'
date: '2026-12-22'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §5.2
---
**A topology edit that would bury a resting item or block a standing body is refused (owner, 2026-12-22).** Source:
the owner, relayed by the coordinating session ("agreed with your recommendations"). The coordinator recommended B
over the author's A, which was to rest an engulfed item on its solid's top. The body half is the coordinator's go,
under the same principle, and the owner was told and may overrule it. Found building 5b PR (3a): a 0.4 m concrete
plinth imagined over the alley's extinguisher left it at 600, 500 and 450 mm at 0.2, 0.1 and 0.05 m, inside the
plinth, whose top is 800 mm. `bodies.md` §5.2's "first solid cell at or below it" was the cell that held it. A box
imagined over a standing body was accepted and stranded it.
- **R1.** An `imagine` is refused `space_taken` if its cells would hold a resting item's point (a point on a cell
  face is the cell above's, as resting reads it), or would block a body that stands free now, by tile §2.3's predicate
  in the body's posture. Every grid makes one decision when the authored faces fall on cell faces
  (`tests/test_rest_cross_grid.py`).
- **R2.** Only `imagine` needs it. Construction rests items and checks spawns after its geometry and refuses either
  inside a solid. Strike and destroy only remove material. Held items go with their bodies.
- **R3.** It reuses `space_taken`, whose meaning ("that space is occupied") covers it; refusal codes are append-only.
  No body or item is pushed aside: there is no displacement rule.
- **R4, where the check sits.** `imagination.judge` stays grid-only, so the spec generator's scorer can call it on a
  bare grid through `validate`. The check, `body.stage2.room_for`, runs in the applier's imagine path after `judge`,
  inside the step's window, against the tick's body drafts. An imagine reaches cells only through both, in that order.
