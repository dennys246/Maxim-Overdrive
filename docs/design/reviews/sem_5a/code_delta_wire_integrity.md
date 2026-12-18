# SEM 5a code round, delta round 2: Wire integrity

Scope: `cd165af..078f79a` (fold 10ebea5, golden re-record 078f79a), commit messages, README "The code round's fold",
O195, and the docs the fold edits. Probes ran on a `git archive 078f79a` export with `PYTHONPATH` at the copy
(`<scratchpad>/delta2_wire/`). The six touched test modules pass there (test_sem_lanes, test_intent_log, test_replay,
test_fields, test_simulation, test_formats: 2793 passed). **New findings: 0 BLOCKER, 0 SHOULD-FIX, 4 NIT.**

## Status of my original findings

| Id | Status | Evidence from the tree |
|---|---|---|
| W1 | **fixed** | `replay._Lanes` chains over the log's kept lanes; `lanes_unchecked_from` feeds `exact`. My original probe (`e1_kept.py` case 2: `b` re-keyed, `a` nudged from tick 5, 50 ticks) now gives `exact=False, lanes_unchecked_from=2`. Extra probes: 150 ticks with `a` nudged from 50 gives `lane_difference=101, lanes=('a',), unchecked_from=102`. A 101-tick log ending on the interval line, `a` clean, gives `exact=True`. Log `a` replayed on a world with `a`+`b` and `a` nudged gives `lane_difference=4` (the combined hash over the log's lanes only). Tests: `test_sem_lanes.py` lines 288, 296, 303. |
| W2 | **fixed** | `intent_log._check_lanes` in `Header.read` refuses reordered, repeated and `[]` lanes (`bad_shape`). Cases 3, 3b and 4 of my probe are now refused at line 1. Parametrised test `test_sem_lanes.py:323`. The writer goes through `Header.read` too (`header_of`), so writer and reader share one form. `boundaries.md` §6.3 now says "once, in name order". |
| W3 | **fixed** | `_Lanes.named` is a set that collects every name; case 1 (`a` from 3, `b` from 150, 210 ticks) now names `('a', 'b')`. The `Replay` docstring and §5 ("names every lane whose `lane_chains` differ") match. |
| W4 | **deferred** (NIT, author's call): trigger "the renderer's, at the next format bump" (README). Accepted. |
| W5 | **fixed** | `recorder.header_of` refuses a header past `MAX_LINE_BYTES` (`over_budget`) before any line is written; `test_a_header_line_past_its_budget_is_refused_before_it_is_written`. The gate row is now `meets`, and the `MAX_LANES` comment no longer makes the false size claim. |
| W6 | **partly fixed; comment half open, unrecorded** | The commit-message half is corrected in the README ("Author's corrections to two commit messages"). `intent_log.py::VOCABULARY` (line 57) still says "the record kinds log v0 carries", although v1's `Header.read` holds v1 logs to it too. W6 appears in neither "Folded" nor "Left as NITs". |
| W7 | **fixed** | `host-reaches-no-maxim` lists `intent_log_v0`, `lane_chains` and the new `log_step`. |
| W8 | **deferred** (NIT): trigger "the agent line, the first host that restores rows" (README, with D6). Accepted. |

## Claims checked against the tree

- **Golden re-record (078f79a):** "its header line alone changes". True: of the old and new `v1/alley.log`, only line
  1 differs, and in the header only `world.registry` moved (`b7310a…` → `fc6bdef…`). `formats/v1/intent_log_header.json`
  moved the same way.
- **E5, known gap:** reproduced on this arm64 Mac (numpy 2.5.5). `record_golden()` against the committed v1 golden
  differs in line 1 (`environment` only) and in tick 3's line, and nowhere else. "x86 dispatch and ubuntu-version are
  unmeasured on v1" is stated honestly.
- **BF-3 (`contact_exchange` saved and digested):** the flags and `fields.md` match. No tick digest moved, because
  `tick_digest` digests `cell_fields()` only, which excludes reserved fields. That is the same pattern the reserved
  fuel tables use.
- **`fields.md`:** the new "may request of Topology" table matches `fields.REQUESTS` and is rendered by `render()`.
- **`log_step.py` move:** the code is byte-identical to the deleted block. Every importer (recorder, replay, tests) was
  updated, and the gate rows moved with it.
- **Lesson 74:** "five of six lenses" is right. The tail finding was E2, A1, W1, D1 and BF-1; TB1 is the header-order
  finding (see N-3).
- **sem_stimuli §5:** "int64 counts of the row's quantum, ties to even" matches `lanes._quanta`. "reads, writes and
  Topology requests" matches `lanes._writes`.
- **A2:** `Simulation._ticking_cells` and `Physics.run_tick(cells=)` match the commit. A per-tick law's undeclared
  request is still refused on the `cells=False` path (`_declared`).

## New findings

### N-1 NIT: `src/simcore/host/replay.py` (module docstring) and `Replay` (`lanes_unchecked_from`'s docstring): the claim is wider than the code when no log lane keeps its key

The module docstring says "when lanes changed, the ticks after the last `lane_chains` line are unchecked, which makes it
inexact too". The field's docstring says it is "the first of the ticks no lane comparison reached". In code,
`_Lanes.compare` sets `unchecked_from` only `if not self._whole and kept`, so a log whose every lane changed key or is
missing compares no lane on any tick and still reports `lanes_unchecked_from=None`.

**Failure scenario (probe `d2.py`, cases 7 and 8):**

- A 30-tick log with lane `b` alone, replayed with `b` at `derivation_version=1` and nudged from tick 3: `exact=True`.
- The same log replayed on a world with no rows: `exact=True`, `sem=('lanes.b',)`.
- Add a clean, unchanged lane `a` to the 50-tick case (2c): the result becomes `exact=False, unchecked_from=2`.

So the verdict gets better as fewer lanes are kept. The code matches O195 item 1 read literally, which speaks of "the
lanes that kept their keys". With no kept lane, the replay falls back to O191's "else reported" in `sem`. The two
docstrings say otherwise, and a consumer that reads only `exact` would take a world that can't produce the log's only
lane as exact.

Fix, unverified: either narrow both docstrings to "ticks the kept lanes' comparison didn't reach", or put the
zero-kept case to the owner. Review doesn't pick between them.

### N-2 NIT: `docs/design/decisions/boundaries/O195-*.md` item 3: "leaves the tick quiet" contradicts the code's meaning of quiet

Elsewhere in this repo a quiet tick is one with "no window, no frame" (`Simulation.step` docstring; tile_and_client §4).
With any per-tick law, `runs` is True on every tick: the tick opens a window (`cells=False`) and publishes a frame. The
code and its test are right ("opens no cell window"); the decision record says something different. Item 3 also omits
that a per-tick law the registry lets request edits opens the cell window too (`_ticking_cells`, which the commit and
the test state).

Failure scenario: a reader building 5b's first per-tick law from O195 expects no frames on such ticks and gets one every
tick. Fix, unverified: reword item 3 to "copies no cell", and add the request clause.

### N-3 NIT: README fold notes, commit 10ebea5, and O195 item 1 attribute TB1 to the lane-tail root

TB1 is the header-order finding (`code_trust_boundary.md` TB1: `Header.read` and `_Lanes.__init__`), which is folded
under W2. It is listed twice: once in "E2, A1, W1, D1, BF-1, TB1 (one root)" and once under the W2 header item. Lesson
74's "five of six" is the correct count, so the record and the lesson disagree. A reviewer setting TB1's status from
the README would look for it in the wrong place.

### N-4 NIT: `src/simcore/core/topology.py::kind_of`: the catch-all names any non-`Destroy`, non-`Paint` request `name_region`

`kind_of` is the one mapping from `Request` to `fields.REQUEST_KINDS`, which `physics._declared` refuses against.
Nothing ties `REQUEST_KINDS` to the `Request` union: `test_fields` checks only that `REQUESTS` is a subset of
`REQUEST_KINDS`, and no test calls `kind_of` on `Paint` or `NameRegion`.

Failure scenario: a fourth request type joins `Request`, and a law registered for `name_region` may then issue it
unrefused. Fix, unverified: an explicit `isinstance` for each type and a raise on anything else, plus a test that maps
each member of the union to a distinct `REQUEST_KINDS` entry.

## Contract ownership

The fold adds a per-law registry table, `REQUESTS`, read by `physics`, `simulation` and `lanes`. `sim_core.md` §6 calls
the registry code-primary, so the code plus `fields.md` is its owner, and O195's corrected "Stated in … the field
registry (`sim_core.md` §6)" holds. §6's list of the registry's columns does not name the new table. That is worth
folding at 5b, when §6 is next edited, but it isn't a second owner, so no finding is raised.
