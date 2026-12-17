---
version: 1
id: O191
slug: sem-5a-intent-log-v1-per-lane-entries-and-the-slot-policy
title: 'The SEM 5a half: intent log v1 with per-lane entries, a combined lane chain per tick and per-lane chains at an interval; unbound lanes reported, bound lanes refused; a test row with probe sites (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
amends:
- O152
---
**The SEM 5a half: intent log v1 with per-lane entries, a combined lane chain per tick and per-lane chains at an
interval; unbound lanes reported, bound lanes refused; a test row with probe sites (owner, 2026-12-17).** Source: the
owner's answers to the SEM 5a session's questions, each the recommended option: the opening batch (`sem_5a_half.md`
items 2 and 3, and the version clash with the merged 5b design) and a second on the contract round's findings
(`docs/design/reviews/sem_5a/`). Stated in `sem_stimuli.md` §5, `boundaries.md` §6.3 and `sim_core.md` §14.
- **1. The version.** 5a takes `intent log` v1, with a v0 migration. `bodies.md` §6.1 and §12 claimed v1 for 5b and
  are corrected to v2, a v0 log being refused by its vocabulary, not its format version; `sim_core.md` §14 is
  corrected in place with the tick line's new members, outside the brief's list (owner, same day).
- **2. Per-lane typing.** The header's `lanes` becomes per-lane entries (name, `derivation_version`, producers),
  compared by name. First ruled as every lane's chain on every tick line; the second batch amends that (the
  Determinism lens's cost finding): published tick lines carry `lanes`, one hash of all chains, and `lane_chains`,
  each lane's chain, rides a segment's first published line and then one at least 100 ticks after the last.
- **3. The slot policy.** A lane changed or on one side only is reported when no NPC bound it and refused when one did,
  amending O152 (2) for bound lanes; an equal key with differing chains makes the replay inexact, naming the lane and
  tick, refused when bound. A difference no `lane_chains` names counts as bound when any lane in the log is (third
  batch, after the delta round: the interval can leave a lane unnamed). The refuse side waits for `phase1/agents`.
- **4. A test row with probe sites** (second batch; the round's BLOCKER that no lane could exist without an NPC):
  a test-only row over probe points in metres, fixed at construction. Shipped worlds build no rows.
- **5. The other slots** (second batch): judged through the lane keys that hold them, else reported; a `constants`
  member that shapes world state joins the world part once it has a source; law versions stay `laws`.
- **6. Edits outside the brief's list** (second batch): the 5b, imagination-budget, chemistry v1 and 6.1b briefs,
  `contracts.md` and the cross-environment replay known gap.
