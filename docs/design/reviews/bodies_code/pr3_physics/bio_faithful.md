# Bio-faithful integration: 5b PR (3a), `phase1/bodies-physics` at 5bbb6b2c

## What I read and ran

Read: the charter's Bio-faithful row (`docs/code_review.md`), CLAUDE.md, `bodies.md` §5.2, §7.1, §7.2, §8.1–§8.4, §11;
`sem_stimuli.md` §0–§4.1 and §7.4's perceivable rule; O260, O261, O262; the PR 1 Bio-faithful round and its delta
(`reviews/bodies_code/pr1_data/bio_faithful.md`, `delta_bio_faithful.md`, for SF-2, SF-3, SF-B's deferrals); the
checklist "Step 5b" block. Code: `body/need_files.py`, `body/needs/registry.py`, `run.py`, `initial.py`,
`body/store.py`, `body/held_rows.py`, `body/part.py` (needs table), `fields.py` (perceivable column, `APPLIER`,
`STORE`), `frames.py` (`Observation`, `Frame.bodies`), `simulation.py::_run`, and the test-only need
(`tests/_needs.py`, `tests/fixtures/needs/`). No Maxim code is in the tree; nothing here depends on Maxim's behaviour
beyond what the design states, so nothing is marked unverified on that ground.

Ran, in `<R>/work-bio_faithful/` (import check printed the copy's `simcore`):
- Baseline: `tests/test_need_run.py test_need_laws.py test_needs.py test_held_rows.py test_replay.py`: 128 passed.
- Probe `probe_bf/join_phase.py`: the test-only registry (`probe_registry()`, cadence 1 s = 10 ticks), a body joined
  at each tick 1..10.
- Probe `probe_bf/join_every_tick.py`: the probe need file at cadence 0.1 s (one tick), no coupling, one `join`.
- Plant (fix check): `simulation.py::_run`'s `held` taken as a frozen snapshot of the draft after steps 1–2
  (`Points(t.points.rows)`) instead of the committed store. Probe and the three need test modules (87 passed) under
  it. Restored; `diff` against `<R>/tree` empty.

## Counts

BLOCKER 1, SHOULD-FIX 3, NIT 3.

## Findings

### B1 (BLOCKER) `core/body/needs/run.py::NeedLaw._step_body` with `simulation.py::_run`'s `held`: a body that joins on its need's cadence tick crashes `Simulation.step`

`_run` hands the need laws `held = self._body.points`, the store as committed at the end of the previous tick.
`_step_body` reads every plant input, and every read of another need's field, from `held`, for each actor of the
draft. A body joined by this tick's step 1 is in the draft and not in `held`, so on a tick where its need is due
(`tick % every == 0`) the read is `KeyError: <actor_id>`.

Scenario, measured: probe need file at `cadence_s: 0.1` (every tick), plant input `capacity`, no coupling; one valid
`join` at tick 1 → `step raised: KeyError 1`; the window rolls back, the tick does not advance, the join is lost, and
the next step succeeds with no body. With a cadence-N need, a join on any multiple of N crashes; with the shipped
test-only registry (`probe_registry()`, N = 10), my `join_phase.py` crashed on the join at tick 10. So with any need
that declares a plant input, or reads another need's field, whether a `join` intent crashes the step depends on its
`apply_tick`. Shipped play has no need until 3b, so this isn't reachable in play today, but it is the machinery 3a
delivers and 3b's warmth runs on, and the first coupling into warmth makes it reachable. No test catches it: every
through-`Simulation` test joins at tick 1 with N = 10, and the law tests use a fake `Store` whose `held` is the draft.

Fix (*verified* as far as this): "as the tick found it" for a body that wasn't there at the tick's start can only
mean its join values. Taking `held` as a frozen snapshot of the draft after steps 1–2 and before the laws
(`Points(t.points.rows)`) makes the probe's join succeed. With it, the three need test modules pass (87). I didn't run
the replay goldens or the full suite under it. It also changes `sem_stimuli.md` §4.1's wording ("held at the tick's
start") into "after records and motion", which that owner section must say. Either way, add a test that joins on a
cadence tick through `Simulation`.

### S1 (SHOULD-FIX) `run.py::NeedLaw.step` / `_step_body`: a newly joined body is charged a full period of plant time it didn't live

`_step_body` passes `period = every * dt_s` for every actor, whatever its age. A body that joins k ticks before a
cadence tick gets one step over the whole period. Measured with the test-only `linear` need (0.1 g/s, 10-tick cadence):
joined at tick 9, its store fell to 9.9000 g after 2 ticks of life, where 0.1 g/s × 0.2 s gives 9.98 g. That's 5×
the drain. The effector mean has the opposite error: the running sum holds k ticks and is divided by the full period,
so `metabolic_rate` at 80 W reads as 16 W for that first step. For a law linear in the effector the integral survives,
but every time-driven term (basal draw, loss to the ambient, a `linear` sink) is booked for time the body didn't
exist. For warmth, the first period after a spawn is wrong by up to N−1 ticks of heat loss. That's the kind of
first-seconds transient an NPC's controller would answer to. It is §8.2's "a cadence-N law reads a per-tick input as
its integral over the N ticks" applied to ticks that aren't the body's.

Fix (*unverified*): count each body's elapsed ticks since its last step (a per-body accumulator beside the sums, or a
join-tick field), and step that body over its own elapsed time with its own mean. Alternatively, align a body's first
step to its join and say so in §8.2. Either way, test a join at tick `N − 1` against the closed form.

### S2 (SHOULD-FIX) Brief point 1: O261 R1 (and R4, R5) against `bodies.md` §8.2: they differ, and the difference is recorded only in the decision record, which code then misattributes to §8.2

Where they agree: §8.2 says a coupling names "the stores it reads and the plant input it writes", and "writes plant
inputs only, never an effector". R1's "read stores only, write plant inputs only" matches. `_check_coupling` enforces
both, with `ValueError` at registration.

Where they differ:
1. **One coupling per plant input** is R1's addition. §8.2 doesn't state it, and R1 itself says "`bodies.md` §8.2
   doesn't forbid it". Yet `registry.py::_one_writer_each`'s docstring attributes the rule to "(bodies.md §8.2)". A
   coupling author who reads §8.2, the owner section, learns nothing of it, and their second coupling into an
   existing input is refused with a `ValueError`.
2. **One plant input per coupling.** §8.2's singular "the plant input it writes" reads as one per coupling.
   `CouplingModule.writes` is a tuple, and the probe and registry accept several. Neither R1 nor §8.2 settles it.
3. **R4** (no wire scale on a site-set store, `BAD_SHAPE`) contradicts §8.2's unconditional "a wire scale as an
   integer rational, or none". **R5** (law names `need/<n>`, `coupling/<c>`, which enter the header) is a header
   contract. Neither is in §8.2, §7.1 or `boundaries.md` §6.3.

Where it must be recorded: CLAUDE.md's one-owner rule puts each contract in its owner section. O261's
`owner_section` names §8.2, but §8.2 wasn't edited. Precedent in this same PR: O262 was folded into §5.2 in place
with "(O262)". The likely reason is §8.2's word budget (5365 words against 5368 on main). Under the rules that means
cutting or moving text, not leaving the contract outside its owner.

Bio-faithful substance of R1, for the owner (NIT-weight, not a defect): R1's reason, that two writers make the value
order-dependent, is avoidable. Plant inputs default to 1, which reads as multiplicative capacity factors, and a
product commutes. Real plants have several independent limits on one capacity: sweat output is capped by dehydration
and by skin wettedness (hidromeiosis). Under R1, adding the second limit means editing the first coupling. That sits
against §8.2's "a coupling into an existing plant input edits no other need" in spirit, though not in letter.

Fix (*unverified*): fold R1's rule, the per-coupling arity, R4 and R5 into §8.2 / §7.1 with "(O261)", cutting
elsewhere to hold the budget. Correct `_one_writer_each`'s citation to O261 R1.

### S3 (SHOULD-FIX) `registry.py::NeedStep` (`file`, `effectors`): PR 1's deferred Bio-faithful SF-2 and SF-3 tests reached their trigger ("PR 3"), landed in neither half, and the interface 3a ships leaves both rules unenforced

PR 1's delta round deferred two tests to PR 3 by agreement: "no need law and no stand-in reads a band, and no plant
law reads `stand_in` (plant: a recording reader)". The checklist line still says "PR 3". O260 cut PR 3 into 3a and 3b
and assigned this item to neither. O260 R2's 3b list (warmth, tissue, irradiance, closed forms, cross-grid,
validation) doesn't name it. 3a ships the interface the rules are about. `NeedStep.file` hands every module's single
`step` the whole `NeedFile`, bands and `stand_in` included, and the same call gets `stores` and `effectors` writable.
So plant and stand-in are one function with one writer token (`need/<n>` is declared the writer of the effectors and
their sums). Nothing separates "the stand-in set the effector" from "the plant law wrote a command". §8.2's list of
what a need law writes ("its own stores, and declared exchange fields") doesn't include effectors, but the stand-in
lives in the module.

The comments "no law and no stand-in reads a band" and "read only by the stand-in" (`need_files.py::NEED_FILE`) are
claims with no check behind them. Scenario: 3b's warmth module sets `metabolic_rate` from a band edge
(`s.file.bands[...]`) or folds a stand-in set point into its plant arithmetic. That passes every gate, and the
NPC's threshold now lives in the world, which is the exact failure SF-3 named.

Fix (*unverified*): either re-point the checklist item to 3b explicitly, with O260 naming it, or make it structural
now. Hand the plant step a view without `bands`, and give the module protocol a separate controller call that sees
stores and `stand_in` and returns effectors, so the plant can't see `stand_in` and the controller can't write stores.
The structural route needs no recording reader, and it's also the seam M20 moves into Maxim.

### N1 (NIT) `registry.py::_need_fields`: no need field can be declared perceivable, yet `core_temperature` is a frozen v1 row

`_need_fields` builds every need field with `perceivable` at its default, False, and neither `NEED_FILE` nor
`NeedModule` can say otherwise. `sem_stimuli.md` §2.2 freezes `core_temperature` (warmth's core store) as a v1 row,
and §7.4 says every model's `reads` names a perceivable field, and that making one perceivable is "a reviewed data
change with a planted test". So 3b must extend the need file format v1 (merged in PR 1) or the module protocol, and
the name lint stops it from special-casing warmth in `registry.py`. Better decided here, where the column was added.

### N2 (NIT) `fields.py` (`held_type`, `held_charged`) and O261 R6: perceivable rows with a declared writer that never writes, and no shipped caller

Both rows are registered `perceivable=True` with `APPLIER` as writer, but no code makes an array for them.
`held_rows.held_rows` is called only from `tests/test_held_rows.py`, and its docstring says the model that delivers
them lands with `phase1/agents`. R6 calls the applier "the one writer", but that is true only of what the rows are
derived from, and the ownership scan has nothing to hold. Also, per-field `perceivable` can't express §7.2's "an
NPC's adapter reads its own body only through bound rows": every body's `held_charged` is equally perceivable, so
whether a model can read another body's extinguisher flag is left to code that doesn't exist yet. Not a leak today:
`Observation` exposes no bodies part, and `adapters/sem` doesn't touch `Frame.bodies`. Worth a checklist line on the
self-only rule with the stimulus model.

### N3 (NIT) `bodies.md` §5.2: a design sentence was deleted without a record

The diff deletes "Neither act has a wire message yet: each joins as a versioned addition with its first client caller
(tile §3.3)". No decision or commit message mentions it. Outside my lens's centre; flagged for Wire integrity.

## Brief point 1, in one line

O261 R1 matches §8.2 on reads and writes. It adds "one coupling per plant input", which §8.2 lacks and which code
attributes to §8.2 anyway, and leaves a coupling's arity open. R1, R4 and R5 live only in the decision record, while
§8.2's text now contradicts R4 (S2).
