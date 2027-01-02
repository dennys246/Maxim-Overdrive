# Step P judge, delta 1: Wire integrity

Reader: Wire integrity, on the fold `520f583d..7a1876e4`, its message and `merge-index.patch`, against 44954db1
(`<scratchpad>/tree`). No suites run; `python3 -I` probes over `runs/panel/`; indexes regenerated on a copy.

## Round-1 findings (Wire): status from the tree

| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | BLOCKER `chains.py::add` counted an overlap as cleared when the retry stopped before step 5; O293 "about half" | **fixed** | `Attempt.faults` now carries `(step, code)` and `stop`. `add` skips a pair unless `b.checked(step, code)` holds. `test_a_retry_that_stops_before_the_faults_step_neither_clears_nor_keeps_it` goes red under "checked always true": it would give (2, 2), not (1, 1). O293's 2/15 and 8/26 match my probe from the recorded `step5_ran`. The one p5 retry stopped `too_small` after step 5 counts as cleared both ways. That case records no step 1-4 fault, so `stop` = `ALL_RAN`. The shipped `attempt()` path is still unguarded; see new finding N1. |
| 2 | SHOULD-FIX: no test reads the committed evidence | **fixed** for what it named first (blinding and tally). The chains part is carried to N1 | `test_specgen1c_judge_evidence.py` builds the page from the two committed runs and pins `sha256:6448c77a…ffcf714`. It decodes `judgements.jsonl` to 7/7/5/4 plus forfeits 5 and 2. That equals O293's 12/9/5/4. It is in `testpaths`. |
| 3 | SHOULD-FIX: the m23 seed 1 note's letters vs the decode | **fixed (recorded)** | O293 now says the note is the other way round and the verdict matches. The second reading (a page/decode mismatch) is ruled out by construction: `judgepage.blind` lays out the page's columns from `b.sides`, the same `Blinding` that `decode` reads. Both go through one `build`. |
| 4 | NIT: 174/239 are fault instances, not attempts | **fixed** | O293 now reads "31 of 88 attempts and 41 of 94". My probe reproduces both. |

## New findings

### N1. SHOULD-FIX: `chains.py::attempt`, where `stop` comes from a real check, is guarded by no test, and neither are O293's chains figures

**Defect.** Every test of the new rule builds `Attempt` by hand through `_a`, which computes `stop` itself. Only
`test_the_objects_it_counts_are_the_ones_the_scorer_scored` runs the real `chain → attempt` path, and it asserts only
`samples` and `made`. Mutate `attempt` to `stop = ALL_RAN`, which drops the step information on the shipped path, and
every chains test stays green. Yet the tool would print the retracted 11/24 and 17/35 again. The evidence test pins
the judgements but not `chains.tally` on the panel runs. Separately, `Checked` already carries `step5_ran`
(`listcheck.py` reads it), and `attempt` infers the same fact from `c.fault.step`. On the panel data the two agree,
but nothing holds them together.

**Failure scenario.** A later change to `attempt`, or to stage 1b's `Fault.step` numbering, brings the overlap count
back to "about half". O293 still says 2/15 and 8/26, and no test notices. Round-1 S2 named this exposure; the fold left it
on the very numbers it corrected.

**Fix (unverified).** Add to the evidence test: `chains.tally` on each committed panel run asserts `parts_overlap`
cleared 2/15 and 8/26, and unchecked 9 and 9. My probe gives p4 as 8 plan_fault plus 1 over_budget, and p5 as 7 plus
2. Optionally, derive "step 5 ran" from `c.step5_ran`.

### N2. SHOULD-FIX: `judgepage.py::decode` calls any A or B pick on a one-sided row a forfeit to the picked side, even when the picked side is the empty one

**Defect.** The condition is `v in SIDES and not all(made)`, so it never checks that the picked side made the object.
The page allows A or B on every row in `JROWS`, including a pick of the empty side. That pick could mean "nothing beats
this broken object". The decode then prints "<empty pipeline> better, the other made no object", which is false
twice: the picked side made nothing, and the other side did make one. The fold message and the docstring say "a pick
of the only side with an object". `test_a_pick_of_the_only_side_with_an_object_is_a_forfeit…` covers only that case.

**Failure scenario.** In the next judging round the owner picks the empty side once. The tally credits the empty pipeline
with a forfeit win, and the decision record cites it. The committed data is unaffected: in round 1 I checked that all 7
one-sided picks went to the side with the object.

**Fix (unverified).** Split the two cases (`made[SIDES.index(v)]`), or refuse the empty-side pick on the page and in
`read_verdicts`. Add a test of the empty-side pick.

### N3. NIT: O293 cites `chains.py` for "31 of 88 attempts", a figure chains does not print

`chains.report` prints fault instances (174), not attempts; the figure is right, but the named tool can't reproduce it.

### N4. NIT: `test_specgen1c_chains.py::test_the_object_counted_is_the_scored_attempt_not_the_last` gives `over_budget` step 5

The run data records `over_budget` at step 4; at step 5 `_a` gives it `stop = ALL_RAN`, an attempt that can't occur.

## Checked and sound

- **Merge index.** I regenerated all indexes on a copy of the tree with `scripts/records.py index` ("17 generated
  file(s), 593 record(s)"). Nothing changed, so `decisions_index.md` (seal `74929dcf…`) and every per-design log,
  `npcs_and_sem.md` included, are exactly what `index` writes, with no hand edit. The index has 388 decision rows for
  388 record files, including main's O268–O270 and O291 and the branch's O293.
- **O293 against the data.** 14/40 vs 18/40, the tally 12/9/5/4, 23 two-sided rows at 7/7/5/4, the forfeits 5 and 2
  (25 vs 28 objects), overlap in 31/88 and 41/94 attempts, and 2/15 and 8/26 reached-and-cleared all reproduce. The
  blinding digest matches the file's header and the evidence test.
- **Fold message against the diff.** Each bullet has its code: `faults`/`stop`/`unchecked`; the evidence test;
  `Blinding.made` and the refusal; `type(...) is not int`; `shown`; `read_jsonl` and `exact_keys`; `_jline` from
  `labelpage.LINE`, which keeps the U+0085/2028/2029 escaping; the label from `page_row["label"]` with the digest
  unchanged (pinned); the `jshown` focus rule; `STRIP`/`CSS_END`; the scroll test; the `FileRefused` in place of the
  `assert`; the median "none". One overstatement: "a pick of the only side with an object" (N2). The mutation claims
  fit the tests' shapes. The old count turns the stop-before-step test red, and a missing forfeit split turns the
  forfeit and evidence tests red.

Statuses: 1 fixed, 2 fixed (chains part carried to N1), 3 fixed (recorded), 4 fixed. New: BLOCKER 0, SHOULD-FIX 2,
NIT 2.
