---
version: 1
id: O195
slug: sem-5a-code-round-replay-tail-producers-and-quiet-ticks
title: 'The SEM 5a code round: an uncheckable lane tail makes a replay inexact; producers follow the Topology requests laws declare; a tick opens the cell window only for a law that writes cells (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
amends:
- O191
---
**The SEM 5a code round: an uncheckable lane tail makes a replay inexact; producers follow the Topology requests laws
declare; a tick opens the cell window only for a law that writes cells (owner, 2026-12-17).** Source: the owner's
answers to the SEM 5a session on the code round's findings (`docs/design/reviews/sem_5a/code_*.md`), each the
recommended option. Stated in `sem_stimuli.md` §5, `boundaries.md` §6.3 and the field registry (`sim_core.md` §6).

- **1. The lane tail (Executor E2, Architecture A1, Wire W1, Determinism D1, Bio-faithful BF-1, Trust TB1).** Replay
  chains over the log's lanes, so the combined hash is compared on every published tick whenever the replaying world
  holds every lane the log lists under an equal key. When a log lane is missing or its key changed, the lanes that
  kept their keys can be compared only where `lane_chains` ride; the ticks after the last such line are unchecked,
  and the replay is inexact, naming the tick they start at. A difference found at a `lane_chains` line is reported
  as "by" that tick. This amends O191 item 3, whose rule for an unnamed difference stands.
- **2. Producers (Determinism D2, Executor E3).** Each law declares the Topology request kinds it may issue (the
  damage laws: destroy), and Physics refuses an undeclared one. A lane's `producers` closure treats a law that may
  request as upstream of every field Topology writes, so a damage law is upstream of every row that reads one. First
  put to the owner as "Topology reads `integrity`"; the author corrected that (Topology reads none: it applies the
  damage laws' requests) and the owner ruled this form.
- **3. Quiet ticks (Architecture A2).** A tick opens the cell window only when a record or a law that runs that tick
  declares a cell field among its writes; a per-tick law that writes no cell field leaves the tick quiet.
