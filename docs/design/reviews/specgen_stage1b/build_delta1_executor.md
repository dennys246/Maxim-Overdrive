# Stage 1b build, delta round 1: Executor

Reviewed: the fold 04837f2..1de3889. Lens: Executor. Each fold traced on the shipped paths (the scorer CLI end to end
with an A3 rerun, the page's resume handler in node, run headers and freeze); the package's tests run (283 pass in
place); 99 single mutations on a scratch copy at 1de3889, each against the full suite (`-x`). The scratch copy is a git
repo of its own (stage 1's `engine_tree` needs a committed `src`; its commits are unsigned throwaways). Evidence in
`<scratchpad>/review/delta/`: `xd_mutate.log` and batch 2's output, `xd_muts.json`/`xd_muts2.json`, `xd_a3.py`,
`node/run.js`, `fix/`.

A process slip, undone: a helper script wrote `xd_muts2.json` into the worktree root; it was moved out within the
minute; `git status` clean, HEAD 1de3889.

Mutation tally: 99, 66 red, 33 green. Of the 33 green, 4 hit pre-fold lines outside this round (SP2, SP3, SD6, OU5); 3
are equivalent (LS2 and LS3 for DB3's independence property, ST2 because the bootstrap seed is 0); the rest below.

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| X1 | open, in part | Fixed for the B arms; still wrong for the A3 rerun at every even iteration, the drift number X1's scenario named (XD1) |
| X2 | fixed | `stats.bounds` tested against `np.percentile`; ST1 (no `/2`) red |
| X3 | fixed | `test_step_5_faults_name_each_primitives_own_part`; RU1, RU2 red |
| X4 | fixed | `runset._one_pack_per_cell` and `_context`; RS1, RS2, RS4 red; RS3 green (XD3) |
| X5 | fixed | `provenance.drift` plus `runset.load`; PV1–PV3, RS5, RS6 red |
| X6 | fixed in code; guard is a manual run | Driven in node on the built handler: stage 1's labels refused; a good file loads 2; another set, an unknown id, a duplicate id, a second header, a missing `failures`, a `null` row, an array row and a numeric note each refused whole; an empty file refused. The gate can't fail on the handler's logic (LPG3–LPG6 green); the README says so |
| X7 | fixed | RP6/R1 red |
| X8 | open, in part | The loop's mapping is fixed (LP8 red); the re-derivation's in `outcomes._b_outcome` (`finish = "length" if x.get("context_overflow")`) is untested: O5 green. Round 1 named both L8 and O5; an overflow attempt re-derived without that line becomes a parse failure, not truncated |
| X9 | open, in part | The scorer CLI paths are tested (SD1, SD3–SD5, SM1 red). Untested: `run._run` past `provenance()` (RUN2, RN1 green); `--draw test` on a non-test run set (SD2 green); `scorer --check`'s new `_with_out` and child-failure branches (XD2) |
| X10 | fixed | `parse_args` errors; the test asserts it |
| X11 | rejected (author), accepted | Boundary mutants unreachable from whole-centimetre replies |
| X12 | fixed | `s2_codes` steps 2–5 for both kinds; OU2, OU3 red |
| X13 | fixed | The pack is read (DB5's digest check); OU1 red |
| X14 | fixed | `refused:` lines in `labelpage.main` (LPG1 red) and `scorer.main` (SM1 red); a missing `--test-prompts` is a FileRefused; `check` parses `--out=` |
| X15 | fixed | The README names the three entry points that don't check the freeze |
| X16 | fixed, in part | LB6, LB9, F5, LS6 red now; LP1's rejection (equivalent) accepted. O6 (`constrained` from the digest) still green, neither addressed nor rejected in the fold account; RU2 (hull edge) not rerun |
| X17 | open (test gap); round 1's wording was wrong | Correction: the code does read a cylinder's z top, so "ignores" was false. But "already covered" is false too: R3b (drop `int(top)` from `_reach_cm`) stays green at 1de3889; the exact-300 test passes with or without the top; no test fails for a cylinder whose top exceeds 300 |

## New findings

### BLOCKER

**XD1. `scorer.py::labelled` with `labelsets.py::iteration_items`: the A3 rerun's C0 and C1 at every even iteration are
divided by all 150 dev samples, though the draw covers only the slice's 20 prompts.** `iteration_items` draws the A3
cell's four from slice C0 candidates, each weighted slice candidates ÷ 4; `labelled` divides the weighted sum by every
sample in the cell, all 150, since `run.py` runs `a3-rerun` on the whole dev pool. The drift number brief §5 reads is
biased low by about 150/20. Driven end to end through `scorer.main` (`<scratchpad>/review/delta/xd_a3.py`): B0–B3 on the
slice plus an A3 rerun on all 150 dev prompts; `--draw iteration:2`; all labels "yes"; the A3 cell has 17 C0 candidates
across 150 samples, 2 on the slice; printed C0 0.0133 [0, 0.033] against the right 2/20 = 0.10. The fold's unit test
uses a 20-sample A3 cell with no off-slice prompts, and the CLI test has no A3 rerun, so neither sees it. Fix (verified
on the CLI drive): restrict an iteration-labelled cell's population to its slice's prompts before the rate; in
`<scratchpad>/review/delta/fix/`, filtering `cs` to `prompts.slice_ids(k)` for a `kNN` set printed C0 0.10 over 20
prompts, B1's C1 staying 0.7. Unit tests with `p000`-style ids would need slice ids; add an A3 rerun on the full dev pool
to the CLI test.

### SHOULD-FIX

**XD2. `scorer.py::_with_out` / `check`: the fold's DB7 and X14 branches run under no test that can fail.** Green with all
283 passing: SC1 (`--rescore-on-this-tree` not forwarded), SC2 (`--labels` not forwarded), SC3 (a failing child no longer
reported), SC4 (`--runs` not made absolute). The only `--check` test passes absolute paths and neither labels nor the
rescore flag. Under SC1, `scorer --check --rescore-on-this-tree` (plan §6's rescore once S steps land) refuses in both
children; under SC2, `--check` with labels silently digests a label-less output and reports PASS, checking a different
output from the one handed over. Fix (unverified): one in-process `check` test with relative paths, `--labels`/
`--labels-dir` and `--rescore-on-this-tree`, asserting the children's argv; one with a refusing child, asserting exit 2
and the `refused:` line.

**XD3. `runset.py::_context`: the "A3 reruns of more than one split" refusal and the `--draw test` split refusal are
untested.** RS3 (`if len(a3) != 1` → `if False`) green: an A3-alone scoring of a dev and a test file would merge into one
`R/A3` cell, `a3.pop()` picking the split arbitrarily. SD2 (`scorer._draw`'s `ctx.split != "test"` removed) green:
`--draw test` on tuning runs would write a "test" key from tuning samples. Both are fold-added refusals. Fix
(unverified): two `pytest.raises(FileRefused)` cases.

### NIT

**XD4. `test_specgen1b_checks.py::test_a_value_beyond_the_coordinate_domain_is_out_of_range_before_anything_converts_it`:
"just past §2.1's 100 m domain" is `10**6 + 1` cm (10 km).** 100 m is 10,000 cm. IN3 (`// 1_000`, a 1 km limit) and RP3
(`>` → `>=`) stay green; a 200 m reply would then be refused for its reach, not its domain: same outcome class, a
different cause and sentence. Fix (verified by arithmetic): `10_001` and `10_000`.

**XD5. Untested typing folds:** LB7 (the key header's `cut` made optional) green: a key without `cut` would then crash on
`head["cut"]` with a KeyError, and a labels header carrying `cut` would be accepted. RC4 (dropping `_whole(scored)`)
green. RN1 (the A3 rerun header's `retries`, WB10) green.

**XD6. `outcomes.py::Outcome.run` is written and never read** (OU4 green). The fold account says it "carries the run";
the context is decided in `runset._context` from the headers. Remove the field or use it.

**XD7. `test_specgen1b_loop.py::test_the_reader_holds_every_pack_to_the_briefs_section_6`:** the first edit's
`... .update() if False else ...` is a dead branch, and the `_OVERLAP_ALLOWED` check it means to prove stays green (PK3),
because the positive "never overlap" check catches the edit first.

**XD8. Count mismatch:** the fold account says 50 mutations, the commit 51.

## Checklist "Spec generator stage 1b" (set from the tree)

| Item | Status | What was read or run |
|---|---|---|
| Labels format and reader (W11) | done | `labels.py` refusals red (LB1–LB6, LB9, LB4o); the page's resume verified in node; its JavaScript guarded only by the manual Chrome run (README) |
| Own entry points (W16) | done | Unchanged since round 1; `B_ARMS` derived from the flags (AR1 red); the instrument refuses a rule arm outside it (IN1, IN2 red) |
| Grammar on the frozen build (W14) | done, with caveats | `evidence/probe_grammar_S.json`: build 10621, model S, 40 replies, 0 violations; its pack hash `7bc2…` is pre-fold pack 1, but the `schemas` are identical at 1de3889, so the grammar evidence holds. That run didn't count truncated replies; model R wasn't probed; the docstring's example (60) doesn't match 40 |
| Step 5 exact overlap; deletion proofs; `src/` cross-check | done; cross-check open (correct, waits for S1) | D6 unchanged; O102's readings in `instrument.yaml` |
| Feedback sentences (E14, W15) | done | X3's plan index pinned (RU1, RU2 red); never-fed raises (FB1 red); WB6's numbers tested |
| O100 (PR #93) | not on the checklist | `git grep O100 docs/plans/checklists.md` finds nothing; O100 is held by `test_no_set_writes_an_svg_and_no_module_reaches_stage_1s_svg_renderer` |

## Summary

The fold holds for almost everything it claims; these mutations confirm the commit's 51-red claim for the mechanisms
it tested. The exception is the drift estimate: X1 is fixed for the B arms but not the A3 rerun, the case round 1's
scenario named, still about 7.5× low on the shipped CLI path (XD1, BLOCKER). Also open: X8's re-derivation half (O5),
X17's test gap, X9's remaining CLI paths and `scorer --check`'s forwarding (XD2), two untested refusals (XD3).

Counts: 1 BLOCKER, 2 SHOULD-FIX, 5 NIT.
