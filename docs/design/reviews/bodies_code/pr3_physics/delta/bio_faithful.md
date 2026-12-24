# Bio-faithful integration, delta round: 5b PR (3a) fold, 5bbb6b2c..a581d600

## What I read and ran

Read: `BRIEF.md`, `commit.txt`, the whole `fold.diff` for my lens's files (`needs/run.py`, `needs/registry.py`,
`needs/initial.py`, `bodies.md` §3.2/§8.2, `sem_stimuli.md` §4.1, `boundaries.md`, `checklists.md`), round 1's
`bio_faithful.md`, `fold.md`, O263, O266, tile §3.3. In the tree: `simulation.py::_run` (its `held`),
`tests/_needs.py`, `tests/test_need_run.py`, `tests/test_need_laws.py`.

Ran, in `work-bio_faithful/` (import check printed the copy's `simcore`):
- Baseline: `tests/test_need_run.py tests/test_need_laws.py tests/test_needs.py`: 98 passed.
- Plant 1: `NeedLaw.step` back to `period=self.need.every * dt_s`. Red:
  `test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period[10-1]` and `[9-2]` (2 failed, 1 passed).
  Restored.
- Plant 2: `_step_body`'s effector means divided by the full period (`total / (every * 0.1)`) and the store's period
  left prorated. Result: all 98 passed. Restored.
- Probe `probe_bf/joiner_order.py`: two test-only needs, `alpha` and `beta`, at one tick's cadence. Each reads the
  other's `level` and sets its own (3.0 and 4.0). Actor 1 is in `held`, actor 2 is a joiner (draft only). I ran
  both law orders through the law-level harness (`tests.test_need_laws.Store`, `_run`).
- `diff -r src ../tree/src` empty after each restore.

## Status of round-1 findings

| Id | Status | Reason (read from the tree) |
|---|---|---|
| B1 joiner on a cadence tick crashes the tick | fixed | `run.py::NeedLaw.step` reads a joiner from the draft (`before = held if actor in found else store`). The three-case test joins at tick 10, which was the crash case. The crash is gone, but the fix brings in the order dependence in S1 below. |
| S1 a joiner charged plant time it didn't live | fixed (store half) | `<need>.period.ticks` counts the ticks lived, and the period is `ticks * dt`. Plant 1 turns two cases red. The effector-mean half has no test (S2 below). |
| S2 O261 R1, R4, R5 only in the record | fixed | §8.2 now carries R1 ("as its only writer (O261 R1)"), R4 ("none off `body`") and R5 (`need/<need>`, `coupling/<name>`). `_one_writer_each`'s "(bodies.md §8.2)" is now true. A coupling's arity is still open (N2 below). |
| S3 PR (1)'s two Bio tests landed nowhere | deferred, accepted | O263 R3 names 3b. `checklists.md`'s "Deferred from PR (3a)" block names the split and both tests. A stale "PR 3" copy of the same item is still at the "Step 5b" block (N3). |
| N1 no need field can be perceivable | deferred, accepted | Same block: "a need field declared perceivable … for `core_temperature`", trigger 3b. |
| N2 perceivable rows with no writer | fixed | O263 R2. `held_type` and `held_charged` are gone from `src/` except a docstring (N3). PR (4) carries them in the checklist. |
| N3 a §5.2 sentence deleted without record | fixed | tile §3.3 holds the rule ("each joins as a versioned addition when a client caller …"), so the cut lost no contract. |

## New findings

### S1 (SHOULD-FIX) `needs/run.py::NeedLaw.step` / `_step_body`: a joiner's read of another need's field depends on need order, which breaks `sem_stimuli.md` §4.1 as just amended

For a joiner, the fix passes `store` (the live draft) as `held`. `_step_body` then reads other needs' fields as
`(held if r in self.others else store)`, which is the draft both ways. Need laws run in name order on the same
draft. When need A is due on the join tick, it has already stepped the joiner's `A.*` rows by the time need B reads
them. §4.1 (O263) promises the opposite: "other needs' fields and plant inputs at tick start (a joiner's: at its
join), so order changes nothing".

Measured (`probe_bf/joiner_order.py`). Both needs start at 10.0.
- Forward order: `alpha` saw `beta.level` = 10.0 for both actors. `beta` saw `alpha.level` = 10.0 for actor 1 and
  **3.0** for the joiner.
- Reversed order: `alpha` saw **4.0** for the joiner, and `beta` saw 10.0 for both.

The resident body is order-independent and the joiner is not. Two separate contract breaks follow:
- The joiner's first step reads a value its join never set, so "at its join" is false.
- Renaming a need, which reorders the laws, changes a body's first step. That is a value-level effect of a name and
  breaks §4.1's "order changes nothing".

The run is still bit-deterministic, so this is not a determinism defect. The consequence for my lens: a plant
coupled through another need's store (warmth reading hydration, say) gets a first-step input that depends on an
alphabetical accident. That is a stimulus transient of the kind an NPC's controller answers to. Nothing in shipped
play reaches it until two needs read each other's fields: not in 3a, and it is possible in 3b. No test covers it.
`test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order` puts actor 1 in `held` and never
has a joiner.

Fix (*partly verified*): give the need laws a `held` that holds every body as it stood after steps 1–2, before any
need law. One way is `simulation.py::_run` taking a snapshot of `t.points` rows; the other is overlaying the joiners'
join values on the committed store. In round 1, plant `Points(t.points.rows)` cleared the crash and the three need
modules passed. I did not re-run it against this probe, so that half is *unverified*. Add the probe as a test: a
joiner and both law orders, asserting equal reads.

### S2 (SHOULD-FIX) `needs/run.py::_step_body`, `means`: the effector-mean half of O263 R1's proration has no test that can fail

R1 says a joiner's "first period is charged only for the ticks it lived". For a module, that means two things:
`dt_s = ticks * dt` and `means = sum / (ticks * dt)`. Plant 2 divides the means by the full period and leaves the
period prorated: all 98 need tests pass. The new test drives the `linear` probe, whose law reads no effector.
Round-1 S1 measured this half: `metabolic_rate` 80 W reads as 16 W in a joiner's first step. Warmth in 3b is the
first law that reads an effector mean, and it would inherit an unguarded divisor. CLAUDE.md's "prove a guard by
deleting what it guards" applies, and the commit claims R1 is tested.

Fix (*unverified*): extend `test_a_body_is_charged_only…` with a `Meter` need (it records `s.means`) at a constant
`draw`. Join at tick 9 and assert that the mean equals the constant and `dt_s == 0.2`.

### N1 (NIT) `bodies.md` §8.2: the word-budget cut weakened the coupling example's plant/controller line

The example was "dehydration capping the sweat the plant can deliver below what `sweat_rate` commands". It is now
"dehydration capping the sweat `sweat_rate` commands". The old wording put the cap on delivery, with the command
untouched. The new one reads as capping the command, which is the thing the sentence before it forbids ("never an
effector or anything that scales one"). The rule word survives, but the example now points the wrong way. Restore
"delivered" (e.g. "capping the sweat delivered below what `sweat_rate` commands") and pay its words elsewhere.

### N2 (NIT) `bodies.md` §8.2 / `registry.py`: a coupling's arity is still open

§8.2 says "the plant input it writes, as its only writer" (singular). `CouplingModule.writes` is a tuple, and the
registry accepts several. Round-1 S2's point 2 is not addressed by text or by a refusal. Either refuse
`len(writes) != 1` at registration or write "the plant inputs it writes".

### N3 (NIT) stale copies after the deferrals

- `checklists.md`'s "Step 5b" block still lists "no need law and no stand-in reads a band … (Bio-faithful SF-2,
  SF-3; PR 3)" beside the new 3b entry. That is two triggers for one item, and one of them names a PR that no longer
  exists as one.
- `core/item_types.py`'s module docstring says "``held_type`` … carr[ies] it", but O263 R2 removed that field until
  PR (4).
