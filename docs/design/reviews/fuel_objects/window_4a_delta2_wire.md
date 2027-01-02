# 6.0b PR (4a), the composed window: delta 2, Wire integrity

Reader: Wire integrity. I read `FOLD2_CODE.diff` and `FOLD2_DIFF.diff` in my own export (`exp_wire/`) and checked them
against the post-fold tree. I did not read or search anything under `spikes/specgen1b`.

## Status of delta 1's findings (read from the tree)

| ID | Status | Evidence |
|---|---|---|
| N1 | fixed | Ten reports are now committed under `docs/design/reviews/fuel_objects/`: `window_4a_<lens>.md` and `window_4a_delta1_<lens>.md` for five lenses. O301's `reviews/fuel_objects/window_4a_*.md` now matches files, and the findings O301 names resolve: W4 is at `window_4a_wire.md:92`, C1 at `window_4a_concurrency.md:46` and A2 at `window_4a_architecture.md:53`. The checklist now cites `reviews/fuel_objects/window_4a_determinism.md`, which exists, and `reports/round1_determinism.md` is gone. N4 below is a small remainder about which of the two determinism reports the checklist should cite. |
| DD1 | fixed | DD1 is the same defect as N1, and the same evidence applies. Both citations resolve, and they now agree on where the reports live. |
| N2 | fixed | `fuel.py::FuelStore`'s docstring now reads "…as the grid's; nothing checks the thread, and the simulation steps on one." The second half is true: the only thread in `src/` is `agent_channel`'s stderr drain, and it never steps the world. |
| N3 | fixed | `OWNED_CALLS` is now `{"simcore/core/simulation.py"}` for both `constructed` and `check_documents`. `_exported` stops a module's own `__all__` strings from counting as a reach. The `definer` plant, which makes `world_of_inputs.py` call `constructed`, is caught. I also removed the exemption as a mutation: `test_only_each_writers_owner_narrows_claims_or_names_its_token` went red, so the exemption is exercised and not dead. The checklist's "to `Simulation`" is now the scan's rule. |

The author's other two items:

- **The refusal names its owner** (`WindowOwner._refuse_a_second_owner`: `f"{type(self).__name__}'s write window is
  already open: …"`). `grep -rn --exclude-dir=specgen1b "the write window is already open"` over src/ and tests/ finds
  nothing. The only hit anywhere is a quotation in the committed `window_4a_delta1_executor.md`, which records
  history and is correct as it stands. Every `match=` in the tests either uses the shared suffix "one owner at a
  time" (`test_fuel_objects.py:333`, `test_ownership.py:144, 259, 263`) or the new owner-specific prefix
  (`test_ownership.py:686, 693`). No host or protocol path catches `WindowClosed` and shows its text to a client, so
  no wire text changed.
- **The AST test** `test_the_stores_tables_and_version_change_only_in_its_commit`. I checked that it can fail. A
  private `_swap` with `setattr(self, "_version", 7)` turned it red, and so did a public `bump` doing
  `self._version += 1`. One route escapes it (N6).

## New findings

### N4 NIT: `docs/plans/checklists.md`, the entry "PR (4b), the world window's first writer", cites the probe's prose, not its code

The entry says "its reader's probe, `reviews/fuel_objects/window_4a_determinism.md`, is a verified candidate". That
round-1 report describes the probe only in prose (item 5), written against the code before the fold, and it says
the code was "written and then removed from my export". The code for the folded tree is in
`window_4a_delta1_determinism.md`, in the section "The probe, for 4b". That section also says "4b should replace
`_plant` with a real `imagine` record".

Failure scenario: 4b follows the citation, finds a description but no code, and rebuilds the probe from the prose. The
checked code sits in a file the checklist never names. The citation resolves, so this is a NIT.

Fix (unverified): cite `reviews/fuel_objects/window_4a_delta1_determinism.md` ("The probe, for 4b"), or cite both
reports.

### N5 NIT: fold citations `(delta 1, N1)`, `(delta 1, N2)` and `(delta 1, N-A2, N3)` point at more than one finding

- `src/simcore/core/fuel.py::FuelStore` cites "(delta 1, N1)" for the inherited `writing` and `holding`.
- `tests/test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too` cites "(delta 1, N2)" for the refusal
  that names its owner.
- `tests/test_ownership.py::_exported` cites "(delta 1, N-A2, N3)".

Only the Architecture report prefixed its IDs (N-A…). N1 exists in the Concurrency, Executor and Wire delta-1
reports, and N2 and N3 each exist in the Executor and Wire reports. The intended findings are Concurrency N1 and
Executor N2. Wire's N1 is the dangling citations and Wire's N2 is the thread wording, so both would mislead a reader.

Failure scenario: a reader follows `fuel.py`'s "(delta 1, N1)" to `window_4a_delta1_wire.md` and finds an unrelated
finding about review citations.

Fix (unverified): qualify each ID with its lens, for example "(delta 1, Concurrency N1)" and "(delta 1, Executor N2)".
These are code comments, not decision records, so they can still be edited.

### N6 NIT: `tests/test_fuel_objects.py::_store_state_writes` does not see a keyword-named write

The scan catches a `Store`-context attribute and a string constant equal to `_tables` or `_version`. It does not catch
a keyword argument with that name. A method `def _sneak(self, t): self.__dict__.update(_tables=t)` added to
`FuelStore` left the test green (mutation M4 below). Writes from outside the class are covered another way: ruff's
`SLF001` applies to `src/`, so `store._tables = …` anywhere else in `fuel.py` is a lint error.

Failure scenario: this is unlikely to happen by accident. The test's docstring claims "a method that replaced them
anywhere else … is a path around the window no scan of calls would see", and that claim is slightly broader than what
the scan checks.

Fix (unverified): also flag an `ast.keyword` whose `arg` is in `_STORE_STATE`. Alternatively, narrow the docstring to
"assigned or spelt as a string".

## Checked and clean

- **Citations.** Each of these resolves to a real file, section or symbol:
  - O301: `fire_solid.md §1.1`, the amended `O290`, `reviews/fuel_objects/window_4a_*.md` (W4, C1 and A2 present),
    `docs/plans/checklists.md` "Mid-tick fuel" (line 482) and `tests/test_ownership.py`, which names `drafting` in
    `WINDOW_OWNERS`/`OWNED_CALLS`.
  - The checklist's PR (4a) entry: N-A2 is at `window_4a_delta1_architecture.md:63`.
  - The checklist's PR (4b) entry: N-A4 is at line 93 of the same report, and `_six_sticks_world` is at
    `test_fuel_objects.py:741`.
  - The AST test's "N-A1" is at line 45 of the Architecture delta-1 report.
  - `window.py` cites `simcore.core.fuel.FuelStore`, which is a `WindowOwner[None]`.
- **The checklist against the code.** `drafting` is owned by `world.py` and `world_of_inputs.py`, as the checklist
  says ("`World.writing` … and construction"). `World.writing` opens `self._fuel.drafting()` outside the grid's
  `writing`/`holding` (`world.py:101–107`). The public `draft` and `commit` are gone.
- **`FuelStore`'s docstring claim about the inherited `writing`.** The claim is "the inherited `writing` and
  `holding` open the same window with no draft to write, so they change nothing". It holds:
  - `writing` builds a draft that no caller receives, and `_prepare_commit` installs nothing when `tables is
    self._tables`.
  - `holding` calls no `_open_window` and commits nothing.
  - Strictly, `holding` holds ownership and does not "open" the window (`is_writing` stays False). That is wording
    only, so I raise no finding.
- **The copied reports.**
  - All ten have 1,216–1,662 words, under the 3,000 limit.
  - `lint_paths.check_paths` over them, the checklist, O301 and the four changed code files returns `[]`.
  - A grep for account names, hostnames and private addresses found nothing.
  - The mentions of a scratchpad use the placeholders `<scratchpad>` and `<export>`.
  - `window_4a_delta1_wire.md` is byte-identical to my delta-1 report.

## What I ran

- **Import proof.** `simcore.__file__` was `exp_wire/src/simcore/__init__.py`.
- **Tests.** I ran with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` and `-n 4` over
  test_fuel_objects, test_ownership, test_scene_fuel, test_scene_v1, test_tick_digest, test_replay and
  test_checkpoint. Result: 473 passed, 2 xfailed, 0 failed.
- **Mutations.** Each was restored, and `cmp` against the backup was clean.
  - M1: the `_exported` exemption removed. Red: `test_only_each_writers_owner_narrows_claims_or_names_its_token`.
  - M2: `FuelStore._swap` using `setattr(self, "_version", 7)`. Red: the AST test.
  - M3: a public `FuelStore.bump` with `self._version += 1`. Red: the AST test.
  - M4: `FuelStore._sneak` using `self.__dict__.update(_tables=t)`. Green, which is N6.
- **Greps.** `grep -rn --exclude-dir=specgen1b` for the old message, and for "already open" and "one owner at a time",
  over src/, tests/, scripts/, docs/ and client/.
- **A slip of mine, now undone.** I briefly put two mutation backups (`own.bak`, `fuel.bak`) in the parent folder
  `w4a_d2/`, outside my export. I deleted them after the run, and I touched no other file there.

## Counts

Delta 1: N1, N2, N3 and DD1 are all fixed.

New: BLOCKER 0, SHOULD-FIX 0, NIT 3:

- N4: the checklist cites the probe's prose rather than its code.
- N5: the delta-1 IDs in the fold's citations point at more than one finding.
- N6: the AST scan does not see a keyword-named write.
