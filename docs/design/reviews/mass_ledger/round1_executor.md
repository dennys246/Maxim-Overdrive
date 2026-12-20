# Mass ledger, round 1: Executor

Commit reviewed: `dfc76eea` (diff `origin/main...dfc76eea`, branch `phase1/mass-ledger`), with its two parent
records commits. Date: 2026-12-19. Reader: Executor lens (`docs/code_review.md`).

Environment: a `git archive` export of `dfc76eea` at `<scratchpad>/review/executor`, run with the worktree's venv
and `PYTHONPATH=<export>/src:<export>`. `import simcore` resolved to `<export>/src/simcore/__init__.py`, so every
run below exercised the export, not the worktree. Every mutation was restored, and each mutated file was diffed
against `git show dfc76eea:<file>` at the end (all identical).

## Findings

Counts: BLOCKER 0, SHOULD-FIX 1, NIT 2.

### SHOULD-FIX 1: the debris read gate never runs under any test, and it checks only one of the two fields it hands out

Location: `src/simcore/core/grid.py::MaterialGrid.debris`

The property's `if self._open or self._gate.narrowed: self._gate.require_read("debris_pool")` is a new trust check
(a narrowed law reads only what it declares, sim_core §5). Nothing in the suite reaches it:

- Tripwire: I replaced the `require_read` line with `raise AssertionError("M1 reached")` and ran the whole suite
  (`-n 8`): 12 failed, 9808 passed, the same 12 as the unmutated run, and `M1 reached` appears 0 times in the output.
  Every reader of `grid.debris` (`checkpoint.take`, `StateDigest.rest`, the tests) reads at rest, and
  `MaterialGrid.destroy` uses `self._debris` directly. So the changed line is uncovered (it counts against
  `diff_cover`'s 95%), and deleting the check turns nothing red (mutation M1 in the table below: 290 passed in
  the touched modules).
- The property returns both the pool and the air fill but asks only for `debris_pool`. Failure scenario: a future
  law that declares `air_fill` in its reads (and not `debris_pool`) is refused with `UndeclaredRead` for reading
  what it declared; one that declares `debris_pool` reads `air_fill` without declaring it, and
  `test_a_law_reads_and_writes_only_what_it_declares` would not notice.

Proposed fix, *verified* for the coverage half: add a row to
`tests/test_laws.py::test_a_law_reads_and_writes_only_what_it_declares` beside the `regions` row,
`(lambda g: g.debris, UndeclaredRead, "'debris_pool'")` with id `"debris"`. I ran it in the export: it passes on
`dfc76eea` (9 passed) and goes red when the `require_read` line is deleted (`FAILED ...[debris]`). Requiring
`air_fill` too (or splitting the property into two reads) is *unverified*.

### NIT 1: the rollback test has no precondition that the rolled-back tick destroyed anything

Location: `tests/test_debris.py::test_a_rolled_back_tick_books_nothing`

It asserts `grid.debris == before == _empty()`. If a later change to `damage.loads` or the scene made `STRIKE` at
the wall destroy nothing in tick 5, the pool would stay empty with or without the rollback and the test would pass
without reaching its bar. Today it does reach it: dropping the debris from `CellStore._roll_back` (M4) turns it red.
The sibling `test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused` already guards its precondition
with a `RuntimeError`; the same check here (say, that the strike on an unmutated copy destroys concrete, or that
the strike's `Changes` held a `Destroy`) would keep it honest. *Unverified*.

### NIT 2: the commit's guard-proof counts leave out the property test

Location: commit message of `dfc76eea`, "Guards proven by deletion".

- "destroy books nothing: all 12 cases of test_destroyed_mass.py red": with the booking dropped (`_ = booked(...)`,
  M12) 13 cases of that module go red by default (the 12 parametrized cases plus the Hypothesis property at
  0.2 m), and `test_debris.py`'s checkpoint test too: 14 red.
- "air_fill's J dropped: the 6 heat cases red, the 6 mass cases still pass": I count 7 red (the 6 plus the
  property) and 6 passing (M13).

The guards are stronger than claimed, not weaker; only the numbers are off. No fix needed beyond the message.

## What I checked

### Tests in the export

- Touched modules (`test_debris`, `test_destroyed_mass`, `test_checkpoint`, `test_fields`, `test_ownership`,
  `test_laws`): 228 passed, 1 skipped (the property at 0.1 m, tier-gated).
- `MAXIM_OVERDRIVE_ALL_TIERS=1` on `test_destroyed_mass` and `test_debris`: 19 passed; the property takes 0.71 s,
  1.03 s and 6.84 s at 0.2, 0.1 and 0.05 m (the commit says 1.1, 1.3 and 15 s; faster here, not a concern).
- Full suite, `-n 8`: 12 failed, 9808 passed, 61 skipped, 9 xfailed. Of the 12:
  - the three the commit names fail for the reason it gives: `test_tick_digest.py`'s golden bytes,
    `test_intent_log.py`'s header golden (`intent_log_header.json`), and `test_replay.py`'s committed golden
    (`Refused: the replay's world is not the log's: registry`);
  - the other nine are artefacts of the export, which has no `.git`: `test_validation` (two), `test_lint_ids`,
    `test_lint_standards::...marker_exemption`, `test_records::...runs_alone`, three in `test_tooling_config` and the
    specgen1b frozen-tree test all fail on `git ls-files` exiting 128 or on the excluded sealed set. I did not run
    them in the worktree (outside my brief), so the lint and records checks on this commit are unverified by me;
    the author's gate run must show them.

### Measured numbers in the commit messages

`<scratchpad>/exscripts/measure.py` reruns the fire case (500 kW, 180 s) and reads the pool and fill:

| spacing | pool J | air fill | air-fill cells | closure (relative) | wall time |
|---|---|---|---|---|---|
| 0.2 m | 30.972 MJ | 36.62 kJ, 0.0672 kg | 7 | -2.4e-16 | 0.40 s |
| 0.1 m | 81.939 MJ | 96.88 kJ, 0.1632 kg | 136 | 0 | 1.09 s |

These match the commit (2.4e-16 and 0; 0.38 s and 1.05 s), the known gap
`a-destroyed-cell-fills-with-air-at-the-solid-s-temperature` (36.6 kJ / 0.067 kg / 7 cells; 96.9 kJ / 0.163 kg /
136 cells; 30.97 and 81.94 MJ) and O250 (30.94 MJ = 30.97 MJ less the 0.037 MJ air fill).

Fuzz reach at 0.2 m: I logged every `MaterialGrid.destroy` that destroyed cells (a file write in `destroy`, which
leaves the test's source and so Hypothesis's derandomized examples unchanged) while the property ran: 10 distinct
grids destroyed something, 6 of them both wood (id 4) and concrete (id 1); 19 destructions in all, 7 of them the
fire's 7-cell bite and 12 by strike. That is the commit's "10 of 12, 6 wood and concrete, 7 by fire and 12 by
strike".

### Mutations (each restored)

Run over `test_debris`, `test_destroyed_mass`, `test_checkpoint`, `test_simulation`, `test_tick_digest`,
`test_replay` (and `test_fields`, `test_ownership`, `test_laws` for M1 and M2). The two golden failures that
appear in every row are the pre-existing digest break and are not counted as the mutation's.

| id | mutation | result |
|---|---|---|
| M1 | `debris`: drop `require_read("debris_pool")` | nothing red (SHOULD-FIX 1) |
| M2 | `destroy`: drop `"debris_pool", "air_fill"` from `_require_edit` | nothing red; see below |
| M3 | `StateDigest.rest`: drop the `air_fill` member | `test_a_checkpoint_carries_..._refused` red |
| M4 | `_roll_back`: keep the debris instead of restoring it | `test_a_rolled_back_tick_books_nothing` red |
| M7 | `checkpoint.take`: hand an empty pool and fill | the debris checkpoint test and 6 restore tests red |
| M8 | `field_version`: a constant key for the two pool fields | the debris checkpoint test and 6 restore tests red |
| M9 | `Checkpoint.world`: drop `debris=` | same 7 red as M7 |
| M10 | `booked`: air fill's J at the solid's rho_cp | hand test, 6 heat cases and the property red |
| M11 | `destroy`: book the cells at 0 °C | 6 heat cases and the property red |
| M12 | `destroy`: books nothing | 13 of `test_destroyed_mass` and the debris checkpoint test red (NIT 2) |
| M13 | `booked`: air fill's J not added | 7 heat cases red, 6 mass cases pass (NIT 2) |

M2 is not a finding: `Gate.require_editor` already admits only Topology, and the registry names Topology a writer
of both fields, so the two `require_writer` calls can't fail on any reachable path. They would bite only if the
registry dropped Topology from those fields, which the existing `material`/`integrity` checks share as a pattern.

### Code read on the shipped path

- `Simulation.step` → `damage.loads` / `damage.thermal` emit `Destroy` → `topology.apply` (Topology narrowed,
  reads unrestricted) → `MaterialGrid.destroy`, which reads the hit cells' material and temperature before
  `_set_cells`, books through `debris.booked`, and sets `_edited`, so the batch bumps `topology_version`, which
  is the key `field_version` gives both pool fields; a destruction always moves the digest key (M8 shows the key
  matters).
- `booked`: `np.bincount` with `minlength=len(pool.kg)`; the pool's length is `max(by_id) + 1`, the same `n` as
  `MaterialTable.rho_cp`, so the `zip(strict=True)` calls can't raise for a grid's own table. The air-cell refusal
  is tested (`test_an_air_cell_never_reaches_the_debris_pool`). The `else 0.0` density branch for gaps in the ids is
  unreachable with the shipped table (ids 0 to 5) and harmless.
- Rollback: the frozen pair is saved by reference in `_open_window` and restored in `_roll_back` (M4).
- Checkpoint: `take` reads at rest; `Simulation.restore` rebuilds the members and refuses a pool or fill that
  differ (test plus M3, M7, M9).
- Other paths that turn solid to air: only `destroy`. `imagination` refuses air objects; runtime `paint` can't be
  asked for air.

Not checked: the design-document edits and records (other lenses), the import-linter and lint scripts in a git
tree,
and the digest scheme's version number, which the roadmap row and O236/O251 record as open until the merge order
against 5b's code is settled.
