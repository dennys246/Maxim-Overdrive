# 6.0b PR (4a), the composed window: delta 1, Architecture lens

Reviewed: `FOLD_DIFF.diff` (pre-fold tree to post-fold tree), read against the post-fold tree in this export. Tests
ran with the fuel-spec venv's interpreter, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, from inside the export.
Import proof: `simcore.__file__` resolved to `<export>/src/simcore/__init__.py`. Every mutation was reverted from
saved copies and checked with `cmp`.

## What I ran

- Baseline: `tests/test_fuel_objects.py tests/test_ownership.py tests/test_scene_fuel.py tests/test_scene_v1.py`
  gave 369 passed, 2 xfailed. `ruff check` on `fuel.py`, `test_ownership.py` and `test_fuel_objects.py` passed.
  `mypy` on `fuel.py` and `world.py` passed.
- `tests/test_records.py`: 111 passed, 1 failed. The failure is
  `test_lint_records_runs_alone_on_this_repository`, because `git ls-files` exits 128: the export is not a git
  repository. This comes from the environment, not from the fold. Rerun it in the worktree.
- M1: removed `self._open_draft().close()` from `FuelStore._close_window`. Both parametrisations of
  `test_a_draft_takes_no_append_once_its_window_has_closed` went red (2 failed, 81 passed). The A1 guard is real.
- M2: added a public `FuelStore.install(self, tables: Tables)` that swaps `_tables` and bumps the version outside
  any window. `test_fuel_objects.py` and `test_ownership.py` stayed green (201 passed). See N-A1.
- M3: reverted `_referenced` to match calls only. `test_the_token_scan_catches[bound]`, `[getattr]` and `[alias]`
  went red (3 failed, 115 passed). The A4 guard is real.
- M5: dropped `self._held` from `WindowOwner._refuse_a_second_owner`. The new
  `test_the_grid_refuses_a_second_holding_while_one_is_held` went red, and so did
  `test_the_grid_window_and_the_sources_window_share_one_owner`.
- Probes of `token_uses`:
  - `STATE = "constructed"` in `applier.py` is flagged as "reaches constructed" (see N-A2).
  - `def g(): return constructed()` in `world_of_inputs.py` is not flagged (see N-A2).
  - `s.writing(writer=None)` in `applier.py` is not flagged by `token_uses`. It is flagged by `window_openers`,
    because any `.writing` or `.holding` call outside `WINDOW_OWNERS` fails
    `test_only_the_named_owners_open_the_write_window`.

## Round-1 status (read from the tree)

| ID | Status | Reason |
|---|---|---|
| A1 | **fixed** | `FuelStore._close_window` closes the draft on every exit, whether it committed or rolled back. `FuelDraft.append` then raises `WindowClosed`. Tests cover both exits, and M1 turns them red. `admit` still works on a closed draft; it is a pure read, and the write is still refused. |
| A2 | **deferred** | Owner ruling O301, option (b). Trigger: PR (4b), when `imagine` first inserts fuel mid-tick. The checklist's "Mid-tick fuel" item names the readers and the real-path test. What is left is recorded below as N-A4: round 1 asked that a deferral also name `World.writing`'s yield change and the rewrite of the monkeypatched `_six_sticks_world` tests as 4b items, and neither is named. |
| A3 | **fixed** | `FuelStore` now derives from `WindowOwner[None]`, so there is one lifecycle. Its `_open_window`, `_prepare_commit`, `_roll_back` and `_close_window` cover what `drafting` did by hand. `window.py`'s "lives once" is true again. Leftover wording is N-A3. |
| A4 | **fixed** | `_referenced` matches attributes, names, aliases and exact string constants, not calls only. The bound, getattr and alias cases are planted in the test, and M3 turns them red. The any-one-owner non-vacuity check is unchanged, which round 1 accepted. The fix brought a new false-positive class and a widened owner set: N-A2. |
| A5 | **fixed** | The nested-world test says which lock refuses it. The new `test_the_grid_refuses_a_second_holding_while_one_is_held` exercises the grid's `_held` directly, and M5 turns it red. |
| A6 | **fixed** | The three items are relabelled "PR (4b)". O290's record is unchanged: it is not in the diff, and only the generated index row reads "live; amended by O301". O301 records that the limit closed. The remaining "PR (4)" mentions at checklist lines 338 and 380 belong to another step, and the one at 477 is history. |

## New findings

### N-A1 SHOULD-FIX `tests/test_fuel_objects.py::test_no_public_method_of_the_store_takes_a_draft`: O301's closure of O290's limit rests on a guard that checks a parameter's type name, not the store's writes

**Defect.** O301 says the store changes only inside `FuelStore.drafting`, "so code that keeps a store it built can
no longer change it outside a window the scans see". Today's code makes that true. But no check holds it:

- The structural test catches a public method only if one of its parameters is annotated `FuelDraft`.
- The ownership scans see the draft's callers, not writes to `FuelStore._tables` or `_version`.

**Verified (M2).** A public `install(self, tables: Tables)` that assigns `_tables` and `_version` outside the window
left all 201 tests in the two files green.

**Failure scenario.** PR (5), or the restore work (Dr3, Tr3), adds a convenience method that replaces the tables:
`reset`, `with_tables` or `install`, taking `Tables` or `Columns`. It reopens exactly the path O290 named, with no
token and no window. O301 is immutable and keeps saying the path is closed.

**Suggested fix (unverified).** Add an AST test over `fuel.py`: `self._tables` and `self._version` are assigned only
in `FuelStore.__init__` and inside `FuelStore._prepare_commit`'s `install`. Check it with M2.

### N-A2 NIT `tests/test_ownership.py::_referenced` and `OWNED_CALLS`: the string match flags any literal equal to an owned name, and the owner sets now include the defining module

**Defect.**

1. `_referenced` returns every `str` constant. Any `"constructed"` literal anywhere in `src/` would fail
   `test_only_each_writers_owner_narrows_claims_or_names_its_token`, whether it is a status word, a log message or a
   mapping key. "constructed" is an ordinary English word, so this is likely to happen. I verified it: a planted
   `STATE = "constructed"` is flagged.
2. To let `__all__` through, `constructed` and `check_documents` now list `simcore/core/world_of_inputs.py` as an
   owner. So a second internal caller inside that module, such as a helper that rebuilds a world, escapes Ar5's
   "the simulation's alone". I verified it: `def g(): return constructed()` in `world_of_inputs.py` is not flagged.
   The checklist's 4a entry still says the callers are held "to `Simulation`".

**Suggested fix (unverified).** Match a string constant only when it is the second argument of a `getattr` call, and
exempt the module's `__all__` assignment rather than the whole module.

### N-A3 NIT `src/simcore/core/window.py` and `src/simcore/core/fuel.py::FuelStore`: wording left from the single implementer, and an unbacked thread claim

**Defect.**

1. `window.py`'s module docstring still names `CellStore` as the window's owner. The four abstract methods'
   pragmas still say "the cell store implements it", but there are now two implementers.
2. `FuelStore`'s docstring says "one owner at a time, on one thread, as the grid's". Nothing in `WindowOwner` checks
   a thread, and the phrase "one thread" appears nowhere else in `src/simcore/core`.

**Failure scenario.** A reader takes the thread scope as enforced, and a later §4.1 thread check is added to the grid
alone because the docstring implies it already exists.

**Fix.** Name both implementers, and drop "on one thread" or cite where it is held.

### N-A4 NIT `docs/plans/checklists.md` (PR (4b) items): the A2 deferral omits the interface change

**Defect.** Round 1's condition for deferring A2 was that the 4b entry name two things:

- `World.writing`'s yield change: sources plus a draft handle, with `Simulation._run`'s unpacking and
  `apply_batch`'s parameters.
- The rewrite of the four tests that reach the draft by monkeypatching `FuelStore.drafting` (`_six_sticks_world`).

The 4a entry says only that the draft is handed "to no one yet", and no 4b item names either.

**Failure scenario.** 4b keeps the class-level monkeypatch because it still passes, and the composed window stays
proved through a patched method.

**Fix.** Add both to the "PR (4b), the world window's first writer" item.

### N-A5 NIT O301 and `docs/plans/checklists.md`: citations to files not in the tree

**Defect.** O301 cites `reviews/fuel_objects/window_4a_*.md`, and nothing in
`docs/design/reviews/fuel_objects/` matches it. The new checklist item cites `reports/round1_determinism.md`, a
scratchpad path that is not in the tree either.

**Failure scenario.** The decision records are immutable (records_layout §4). If the round's reports land under
another name, or do not land, O301's source citation is wrong for good.

**Fix.** Commit the round-1 reports under `docs/design/reviews/fuel_objects/window_4a_*.md` before hand-off, and point
the checklist at the committed determinism report.

## O301 against the code

- **W4 is accurate.** The public `draft` and `commit` are gone. The store's tables change only in `_prepare_commit`'s
  `install`, which runs only from `WindowOwner.writing`'s `else`.
- **The only way into that window is public `drafting`, plus the inherited `writing` and `holding`.** The inherited
  ones yield no draft, so they can change nothing. The opener scan sees them anyway.
- **`WINDOW_OWNERS` does name `FuelStore.drafting`.**
- **Ordering.** `World.writing` holds the fuel window around the grid's, and the sources commit after the fuel.
- **C1/A2 matches the checklist.**
- **O301 does not restate the design's contract.** fire_solid §1.1 states only "one owner, and a rollback across
  both". O301's "(one owner, commit or roll back)" is a gloss that points back to it. The fuel-after-cells order is
  stated only in code docstrings, which is right for a mechanism.
- **The claim that is not guarded** is the "can no longer change it" half (N-A1).

## Layer, contracts and size

- **The layer is right.** The window lifecycle stays in `window.py`, and the store keeps only its own commit and
  rollback.
- **Root cause.** Deriving from `WindowOwner` removes the duplicate lifecycle instead of documenting it.
- **Sizes are well under the limits.** `fuel.py` is 339 lines. `FuelStore` has 7 public names of its own, and 10
  with the inherited `is_writing`, `holding` and `writing`.
- **Rollback across the stores.** Composing them in `World.writing` still gives one rollback: a body or grid freeze
  that raises leaves `_prepare_commit` unrun for the fuel.

## Counts

BLOCKER 0, SHOULD-FIX 1 (N-A1), NIT 4 (N-A2 to N-A5). Round 1: A1, A3, A4, A5 and A6 are fixed. A2 is deferred by
O301 to PR (4b), with its residual as N-A4.
