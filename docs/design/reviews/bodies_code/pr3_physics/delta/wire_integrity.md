# Wire integrity, delta round: 5b PR (3a) fold, 5bbb6b2c..a581d600

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, the whole `fold.diff`, with closer reading of `boundaries.md` §6.3,
`tile_and_client.md` §2.3 and §5, `bodies.md` §3.2 and §8.2, `sem_stimuli.md` §2.2 and §4.1, the `fields.py`,
`checkpoint.py`, `imagination.py`, `walk.py`, `scene.py`, `applier.py`, `held.py` and `spikes/specgen/burn.py` hunks,
`gate_rows_bodies.py`, `lint_need_names.py`, `checklists.md`'s new "Deferred from PR (3a)" block, O261, O263 and
O266. I also read my round-1 report and `fold.md`. Searches were `grep -rn` over `tree/`.

Ran, in `work-wire_integrity/` (I checked that the import path is the copy):
- **The goldens.** I pulled the old and new line 1 of `tests/fixtures/formats/v2/intent_log_header.json` and
  `tests/fixtures/replay/v2/alley.log` out of `fold.diff` and diffed them key by key. In both files exactly one value
  moved, `registry` (`cbdce645…` → `91f3eed7…`). Substituting the old digest into each new line makes it
  byte-identical (`cmp`) to the old line. `fold.diff`'s hunk for `alley.log` changes only line 1, and the file has 106
  lines (the header plus 105). The claim "only the header's registry moved; the 105 tick lines are unchanged" holds.
- **Why the registry moved.** A probe recomputes `Simulation.identity`'s `registry` digest from the fold's
  `fields.FIELDS`, `INPUTS` and an empty `NeedRegistry`, and gets `91f3eed7…`, the new golden. The same probe with
  `held_type` and `held_charged` appended as they were gets `cbdce645…`, the old golden. So the digest moved only
  because O263 R2 removed those two rows. No other registry content changed.
- `pytest tests/test_replay.py test_intent_log.py test_tick_digest.py test_need_run.py test_checkpoint.py
  test_fields.py test_formats.py test_readme.py test_bodies_guards.py test_need_laws.py`: 3871 passed, 1 skipped, so
  the re-recorded goldens replay on this machine. I can't check the Linux recording ("twice, byte-identical, 218
  passed") here.
- `burn.check_engine()` on the fold's tree returns `c6d4f10`.
- I ran no plants, so there is nothing to restore. The copy's only addition is `_probe/`.

## Status of round-1 findings (Wire integrity)

| Id | Status | Reason |
|---|---|---|
| W1 spike engine check crashes on `needs=` | fixed | `burn.lit` passes `NeedRegistry(tick_us=CONFIG.tick_us)`; `check_engine()` returns `c6d4f10`, so the M5 golden still matches |
| W2 tile §2.3 still says 50 mm samples | fixed | §2.3 now says: a grid per (height, step), "a leg is open iff its footfalls are (O266)", and pruning by footfalls. The 2 mm minimum is in `bodies.md` §3.2. Outside historical records and reviews, no live text says `sample_mm` or "every ≤ 50 mm". O266 now records the ruling. |
| W3 need files' digest has two owners | fixed | §6.3 reads "the registry (need and coupling files included)" and drops them from the content list, which matches `Simulation.identity` and O261 R3 |
| W4 `held_type` and `held_charged` have no producer | fixed | O263 R2 removes both rows, `fields.md` is regenerated, `held_rows.py` is gone, and the `APPLIER` comment now names only join and leave. The trigger to restore them is in `checklists.md` (PR (4)). The removal is the only reason the registry digest moved (probe above). `sem_stimuli.md` §2.2 still states the rows as frozen v1 contract. That is acceptable: it is the contract PR (4) builds, and a stimulus row reading them now fails loudly as an unregistered field. |
| N1 checkpoint comment | fixed | it now reads "members 6 to 9's state, with the need registry" |
| N2 `validate` docstring | fixed | `validate` names `room_for` and O262. I accept leaving the spike's line as it is: it already says "in an empty scene", where `room_for` has nothing to refuse. |
| N3 `space_taken` field as a one-bit oracle | deferred | the reason and trigger ("the first receipt for `imagine` that depends on its target") are in `checklists.md`'s 3a block. I accept it, since no receipt reaches an NPC today. |
| N4 64-law header cap | deferred | the trigger, PR (4) (refuse at registration), is in `checklists.md`. I accept it: the refusal stays loud at the first log. |

## New findings in the fold

BLOCKER 0, SHOULD-FIX 0, NIT 1.

### NIT-1: `docs/design/tile_and_client.md` §2.3 and the 6d bullet: word-budget cuts dropped a quantity and three "(derived)" tags

To get §2.3 to 5220 words, the fold cut "1.0% slow (derived)" from the direction bullet, "(derived)" from "36 B per
actor", and the first "(derived)" from the 6d char-oxidation `h_m` figure. No rule went. The 1.0% follows from the
numbers that remain, (98, 98) against 140 mm, and nothing in `src/` or `tests/` cites it (grep). However, those tags
were how a reader told a derived figure from a measured or cited one.

**Scenario:** someone reviewing a future change to the bodies table's row size reads "36 B per actor" as a measured
budget and asks for a measurement, not a column sum.

**Fix (unverified):** none needed for this PR. If the budget allows later, restore "(derived)" on the 36 B figure.

## Checked in the fold, no finding

- **`walk.WalkGrid.build`:** the only semantic change is that a leg toward a node that isn't free, or that lies off
  the grid, is now False. `astar` already skips those (it requires `self.free[n]`), so plans are unchanged. That
  agrees with the 105 unchanged tick lines. The new `grid_points` counter stays out of `planning()`, so
  `WorkCounters` and replay don't see it. `ok` is read only when a leg has footfalls, and in that case `points` is
  non-empty.
- **`imagination.Judged.cells`:** the mask is read-only and has `compare=False`. `Judged` is never persisted or sent
  on the wire. `requests` names the same union as before, and the test run passed.
- **`scene._check_items` half-open:** an item exactly on the far face was refused nowhere before, and it crashed any
  imagine (Trust SF-1). No shipped scene has items (grep), so no data file or golden moves. This narrows the reader
  without a version bump. I accept that, because the value it now refuses never worked.
- **Gate rows** for `NeedRegistry` and `initial_values` point at `tests/test_need_laws.py`, which the run above
  exercises. `lint_need_names` accepts `period.ticks`, which matches `registry.PERIOD`.
- **Doc edits:** `sem_stimuli.md` §4.1 points to O263 for proration, and `boundaries.md` §6.3 matches the code. The
  BoundFrame cut ("adds no loss") loses no rule, since "the only loss is §4.3's coalescing" still states it.
- **Decisions index:** it lists O263 and O266, and O261 is marked "amended by O263". O261's own R6 text still names
  `held_rows.pays`. That is acceptable for an append-only record whose amendment the index links.
