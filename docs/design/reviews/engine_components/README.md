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
