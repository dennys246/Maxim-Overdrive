# The raw-4 digest commit's round: where each finding went

The round on 0820a521 ("Digest the fuel store: sha256/raw-4, member 10") and its README fold c9228ffe, read in
`git archive` exports of 7700091a without the sealed set: Executor, Architecture, Wire integrity, Determinism and
replay, Trust boundary. Their reports are `raw4_*.md` beside this file. The machine's check queue was paused for the
whole round (owner, 2026-12-29), so each reader marked what it couldn't run "unverified (box paused)".

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 0 | 2 |
| Architecture | 1 | 2 | 2 |
| Wire integrity | 0 | 1 | 2 |
| Determinism and replay | 0 | 1 | 2 |
| Trust boundary | 0 | 1 | 5 |

Ar2 and Tr1 are one defect, found by two readers independently. Er2 and Dr2 are one gap. Every status below is the
author's until the delta round reads the fold from the tree (O25). "Folded" means the fold commit changes it, and the
delta round sets `fixed`, or not. The owner ruled on Ar1, 2026-12-29: "agreed, add the ran-or-quiet bit to raw-4
now" (relayed by the coordinating session). The delta round after this fold is the standing rule for a code fold;
its lenses (Architecture for Ar1 and Ar2, Wire integrity and Determinism for the goldens) are the coordinating
session's instruction, not an owner ruling.

## Folded (statuses for the delta round to set)

- **Ar1 (BLOCKER).** O282's gap named raw-4 as its closing point, and raw-4 carried no run bit. Member 5's
  trailer now records whether the tick ran (§4's causes): `StateDigest.update` takes `ran`, and `Simulation.step`
  passes O282's `runs`. sim_core §9 states it, held at 3,737 words. The gap file is deleted, and its index
  regenerated. Its gate is now a test:
  `test_replay_names_the_first_tick_the_recording_left_quiet_when_its_run_rule_differs`. It plants cause (3) on
  every tick, as the gap's probe did. On the old code it fails `assert None == 32`. On the new code it finds tick 32,
  the session's first quiet tick of five.
- **Ar2 = Tr1.** A draft's tables are a read-only property, and only `append` sets them. `FuelStore.commit` takes
  only the draft it handed out last, and only once. Two tests:
  `test_a_drafts_tables_change_only_through_append` and
  `test_a_store_commits_only_the_draft_it_handed_out_last_and_only_once`. Both fail on the old `fuel.py`. The gate
  registry gains `FuelDraft.tables` ("no input").
- **Ar3.** fire_solid §5.4 links to sim_core §9's member 10 and no longer lists the members. The skins' nodes are
  named there as fuel-table columns. §9 drops its back-link. `tick_digest.py`'s member-10 header cites §9.
- **Wr1.** `GOLDEN_FUELLED_TICK_1` pins a non-empty member 10: the six sticks at 0.2 m, from their documents,
  tick 1.
- **Dr1.** `fuel_digest`'s docstring names a fuel-only plant: `fuel_rows.component_order` through a set. The
  author ran it: red with member 10, green with member 10 dropped. The earlier plant, Do1's, also moved the cells,
  so it proved nothing about member 10. 0820a521's message cites that plant, and stays as pushed.
- **Er2 = Dr2.** The rest test is renamed for what it does. A new test on the shipped path is
  `test_ticks_that_leave_the_store_rehash_none_of_member_10_and_a_restore_steps_on_bit_for_bit`. It steps a fuelled
  world 3 ticks, then restores it with its documents and steps both 7. Digests and byte counts are equal, and
  member 10 rehashes 0 bytes in all 14 steps. With its key planted to move every tick, the test goes red: 83,868
  bytes a tick.
- **Er1.** The fold's message gives the scope of its counts. 0820a521's "17 red" was over a module subset, not the
  suite.
- **Wr2.** `test_replay.py`'s inventory lists `alley-raw3.log`.
- **Wr3.** The dead `assert after is not None` is removed.
- **Tr2.** Member 10 hashes the surface as held, with no `float()`. Two cases:
  `test_a_restore_refuses_a_fuel_surface_of_another_type_that_holds_the_same_value`. A surface stored as text
  fails the digest check, and a numpy float has no form in a record row. Both restored on the old code.
- **Tr4.** `Simulation.restore` refuses a `FuelSnapshot` whose tables aren't `Tables`, with a `TypeError`.
  Four cases: `test_a_restore_refuses_a_fuel_snapshot_whose_tables_are_not_tables`. All four crashed on the old code.
- **Tr5.** `Simulation.restore` gets a gate-registry row: "no input", with step 9's loader as the trigger that
  moves it to "meets". `check_documents` gets none, per the reader.

## Deferred

- **Dr3, the reader's deferral.** "Trigger: PR (4) (inserts at run time) or step 9's loader." The store's limits
  and components stay outside member 10, as `ActionLimits` do.
- **Tr3, deferred (author's status).** A forged `_built` overlap index is neither hashed nor compared. Trigger:
  PR (4) or step 9's loader, whichever first restores a store that then admits fuel. Fix there: `FuelStore.restored`
  rebuilds `Tables` without `_built`.
- **Ar4, deferred (author's status).** The per-part type checks sit in `Simulation.restore`, which is 493 of 500
  lines. Trigger: the next part's check, or the size lint. The checks move to `Checkpoint.check` then.
- **Ar5, deferred (author's status).** `world_of_inputs`'s claim "nothing else calls it" has no scan. Trigger:
  PR (4)'s ownership scan, which already lists `FuelStore.commit`'s callers. `constructed` and `check_documents`
  join it there.
- **Tr6, checked, then deferred (author's status).** In `src`, a `World` is built only in
  `world_of_inputs.constructed` and `Checkpoint.world`. The first holds the ambient cap. The second holds it when
  documents are given. The hand-built worlds are tests', the slices' and `spikes/specgen/burn.py`'s, and each holds
  an empty store. A world without the cap and with fuel first exists when PR (4)'s `imagine` inserts into a store
  restored without documents. Trigger: PR (4).

## The goldens

Every tick digest moves again, because member 5 gains its trailer. raw-4 keeps its name: no raw-4 byte stream has
reached main, and no log recorded from 0820a521..7700091a is kept.
- `GOLDEN_TICK_1` is re-recorded.
- `alley.log` is re-recorded in linux/amd64 ubuntu:26.04 on `constraints/py3.14.txt`, with Python 3.14.4. It was
  recorded twice, `cmp` SAME, and 39 replay tests passed in the image. Against the pushed raw-4 log, the header is
  unchanged, and only the 74 tick lines' `digest` moves.
- The header fixture and `schemas.txt` are unchanged.

## The delta round on cc2f1d54

Four readers read the fold from the tree: Architecture, Wire integrity, Determinism and replay, and Trust boundary.
The Trust reader was added on the coordinating session's instruction, so a reviewer would rule on Tr3 and Tr6.
Their reports are `raw4_delta_*.md`. Each status below is the reader's:
- **Fixed:** Ar1, Ar2 = Tr1, Ar3, Wr1, Wr2, Wr3, Dr1, Dr2 = Er2, Tr2 and Tr5. Er1 is fixed in Determinism's reading;
  no Executor read the delta.
- **Deferral accepted:** Ar4, Ar5, Dr3, Tr3 and Tr6.
- **Tr4:** fixed for a `tables` of another type. A `Tables` with malformed columns stays open, and the reader
  accepts a deferral to step 9's loader once it is recorded. It is now recorded (author's status: deferred).

New findings: 0 BLOCKER, 0 SHOULD-FIX, 6 NIT. The delta fold takes all six:
- **Wx1:** two more dead `is not None` asserts are removed.
- **Ax1, Dx2:** the round's deferrals are on the `docs/plans/checklists.md` items their triggers name. Ar4, Ar5,
  Tr6, Tx1's note and Dr3/Tr3 go on PR (4)'s composed window; Dr3, Tr3 and Tr4's rest go on the loader of stored
  fuel tables.
- **Tx1:** `FuelStore.commit(None)` is refused by the guard, not with an `AttributeError`. The window, not `commit`,
  decides whether a rolled-back draft commits, and PR (4)'s item says so.
- **Tx2:** `Checkpoint.check` refuses a checkpoint whose digests aren't a tuple. Before, `members=None` was adopted
  unchecked, and every member-10 forge passed. This is pre-existing, and the fold's gate row said otherwise. It
  also makes 0820a521's claim, "a restore of a checkpoint whose fuel column, counter, surface or version was changed
  ... is refused", false until this fold: through `members=None`, each of those forges was adopted.
- **Dx1:** cc2f1d54's message put its two corrections of 0820a521 in the middle. The delta fold's message leads with
  them, and so will the PR body.

The new tests run red against cc2f1d54's code: Tx1 has 1 case and Tx2 has 2.

The Trust reader then read the staged fold (git tree 75cab797) and set Tx1 and Tx2 to `fixed` (its report's "Fold
check"). It raised Tx3 (NIT, pre-existing): `_adopt` compares members with `!=`, so a member's own `__eq__`
decides, and `restore` calls the checkpoint's own `check`, so a checkpoint subclass or members whose `__eq__` lies
is adopted unchecked. Only an in-memory object built to lie reaches it; step 9's loader builds `Checkpoint` and
`Member` itself. Deferred (author's status) to that loader's checklist item, where it is recorded; the restore gate
row's comment now says it holds for a checkpoint `take` built.
