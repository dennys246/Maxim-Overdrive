# Stage 1b build, review round 1: Executor

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: Executor. Each entry point traced on
the path that ships; the package's tests run; a scratch copy mutated; each CLI driven end to end. Scratch evidence in
`<scratchpad>/review/executor/` (`mutate.log`, `m2/mutate2.log`, `mutate.py`, `mutate2.py`, `e2e_make.py`,
`e2e_run.py`, `node_resume.js`, `curved.py`, `e2e/`). The worktree stayed clean at 04837f2.

## Summary

The step 1–5 checks, the loop and plan §6's rule logic hold up well: 211 tests pass in about 11 s. 105 single mutations
of my own: 69 red. The 36 green fall into equality boundaries whole-centimetre replies can't reach, a few real gaps, and
several shipped CLI paths no test executes. The worst defects are in the labelling and scoring CLI the README tells the
owner to run: driven end to end, it prints a C0 ("drift") wrong by a large factor, and it silently merges different
packs into one cell. The D6 recount reproduces every README number; the 58 tolerance-decided pairs are all curved side
contacts (35 box–cylinder, 23 cylinder–cylinder), as claimed.

Counts: 3 BLOCKER, 7 SHOULD-FIX, 7 NIT.

## Findings

### BLOCKER

**X1. `scorer.py::labelled` (with `c0_weighted`, `labelsets.iteration_items`): the reported C0 is wrong for every label
set except the final test's B arms.** Iteration sets weight each drawn item 1.0, so C0 is yes ÷ all samples in the cell.
Driven end to end (frozen copy, fake model, iteration 2, `scorer --draw iteration:2`, all 16 items labelled "yes",
`scorer --labels`): the A3 rerun's C0 printed 0.027 [0.007, 0.053], though 4 of 4 drawn were "yes" and 64% of its 150
samples are C0 candidates; B1–B3 printed C0 = 0.20 with 70% C0 candidates and every label "yes". Brief §5 says drift is
read on C0, and plan §4 draws drift labels every even iteration: the number the owner reads for drift is wrong. Final
test, same defect: C2's C0 counts its unlabelled step-5-faulty C0 candidates as 0 (biased low); under `--cut-s`, S's
B-arm cells report C0 = 0.0 [0, 0] instead of "not measured". No test reaches it: `labelled`, `_c0_by_prompt` and
`score`'s labels branch never run under a test (scorer.py lines 171–191 uncovered); mutations S8 (an unlabelled C1
candidate counts 0) and S9 (C0 ignores `c0_candidate`) stay green. Fix (unverified): weight each drawn item by the
inverse of its inclusion probability (pool size ÷ drawn, per cell); C0 None for any cell whose draw didn't cover its C0
candidates (C2's faulty ones, cut S); a CLI-level test.

**X2. `stats.py::_bounds`: no test pins the interval level the rule uses.** Mutation ST1 (`tail = 100*(1-lvl)` without the
`/2`) computes every interval at 97.5% instead of 98.75% (rule 1) or 98.33% (rule 2); all 211 tests stay green.
`test_intervals_use_the_bonferroni_levels_and_each_statistics_own_generator` checks only the `level` metadata and a
monotone comparison the mutant still satisfies. Rule 1 and rule 2 read exactly these bounds. Fix (unverified): assert
`lo` and `hi` against `np.percentile` at 0.625/99.375 on a fixed draw vector, or a known binomial case.

**X3. `rules.py::_with_parts` / `test_specgen1b_checks.py::test_step_5_reports_every_fault_with_primitive_and_plan_indices`:
the plan index in step 5 faults is never asserted.** Mutation RU1 (`out["part"] = 0`) stays green: the test's r1 case
stops at `plan_rest`, its step 5 assertions use B0 (no plan), and the loop tests' OVERLAP has primitive i in part i. If
the mapping broke, B2, B3 and C2 would feed the wrong part number (brief §4, H2's mechanism) and nothing would go red.
Correct today; the test can't fail. Fix (unverified): an r1 reply whose overlapping primitives sit in parts other than
their own index (e.g. primitives 2 and 3 in parts 1 and 0), asserting `part`, `other_part` and the fed-back sentence.

### SHOULD-FIX

**X4. `scorer.py::_cells` / `load`: runs of different packs or iterations merge into one (model, arm) cell without
refusal.** The README says `--runs <dir>/*.jsonl`; run.py writes every iteration into one `--out-dir`
(`p01-tuning-k02-…`, `p02-tuning-k04-…`). Verified: a `pack_02` added and iteration 4 run into the same directory;
`scorer` exited 0 with 40-sample cells mixing both packs and an objective over both; `--draw iteration:k` would also
draw from the older pack on shared slice prompts. Fix (unverified): refuse more than one pack per cell, or key cells by
pack.

**X5. `scorer.py::load` / `score`: verdicts are re-derived on the live `src/` and `data/` without checking the run
header.** `place`, densities and `agent_text` come from the current tree; `load` compares only `head["frozen"]`. Once
the S steps land, or `materials/core.yaml` changes, rescoring committed runs silently changes M1 and C1; plan §6 says
the frozen numbers stay the pre-registered result. Fix (unverified): refuse, or at least report, when `src_tree`,
`data_sha256` or `lockfile` differ from the current tree.

**X6. Label page resume (`labelpage.py::substitutions`, the load handler): a file without a header is accepted.** The
docstring says a resume refuses another set's or version's file; the injected check fires only on a `kind == "header"`
line. Verified with node on the built page's handler: stage 1's `labelling/labels.jsonl` (no header, same `r0NN` ids)
loaded 17 labels into set k02 with no refusal; a save then stamps k02's header and `labels.read_labels` accepts them.
Rows before a mismatched header are also merged before the refusal returns. Fix (unverified): parse the whole file
first; require line 1 to be this set's header; then apply.

**X7. `reply.py::convert`: the 300 cm reach boundary is untested.** Mutation R1 (`reach >= reach_cm`) stays green. 300 is
grammar-allowed and common, so the mutant would refuse valid 300 cm objects in every B arm. Fix (unverified): a
reach-exactly-300 case that passes, for a box and for a cylinder edge.

**X8. `loop.py::run_sample`, `outcomes.py::_b_outcome`: the context-overflow → truncated mapping is untested.**
Mutations L8 and O5 stay green. An overflow arrives as `Reply("", None, …, context_overflow=True)` (stage 1's
`generate.py`); without the mapping it becomes a parse failure, fed back and retried instead of ending the loop. Fix
(unverified): a FakeModel overflow reply, asserting the class is truncated and the loop ends.

**X9. Shipped CLI paths run under no test.** Never executed: `scorer --labels / --decide / --decide-skip / --draw /
--test-prompts`, `labelsets.page_prims`, `run._run` past `provenance()`. scorer.py branch coverage 52%; `spikes/` is
outside diff-cover. Green as a result: SC1 (`--decide-skip` ignored), LB4 (the key's weight read as 1.0, breaking C0's
×4 through `read_labels`), RUN2 (the recorded `scored` index wrong). My end-to-end drive worked (draw, page, labels,
score, decide-refusal, `run.main` for b-arms and a3-rerun with a faked server). Fix (unverified): one CLI test per path
on the frozen copy the `--check` test already builds.

**X10. `scorer.py::score`: `--decide` without `--labels` is silently ignored.** Verified: exit 0, no `decision` key. At the
final test this reads as "ran the rule". Fix (unverified): `ap.error` when `--decide` comes without `--labels`.

### NIT

**X11. `solids.py`: 14 green boundary mutants that change no verdict from whole-centimetre replies.** Unreachable
(exact-tolerance equality): M3, M4, M7, M20–M22, M25, M26 (M3: (10N−1)² = 100m has no integer solution). Equivalent (the
patch or arc check already decides): M6, M8, M9, M18; the rect–rect corner branch of `_within` is dead for decisions.
M17: `and`/`or` of the two arcs differ only at second order; no whole-cm case found. M10, M11: containment equality
reachable only under 1 mm of height. Fine for the spike, but "each rule proven" covers rules, not their boundaries.

**X12. `scorer.py::cell_metrics`: S2 doesn't match brief §5 ("steps 2 to 5").** It counts step 1 `parse_failure` for B
arms; the A3 rerun counts only step 5, not its steps 2–4 code (O3 green).

**X13. `outcomes.py::_b_outcome` takes `pack` and never uses it,** though the docstring says it re-checks with the pack
the header names.

**X14. CLI error handling: tracebacks instead of `refused:` lines.** `labelpage.main` on FileRefused; `scorer --draw` on
FileExistsError; `scorer` without `--test-prompts` on a test run (KeyError); `scorer --check` when the child refuses
(CalledProcessError); `check` rewrites `--out` only in its separate form, so `--out=x` crashes.

**X15. README: "Every entry point refuses a tree without a `freeze.sha256`" is not true:** `labelpage`, `recount_d6` and
`probe_grammar` don't check the freeze (the probe can't: W14 runs before it).

**X16. Untested refusals and seeds (all green):** key `drawn_as` check (LB6), duplicate key id (LB9), manifest duplicate
line (F5); the page's "exactly once" relaxed to "at least once" (LP1); the iteration label seed without `+ k` (LS6);
`constrained` from `schema_digest` (O6, C2 only); the hull edge in the centre-of-mass check (RU2, diagnostic).

**X17. `reply.py::_reach_cm` ignores a cylinder's z top (R3b green).** The grammar bounds z to 300; only unconstrained C2
could reach it.

## Mutation proofs (mine)

| Area | Red | Green |
|---|---|---|
| solids | M1 M2 M5 M12 M13 M14 M16 M17b M19 M23 M24 M27 | M3 M4 M6–M11 M17 M18 M20–M22 M25 M26 (X11) |
| plan_ref / plan_rest | P1 P1b P2 P3 P4 P6 P7 | none |
| loop | L1 L1b L2 L3 L4 L4b L5 L9 | L8 (X8) |
| check gating | C1 C2 C3 | none |
| reply reach, H3 | R2 R3 R4 RE1 | R1 (X7), R3b (X17) |
| scorer rule 1, 2, C0 weight, level, require_labels, frozen, duplicates | S2 S3 S4 S5 S6 S6b S7 S10 S11 | S1 (≥ vs > at P, NIT), S8 S9 (X1), SC1 (X9), ST1 (X2) |
| label readers | LB1 LB2 LB3 LB5 LB7 LB8 | LB4 (X9), LB6 LB9 (X16) |
| freeze | F1 F2 F3 F4 F6 | F5 (X16) |
| outcomes, labelsets, records, feedback, run, prompts | O1 O2 O4 LS1 LS2 LS3 LS5 RC1 RC2 RC3 FB1 FB2 RUN1 PR1 PR2 PK1 | O3 O5 O6 LS4 (equivalent for C0) LS6 RU1 (X3) RU2 LP1 RUN2 |

## D6 recount

| Run | M1 passes | overlap | disconnected | either | README |
|---|---|---|---|---|---|
| R-A3 | 1,125 | 643 | 134 | 710 (63.1%) | matches |
| S-A3 | 683 | 325 | 29 | 344 (50.4%) | matches |
| R-A2 | 814 | 453 | 107 | 512 (62.9%) | matches |

Pairs 106,546; tolerance decides 58 pairs (all apart → touch) and 7 of 2,622 verdicts; all match the README.

## Checklist "Spec generator stage 1b"

| Item | Status | What I read or ran |
|---|---|---|
| Labels format, versioned, optional `failures`, reader refuses unknown value or version (W11) | done; resume partly | `labels.py`, tests, LB1–LB8 mostly red; the page's resume accepts a headerless file (X6) |
| Stage 1b's own entry points; no stage 1 branch reached by name (W16) | done | `arms.py` flags, `run.py`, `outcomes.py`; only "A3"/"A0" parse modes and A3's own `run_sample` pass stage 1 names; C2 refuses (plan §9) |
| Grammar key order and integer ranges on the frozen build (W14) | partly | `probe_grammar.py` built and tested, covering every keyword pack 1 uses; not run on the frozen build at review time |
| Step 5 exact overlap (§4.2); each code's test proven by deletion; `src/` cross-check when the S steps land | overlap done; deletion partly; cross-check not done (correctly deferred) | `solids.py` against §4.1, §4.2, §8.4; D6 reproduced; boundary mutants in X11 green |
| Feedback sentences: one per code, tested for indices and no model text (E14, W15) | done, one gap | FB1, FB2 red; the plan index those sentences carry isn't pinned (X3) |
| (O100, added on PR #93) | not read: the checklist on 04837f2 doesn't carry it | — |
