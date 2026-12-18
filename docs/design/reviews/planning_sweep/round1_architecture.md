# Planning sweep, round 1: Architecture

Reader: Architecture lens. Tree: `<worktree>` at 041cdce (merges origin/main b9028a9). Read-only. Diff: `git diff
origin/main HEAD`, 17 files. Ran: `scripts/lint_standards.py --base origin/main` (PASS, 0 findings); the exit test's
`place` grep (no hit outside `place_allowed.txt`); `wc -w` on every design against origin/main (boundaries 10644→10643,
fire_solid 5906→5905, generation_harness 3985→3970, subcell_solids 6000→5993, none grew); every
`test_*.py::test_*` named in `checklist_sweep.md` exists (scripted grep, none missing).

**Counts: 1 BLOCKER, 7 SHOULD-FIX, 5 NIT.**

## BLOCKER

**A-B1. `docs/plans/checklists.md::Step 5a` / `checklist_sweep.md` row 155: the `radiant_emitters` test is deleted, and
the record says it was re-homed.** The deleted 5a line "`radiant_emitters` rows are keyed `(writer, …)` and summed in
sorted key order" is recorded as "done in part → re-homed", citing
`test_fields.py::test_the_sem_seams_are_reserved_and_every_reserved_field_is_named_here`. That test checks only that the
field is reserved with units `W`. No test in `tests/` checks the keying or the sorted summation (`grep -rn
radiant_emitters tests src`: only `fields.py:112` and `test_fields.py:78–82`). After the sweep, `radiant_emitters`
appears nowhere in `checklists.md`, so no section holds the test. The contract is still in `sim_core.md` §5.1 ("readers
sum them in sorted key order"), but under "A design document holds the contract" the test lives only in the
checklist. Failure scenario: the first emitter-writing law (the SEM stimulus laws, or 6.1's flame) adds a second writer
and sums its rows in insertion order. With three or more emitters, IEEE addition depends on order (the same reason 5a's §7
item needed three sources), so a replay that inserts in another order drifts by one ulp, and no item tells its builder
to write the plant. The record claims a re-homing that didn't happen, which is the over-claiming O25 exists to stop. It
also breaks the brief's one job ("the checklist holds only work that is still to do", and "dropped" needs a reason and
the owner's word). Fix (unverified): put the item back as an open remainder. That means 5a's "§5.1" list or "The SEM
stimulus laws", whichever owns the first second writer, with its finding id. Then correct row 155.

## SHOULD-FIX

**A-S1. `checklists.md::Step 7` (BF3 line) / `checklist_sweep.md` row 240: BF3's port half is lost.** The deleted 5a line
split BF3 two ways: "step 7 on the host recorder's paths, the agent line on its port". Row 240 says "re-homed, already
listed: … 'The agent line's PR', step 7 (BF3)", but "The agent line's PR" has no BF3 item (`grep -n BF3
docs/plans/checklists.md`: only line 311, step 7). Step 7's line was also rewritten from "or the SEM 5a half's port,
whichever records live intents first" to "the SEM 5a half's port, #165, records none". Read alone, step 7 now looks like
the only owner. Failure scenario: step 7 tests the host recorder's paths. Then `phase1/agents` records NPC intents through
the bridge's port with the default `observed_tick`/`issued_tick`, and no item asks it not to. Fix (unverified): add the
port half to "The agent line's PR" with BF3's id, and correct row 240.

**A-S2. `checklist_sweep.md` row 3b.b2: a step 7 pointer is dropped.** The deleted 3b.b2 item ended "stage-1 intent
parsing (`intents.py`) stays its own idiom until step 7 moves the wire format onto the schema". That is forward work
with a named step. Row 3b.b2 records "done" and says nothing of this remainder. `checklists.md`'s step 7 section has no
item that mentions the schema, and no brief or design picks it up (`grep -in 'idiom\|onto the schema'` over
`checklists.md`, `next_steps/` and `docs/design/`: nothing). Failure scenario: step 7 builds the wire decoders on
`intents.py`'s hand-written stage 1, and a second idiom for validating untrusted input ships, against "one schema and
one reader per data format". Fix (unverified): re-home it to step 7, or drop it with a reason, and say which in row 3b.b2.
The tile §5.1 provenance clause in the same row is conditional and already owned by O125. It doesn't need this.

**A-S3. `docs/known_gaps/place-accepts-…`::`closes_at`: the bounds refusal cites the wrong owner section.**
`closes_at` cites "spec v1 refuses geometry out of range, `fire_solid.md` §5.2". §5.2's "geometry in range" means the
recipe's admitted ranges, not the world's extent. The rule this gap waits on, "An object partly outside the world is
refused. Today's `judge` catches only one entirely outside", is in `fire_solid.md` §1.3 (6.0b), and its code
`outside_extent` is in §5.3. The brief dictated this wording, so the defect starts in the brief, and the author should
have said so (rules.md: "If your brief is wrong against the tree, say so first and follow the tree"). Failure scenario:
6.0b's builder reads §5.2, builds the range checks and flips nothing. Or worse, they treat the gap as closed by v1's range
refusal while `test_an_object_partly_outside_the_world_is_refused` stays red with no owner reading the right section.
The body repeats the same paraphrase. Fix (unverified): cite §1.3 (and §5.3's `outside_extent`) in both places.

**A-S4. `generation_harness.md::§2`: the rewrite changes what the rule says about shipped props.** "A shipped prop
enters through `judge` when its scene is built" names a function that, by its own docstring, "writes nothing". It has
no construction-time caller either: `judge` runs as stage 2 inside the step's window (`applier.py:105`) or under
`validate`. The old line named a function that did write (`place`). The new one leaves the promise unsatisfiable as
worded: a prop can be judged by `judge` but cannot enter through it. Whether shipped props enter through construction
calling `judge` then `requests`, or as `imagine` records at tick 0, is a design decision. Under the brief's "not yours"
clause it is an open item for the harness's owner, not a rewrite. The first bullet ("Only an `imagine` record writes
the world") also drops "specs" and so reads as a world rule, which is false (strikes, construction). Failure scenario:
a harness builder takes the line literally, calls `judge` at scene build, gets a `Judged`, and either writes cells
itself, against "the harness never writes cells", or adds a second construction path. Fix (unverified): restore the
specs scope in the first bullet. Record the shipped-prop path as an open item in the README with the harness's build
as trigger.

**A-S5. `boundaries.md::Status`: "and built" overstates.** The line now reads "v3, merged (#4, 8c36da5) and built; its
acceptance awaits a decision". "Merged (#4, 8c36da5)" is right: `git show 8c36da5 --stat` adds `boundaries.md`. "Its
acceptance awaits a decision" is right too: no record in `docs/design/decisions/` accepts it, and CS-S6
(`docs/plans/reviews/cold_start.md:176`) asks for the status lines to be reconciled. But "built" isn't true of the
document. It names `phase1/agents` 15 times as the step that builds its gates (the tool roster, agent homes, the worker
channel, thought budgets), and §5.3's table still has `phase1/agents`, save v1 and OD-A18 gates-to-be. Failure scenario:
a reader treats the agent half of the trust boundary as built and skips its red gates, or the owner rules acceptance on
a status line that says more than the tree. Fix (unverified): "built in part (its world half); the agent sections wait
on `phase1/agents`", or drop "built".

**A-S6. `docs/design/reviews/planning_sweep/README.md::Open items`: the list of dangling pointers is incomplete.** The
README records `tile_and_client.md`'s closing line as a pointer to the deleted sections. It doesn't record these, which
cite "checklist step 3b" and now point at nothing: `src/simcore/core/digest.py:1`, `tests/test_formats.py:1` and
`:371`, `tests/test_refusals.py:1`, and `tests/test_scene_v1.py:53` (`grep -rn -i checklist src tests`). It also misses
`docs/plans/next_steps/imagination_budget.md:18` ("`checklists.md` 3b's rule"), which is a merged brief and history.
Within the diff, the author rewrote `fire_solid.md` §5.2's "(`checklists.md` 3b)" to "(`schema.py`)", which treats such
a pointer as a defect, then didn't record the others. rules.md: "Anything else you find becomes an open item with an
owner and a trigger." Leaving the code docstrings unedited is right: the step is documents only. Leaving
`tile_and_client.md` is right too: it's outside the list. The defect is only the incomplete record. Failure scenario: a
reader of `test_formats.py`'s migration rule looks for "checklist step 3b", finds no section, and cannot tell that
`checklist_sweep.md` 3b.b2–b3 hold its disposition. Fix (unverified): one README row listing these sites, owner "the
next code step that touches each file", resolution "cite `schema.py`'s `Format` or the sweep record".

**A-S7. `boundaries.md::§8.2`: a licence classification with no ruling and no mark.** The table gains `world/limits.yaml`
and `materials/chemistry.yaml` as "engine | Apache-2.0". For `limits.yaml` that follows from `actions.yaml`'s row. For
`chemistry.yaml` it is a decision. The same table's row "material calibrations (… combustion tuning) | game, under
`content/` | rights reserved" covers combustion parameters. `fire_solid.md` §4.5 fits kinetics (fitted values are
calibrations), and §5.1 says chemistry.yaml will hold Arrhenius reactions and heats. The brief asked for the rows but
not their licence, and no decision record or fire_data finding sets it (W-N5 in `reviews/fire_data/round1_wire_integrity.md`
notes only that the rows are missing). Failure scenario: 6.1's fitted kinetics land in `chemistry.yaml` under this row,
and B8's wheel manifest ships rights-reserved calibration as Apache in the engine wheel. Or the reverse: cited
third-party data goes out under Apache without its source terms. Fix (unverified): mark the row as the author's reading
and add a README open item for the owner. Or cite the basis, if one exists that I didn't find.

## NIT

**A-N1. `checklist_sweep.md` rows 114 and 176: "UNSURE" is no disposition.** Scope item 5 allows done, re-homed or
dropped. Row 176 says "UNSURE" while `checklists.md` keeps the item ("moot until `sim_core.md` §7's reduction cache
exists"), so the record and the tree disagree. Row 114 is the same ("done in part; UNSURE", kept). Trigger: the fold.
Write "kept in Step 5a" with the reason.

**A-N2. `checklists.md::Step 9, save v0` (the new `body_key` clause): the citation doesn't hold the rule.** It cites
`npcs_and_sem.md` §3.4, which states the `:` rule for `npc_key` and stream names only, never `body_key`. The citation
is inherited from the deleted 3b.b7 item. Also, `body_key` is first read by 5b's `join` record (`bodies.md` §6.2,
`ip_and_licensing.md` §6 item 2), before step 9. Trigger: 5b's code or step 9, whichever reads `body_key` first.

**A-N3. `checklists.md::Step 5a`, intro and the `set_material` item.** The deleted sentence ("each item cites the section
it serves, and says how its test fails") was the section's rule. Some remainders no longer say how their test fails
(bar 7, the x86 rerun). The `set_material` remainder also says "no step names the edit yet", which makes it an item with
no trigger in a per-step list. Trigger: the next edit of the section.

**A-N4. `checklist_sweep.md` row 261.** It says "open sub-question has no home", but the sub-question is kept in Step 5a
("From step 6b's review (A3)"). Trigger: the fold.

**A-N5. `generation_harness.md::§8` and the README's first open item.** Both call the spike's function "v0" next to
`ip_and_licensing.md` §6 item 1, whose own v0 (N = 0 until 6.0b) is a different, quantized rule. Two "v0" SpecIds that
differ will confuse the scorer's reader. The link edit itself is right: §8 and `subcell_solids.md` §11.2 now only point
at §6 item 1 and restate no form. Trigger: stage 1c's docstring fix (already in the README).

## Questions answered with no finding

- **File list and growth:** every touched file is in the brief's list, plus `docs/known_gaps.md` (generated) and the
  review folder. No design grew. The only contract-shaped edits are A-S4 and A-S7. Generation harness U1's "Until"
  moving to "—" is the rule as built (`validate` is `parse` then `judge`, the verdict a record gets), so it's not a change.
- **Re-homings that are right:** the NPC-key and stream-name `:` refusals go to "The agent line's PR" (the roster
  loaders' owner). 251 goes to `9_save_v0.md` item 10. 3b.b9 goes to 5b's loaders. `contact_exchange`, the keyed-table
  rows and the B5-triggered caches stay in 5a with their triggers. Q12's "leaving only the SEM half's" was written before
  #165 merged. Closing those items now (7818bfa on main) follows the ruling's intent: it doesn't override it.
- **The README's other unedited pointers:** the roadmap's 5a row ("open, the SEM half only") and `tile_and_client.md`'s
  closing line and §1.1 φ/σ are outside the file list, and the README records them with triggers. That choice is right.
- **The records' home:** `checklist_sweep.md` and the README are disposition and fold records. They belong in
  `docs/design/reviews/`, and neither restates a contract. Neither records an owner decision. The README puts CS-S6
  and ST-S11 to the owner as questions, and the roadmap's step 1 row says "the owner, for both". A-S7 is the one
  unmarked author decision, and it is in the design, not the records.
