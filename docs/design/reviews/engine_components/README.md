# The engine-components review (`phase1/engine-components-note`, PR #126)

The review of `docs/plans/engine_components_note.md`, its roadmap section, OD-C17 and decisions O161 and O163.
Docs only: no `src/`, `tests/`, `data/` or `client/` change. The note makes claims about the code and about Maxim,
so it gets a round (`docs/code_review.md`, "A docs change that says something works").

## Lenses

Executor, Architecture and Wire integrity, plus Bio-faithful integration (the mental map, navigation, the NPC
harness), Trust boundary (the editor writes world documents) and Client and rendering (the editor plugin, audio,
far tiles). Each lens's report is kept verbatim beside this file as `round1_<lens>.md`.

## Round 1 (base 20492e9, head 5a2b2b6)

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 7 | 4 |
| Architecture | 1 | 7 | 1 |
| Wire integrity | 0 | 4 | 5 |
| Bio-faithful integration | 0 | 5 | 3 |
| Trust boundary | 1 | 5 | 3 |
| Client and rendering | 0 | 9 | 6 |

Three findings undid premises of O161 (A1/E7/SF7 far tiles, BF1/E6 the mental map, T1/E3 the editor's checks), and
BF2 found a new divergence. The owner ruled each after the round (O163). The author folded every finding in one
commit; its message lists each finding with what was done.

## The stop rule

- One delta round reads the fold's diff only, with all six lenses, since every lens's
  findings changed the text. It sets each round-1 finding's status (O25): fixed, deferred (with its trigger),
  rejected (with a reason) or open.
- A BLOCKER the delta round finds goes to the owner, not to another round.

## Delta round (fold 18dff99 against 5a2b2b6)

Three readers, two lenses each; reports `delta_<lens>.md`. No BLOCKER. Statuses the reviewers set for round 1:

| Lens | Fixed | Open | Deferred | New SHOULD-FIX | New NIT |
|---|---|---|---|---|---|
| Executor | 10 | 1 (E6) | 0 | 1 | 2 |
| Wire integrity | 7 | 1 (W6) | 1 (W9) | 1 | 1 |
| Architecture | 8 | 1 (A6) | 0 | 4 | 3 |
| Bio-faithful integration | 5 | 3 (BF3, BF4, BF7) | 0 | 2 | 3 |
| Trust boundary | 6 | 3 (T2, T5, T9) | 0 | 2 | 2 |
| Client and rendering | 13 | 2 (SF2, SF8) | 0 | 2 | 2 |

Under the stop rule no round follows. The author folded every open finding and every new SHOULD-FIX in one commit,
whose message lists each; those statuses are the author's, not a reviewer's. W6 (the 100 ms buffer restated as a
citation) is left as a NIT. W9 is deferred by its reviewer: the OD-C18 link waits until the second of #125 and #126
merges.

At the merge of main after #124 and #125 (2026-12-12), W9's deferred half fired: OD-C17's row now points to OD-C18 (author's fold, unreviewed).
