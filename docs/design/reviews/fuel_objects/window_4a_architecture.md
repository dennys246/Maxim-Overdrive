# 6.0b PR (4a), the composed window: round 1, Architecture lens

Reviewed: `w4a_full1.patch` against base 4fe800e3, applied in a private export (`<export>`). Tests ran with the
fuel-spec venv's interpreter, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, from inside the export. Import proof:
`simcore.__file__` resolved to `<export>/src/simcore/__init__.py`. Baseline: `tests/test_fuel_objects.py`,
`tests/test_ownership.py` and `tests/test_scene_fuel.py` gave 249 passed, 2 xfailed. Every mutation below was
reverted, and `cmp` against the saved copies confirmed it.

## What holds (checked, not findings)

- **Ordering is guarded.** I moved the fuel window inside the grid's, on both branches of `World.writing`.
  `test_the_fuel_commits_only_after_the_cells_have` went red (1 failed, 79 passed). A probe traceback confirmed the
  planted `MemoryError` fires in `CellStore._prepare_commit` (`grid.py:242`), the commit step that the test says it
  targets.
- **The composition is guarded.** I removed `self._fuel.drafting()` from `World.writing`. Four tests went red: both
  parametrisations of `test_the_worlds_window_commits_what_its_fuel_draft_holds`,
  `test_a_world_window_that_raises_commits_no_fuel` and `test_the_fuel_commits_only_after_the_cells_have`.
  `tests/test_ownership.py` stays green under this mutation, because its non-vacuity check accepts any one owner
  (see A4).
- **One rollback across both stores.** The grid commits in `WindowOwner.writing`'s `else`, and after that the fuel
  commits: two plain assignments in `drafting` that cannot raise. After the fuel, the sources commit. A body that
  raises, or a grid freeze that fails, commits neither store. A nested world window, or a grid window opened inside
  the sources-only `holding` path, is still refused.
- **No stale contract in the design documents.** `fire_solid.md` §1.1 and §1.4 and `boundaries.md` §4.1 never named
  `draft` or `commit`. No `src/` or `scripts/` code calls the old API. The remaining mentions are review records and
  O290's record, both point-in-time (see A6).

## Findings

### A1 SHOULD-FIX `src/simcore/core/fuel.py::FuelStore.drafting` / `FuelDraft.append`: a draft outlives its window and takes writes after it closes, which are then silently dropped

**Defect.** `drafting` yields a `FuelDraft` and does not close it on exit. A draft kept past its window still takes
`admit` and `append` with Topology's token, and the result reaches no store. The grid behaves differently:
boundaries §4.1 promises "No handle outlives the window" and "a write anywhere else raises", and the grid meets that
promise by revoking its handles. The fuel window keeps only half of it: the write never reaches the world, but
nothing raises. The new `test_a_window_that_raises_changes_nothing_and_an_unchanged_one_keeps_the_version` writes
this in as intended behaviour: it keeps the draft and checks only that a later window doesn't reuse it. This is
the silent no-op that the "push silent-failure invariants into types" rule exists to prevent.

**Verified.** I took the draft of a world's window (`cells=False`), let the window close, then appended a rod to
the kept draft through `_insert`. No error was raised. The stale draft held 7 objects; the world still held 6, at
version 1.

**Failure scenario (4b).** `imagine` is the window's first writer. Suppose 4b's applier, or a later step that defers
work past the window (a pending insert resolved at the tick's end, or a draft cached on `Applier` across ticks),
appends to the draft after `World.writing` has closed. The record's outcome is `success=True`, the intent log
records it, and the object never exists. Replay reproduces the loss exactly, so nothing flags it as a bug.

**Suggested fix (unverified).** In `drafting`'s `finally`, mark the draft closed. Have `FuelDraft.admit` and
`append` raise `WindowClosed` on a closed draft, as the grid does. For draft-rule tests, `draft_of` can still build
a draft that is open but held by no store. Tx1's test would then assert that an append to the kept draft raises.

### A2 SHOULD-FIX `src/simcore/core/world.py::World.writing`: the composed window does not yet say what it hands out, so 4b must change its contract, and 4a's tests reach the draft behind the API

**Defect.** `World.writing` opens the fuel window, drops the draft, and yields only `sources`. The checklist says so
("hands its draft to no one yet"), and the owner's split accepts a window with no writer. The architectural cost is
different: 4a, the PR whose subject is the composed window, leaves the window's handout contract for 4b to change.
In detail:

1. 4b must change `World.writing`'s yielded type (sources plus the fuel draft), the unpacking in
   `Simulation._run` (`with self._world.writing(cells=cells) as sources`) and `apply_batch`'s parameters. That
   reworks the interface 4a just defined; it doesn't extend it.
2. Readers inside the window have no way to see the draft. `Applier._body_act` passes
   `fuel=self._world.fuel.tables`, the committed snapshot, to `held.kindle`'s `_target`. Topology's
   `_insert_fuel` names the new object's region in the grid copy straight away (`grid.name_object`). So after an
   `imagine`, a kindle later in the same batch sees the region, but not the object's shape in `object_only`, and can
   take the new object as a cell target. This is the checklist's "Mid-tick fuel (review D2, E5)" item, which says
   to "read the draft's tables once `imagine` inserts fuel". That needs the window to expose its draft to readers,
   and 4a gives it no way to.
3. The four new world-window tests reach the draft by monkeypatching `FuelStore.drafting` at class level
   (`_six_sticks_world`). They prove the composition through a patched method rather than through any interface a
   caller can use. When 4b adds that interface, they must be rewritten.

**Failure scenario.** 4b's author changes `World.writing`'s yield, rewrites the four tests, and also has to settle
read-your-writes for kindle, `_check_region`, `_on_region` and `Frame.object_only`. Each of those is a contract
decision that lands in the same PR as the first writer. That is the coupling the split was meant to avoid.

**Suggested fix (unverified).** Have `World.writing` yield a small frozen handle now, carrying the sources dict and
the fuel draft, and have `Simulation._run` unpack only the sources. Write the tests against the handle instead of
the monkeypatch. If the owner prefers to leave the handout contract to 4b, the checklist's 4b entry should name
this yield change and the readers' question as 4b's first items.

### A3 SHOULD-FIX `src/simcore/core/window.py` (module docstring) and `src/simcore/core/fuel.py::FuelStore.drafting`: a second implementation of the window lifecycle, undocumented

**Defect.** `window.py` says the lifecycle (one owner at a time; commit whole or roll back whole) "is only the
protocol every window follows, so it lives once". `FuelStore.drafting` re-implements that protocol: its own `_open`
flag, its own `WindowClosed` message and commit-on-return. Nothing records why it doesn't derive from
`WindowOwner`. There are real reasons: it yields a draft, not `None`; it takes no writer; its copy-on-write tables
need no saved state for a rollback. So `window.py`'s statement is now false: a stale copy of a contract. The two
locks are also separate. The grid's window and the fuel's are one owner only because `World.writing` nests them,
and that rests on the name scan (A4), not on any type.

**Failure scenario.** A later change to the lifecycle in `window.py`, such as the §4.1 thread-scope check or an
`is_writing` read by an observer guard (`frames.py:88` checks the grid's), is applied to `WindowOwner` alone. The
fuel window silently keeps the old behaviour. A1 is an example of this drift that has already happened: the grid
revokes its handles, and the fuel window does not.

**Suggested fix (unverified).** Either give `WindowOwner` a shape the fuel store can take (it yields what it opens,
with a trivial rollback), or amend `window.py`'s docstring to name the fuel store's window as the second lifecycle
and say why, with `drafting`'s docstring pointing to that note.

### A4 NIT `tests/test_ownership.py::token_uses`: the owned-call scan matches call names only, so an aliased import or a bound reference escapes it

**Defect.** The new entries `drafting`, `constructed` and `check_documents` are matched only where an `ast.Call`'s
function is a `Name` or `Attribute` with that name. I verified each case by calling `token_uses` on a planted
`simcore/core/checkpoint.py`:

- `from simcore.core.world_of_inputs import constructed as build; build()` is missed.
- `o = s.drafting; with o():` is missed.
- `getattr(s, "drafting")()` is missed.
- `FuelStore.drafting(s)` is caught.
- `world_of_inputs as w; w.check_documents()` is caught.

The existing entries (`constructing`, `adopt`) have the same hole, so this is the scan's design rather than
something new. But the Ad1 and Ar5 closures in this PR rest entirely on it. Separately,
`test_each_owned_call_is_made_by_one_of_its_owners` accepts any one owner. If `world.py` stopped calling `drafting`,
the scan would stay green because `world_of_inputs.py` still calls it. The behaviour tests catch that case (see
above), so no guard is lost.

**Suggested fix (verified, on today's tree only).** For these three names, also flag every `Name`, `Attribute` or
`alias` node outside the owner modules, not only calls. I ran that reference-based variant over all of `src/`: it
found nothing. It would close the alias and bound-reference gaps without false positives today.

### A5 NIT `tests/test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too`: now passes because the fuel store refuses, not the grid

**Defect.** A nested `w.writing(cells=False)` is now refused by `FuelStore.drafting` before `CellStore.holding` is
reached. The test's `match="one owner at a time"` accepts either message, so it no longer exercises the grid's
`_held` check.

**Verified no guard lost.** I dropped `self._held` from `_refuse_a_second_owner`. This test stayed green, but
`test_the_grid_window_and_the_sources_window_share_one_owner` (line 263) went red. Optional fix: match the message
of the refusal the test means to exercise, or say in the test which lock it holds.

### A6 NIT `docs/plans/checklists.md`: after the split, items still say "PR (4)"

**Defect.** Three entries still say "PR (4)" without saying which half: "PR (4), `imagine` and the variants", "PR (4),
the fuel refusal codes' numbers", and "Mid-tick fuel … for PR (4)". Each depends on `imagine` inserting fuel, so
each belongs to 4b. Read alongside the new "PR (4a)" entry, they could be taken as 4a's open obligations, or as
satisfied by 4a. Separately, O290's record ("no ownership scan sees `FuelStore.commit` until PR (4)") stays
`live` and names an API that is now gone. Decision records are point-in-time, so this is not a stale contract. But
nothing in the tree records that O290's limit closed in 4a, apart from the checklist.

**Failure scenario.** The 4b session reads the checklist, takes "PR (4)" items to be closed by 4a, and lands
`imagine` without the mid-tick reads (A2 point 2).

**Fix.** Relabel the three items "PR (4b)". Record the closure of O290's limit wherever the records layout allows.

## Counts

BLOCKER 0, SHOULD-FIX 3 (A1, A2, A3), NIT 3 (A4, A5, A6).
