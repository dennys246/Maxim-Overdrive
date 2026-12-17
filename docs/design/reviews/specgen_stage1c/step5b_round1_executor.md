# Step 5b (2687b6f): Executor-lens review

Reviewer: Executor lens. Read from the export of 2687b6f (`<scratchpad>/rev5b/tree`). Mutations ran in my own copies
(`<scratchpad>/rev5b/exec*`) with the worktree's venv, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, from `spikes/`.
Baseline: `test_specgen1c_scorer.py`, `_labels.py` and `_view.py` give 95 passed. The whole `specgen1c/tests` run
gives 742 passed and 1 skipped: the skip is the slow exit test, which needs git and so can't run in a `.git`-less export.
I did **not** run `test_specgen1c_scorer_check.py`. No sealed path was opened.

Overall: the load-bearing refusals mostly fail when they're broken: messages digest, extra and missing calls, block,
instrument, draw, two files, sample outside the draw, one kind, verdicts from the replay, and the label reader. But
the **counts the owner decides on** are mostly unguarded. The C1-candidate definition, the parts_budget, step P and
token totals, and four of the five drift fields all survive the whole suite. Two counting defects in the label
scoring were confirmed with probes.

## Findings

### SHOULD-FIX

**E1. `scorer.py::read_label_sets` / `labelled`: the rater is dropped, so a judge's labels count as the owner's R&D labels.**
`labels.read_labels` returns `(rater, labels)`, and `read_label_sets` discards the rater (`_, found = ...`). Brief §7 says
"The owner labels R&D", and a judge labels only in the final test, if J0 passed (§8). Failure scenario: a
`labels.jsonl` with `"rater": "judge"` for set P-b01 is passed with `--labels`. It is scored as yes or not-yes, and the
output JSON doesn't even say which rater it was. Probe (`test_probe_a_judges_labels_are_scored_as_r_and_d_labels`, in my
copy): every candidate labelled yes by `judge` gave `yes` 6 and `c1` 0.3 per pipeline, with no refusal. Also, an owner
set and a judge set of one batch are refused as "labelled in two sets", which names the wrong cause. Fix
(unverified): refuse any rater but `owner` in an R&D scoring, or key the counts by rater and print it.

**E2. `scorer.py::labelled`: a yes on a sample that is not a C1 candidate on this tree counts in `yes` and in `c1`.**
`yes` sums over every label whose sample is in the pipeline's outcomes, candidate or not. `labelled_not_candidates`
reports such labels but doesn't take them out. Failure scenario: after `--rescore-on-this-tree`, a sample labelled yes
is no longer a C1 candidate (say a step 5 fault is now found). Its yes still raises the yes rate, the metric a
mechanism is kept or dropped by (§7). Probe (`test_probe_a_yes_on_a_non_candidate_counts_in_c1`): `yes` 6 against
5 candidates. Fix (unverified): count a yes only where `o.c1_candidate`, and keep `labelled_not_candidates` as the
named count.

**E3. `outcomes.py::Outcome.c1_candidate`: neither condition is guarded.** Dropping `self.step5_faults == 0` stays
green over the whole of `specgen1c/tests` (742 passed). Dropping `not self.m2_flags` also stays green (742 passed). The
scorer tests assert only `0 < c1_candidates < m1 < 20`, which other factors keep true. This property decides what the
owner labels (`scorer.draw`) and C1's numerator. Failure scenario: a refactor drops the step 5 term. Samples with a
`parts_overlap` are then drawn into the blind set and counted as candidates, and every test stays green. The plan
calls it stage 1b's `outcomes.Outcome.c1_candidate`, but it's a second copy, not a call. Fix (unverified): pin exact
counts per pipeline for the fixed `mixed` fixture (m1, c1_candidates, calls by role), or a per-sample table for a few
known keys (a `kept` overlap sample: M1 pass, not a candidate). Better still, reuse stage 1b's definition.

**E4. `runsets.py::drift`: four of its five tree fields are unguarded.** `TREE = ("src_tree",)` stays green over
the whole suite (742 passed), and so does `SPIKES = ("stage1c",)` (the scorer module, 34 passed). So `frozen`,
`lockfile`, `data_sha256` and `spike_tree.stage1` can drop out of the check unseen. The parametrized test covers only
`src_tree`, `spike_tree.stage1c` and `files`. The commit lists "drift" among the guards proved by mutation, which
overstates it. Failure scenario: a run recorded before a lockfile move (another numpy, say) is scored without
`--rescore-on-this-tree` and not named as moved. Fix (verified as a shape only: the test is already parametrized):
add `frozen`, `lockfile`, `data_sha256` and `spike_tree.stage1` to `test_a_run_on_a_moved_tree_is_refused_unless_rescored_and_then_named`.

**E5. `rescore.py::Recorded.__call__`: the seed half of the request check is unguarded.** With
`body["seed"] != c["seed"]` removed, all 34 scorer tests pass. The only S-1 test edits `messages_digest`. Without the
seed check, a call recorded at another seed isn't refused: the replayed record takes the request's seed, so `_differs`
only counts it in `verdicts_disagree`. That contradicts the docstring and the commit ("refuses any request whose seed or
messages digest isn't the one the run sent"). Fix (unverified): add a parametrized case that edits `calls[0]["seed"]`.

**E6. `rescore.py::Recorded.__call__`: replaying an overflowed call is never exercised.** Making the overflow branch
dead (`if False:`, so an overflowed call is answered as a normal 200) stays green (34 passed). No fixture records a
`context_overflow`, because `_runs1c.Scripted` always answers 200. Overflow is an expected case: T1 thinking, and
O165c's cap is set because of it. Failure scenario: a change to how host reads a 400 overflow body, or to
`OVERFLOW_TYPE`, makes the replay either refuse every overflowed sample or re-derive it as a parsed reply. Nothing in the
suite notices until a real run is scored. Fix (unverified): let `Scripted` return the overflow 400 for one prompt's
retry, then assert that the sample re-derives with `verdicts_disagree` False and its call shows `context_overflow`.

**E7. `scorer.py::pipeline_counts`: the cost and step P totals aren't pinned.** `parts_budget_refusals` set to 0
stays green, and so do `tokens` set to 0 and `oor_repeat_samples` set to 0 (34 passed each). The fixtures hold no
`parts_budget` refusal, no world `out_of_range` and no long overlap message, so O164's per-step count, C4 and A8 are
tested only as unit functions on hand-built dicts, never through a run file. Mutating `labelled_not_candidates` to 0
also stays green. Failure scenario: the per-step sum reads the wrong field (`o.list_faults`, say) and reports 0 refusals
for a step whose lists hit the budget. O164 is then judged on a zero. Fix (unverified): one fixture reply that asks for
17 parts, plus exact asserts of each count for the fixed fixture.

### NIT

**E8. `test_specgen1c_scorer.py::test_a_retry_whose_feedback_differs_is_refused_at_that_retry` tests the
extra-calls path, not a retry's S-1.** The edit makes the first attempt pass, so the replay makes fewer calls, and the
test matches "calls the pipeline doesn't make". No test makes a retry's or a round's rebuilt messages differ (the "S-1
for every call" claim). The generic digest check covers them, so the claim holds by code, not by a test. Fix
(unverified): rename the test, or edit a first attempt's reply to another failing reply and match `S-1`.

**E9. `scorer.py::labelled`, `c1` denominator.** `len(outs)` counts every sample of every batch read, including batches
with no label set. When batches 1 and 2 are scored with only P-b01 labelled, the yes rate is roughly halved. Only
`unlabelled_candidates` shows it. Both pipelines are biased alike when their runs are complete, hence a NIT. Consider
refusing `--labels` unless every batch read has its set, or using only labelled batches' samples as the denominator.

**E10. `rescore.py::Rederived.scored` and `list_faults`, `Outcome.list_faults` and `stratum` are never read
downstream.** Setting `Rederived.scored` to `rec["scored"]` is an equivalent mutant (34 passed); the outcome reads the
local `scored`. `list_faults` is computed for every scored object and never reported. These are dead outputs: drop
them or report them.

**E11. `scorer.py::check` writes nothing to `--out`, and a missing `--out` parent raises a traceback.**
`TemporaryDirectory(dir=Path(args.out).resolve().parent)` raises `FileNotFoundError` outside `main`'s try. The
docstring's usage implies `--out` receives the result.

**E12. `labelpage.py` `_SAVE`/`_LOAD` JavaScript has no committed test.** The commit says that save and resume "ran in node
against stubs", but nothing in the tree reruns it. The JS resume check is a hand copy of `labels.read_labels`'s rules.
`read_labels` still guards what the scorer reads, so a JS slip that maps a reason to the wrong button would pass both.
Stage 1b's page has no committed node test either, so this matches precedent.

**E13. `labels.py::read_labels` doesn't check that a key row's step matches the set name's step.** A hand-edited
key can label a T2 sample under `P-b01`. `scorer.read_label_sets` holds the label to the runs' sample keys, but not to
the batch named by its set: a label in set P-b01 of a sample from batch 2 is accepted when both batches are scored.

## Mutations run (each restored after its run)

Against `test_specgen1c_scorer.py` unless noted:

| Mutation | Result |
|---|---|
| `Recorded`: seed comparison removed | **GREEN** (34 passed) |
| `Recorded`: messages digest comparison removed | RED |
| `Recorded`: missing-call check disabled | RED |
| `Recorded`: overflow branch dead | **GREEN** (34 passed) |
| `rederive`: extra-calls check removed | RED |
| `replay_for`: block check removed | RED |
| `_differs` returns False | RED |
| `Rederived.scored` from the record | GREEN (equivalent: the field is unread) |
| `scored_object` on the record's scored index | RED |
| runsets: instrument check removed | RED |
| runsets: draw comparison removed | RED |
| runsets: key-in-two-files check removed | RED |
| runsets: sample-prompt comparison removed | RED |
| runsets: one-kind check removed | RED |
| runsets: `TREE = ("src_tree",)` | **GREEN** (also over all `specgen1c/tests`: 742 passed) |
| runsets: `SPIKES = ("stage1c",)` | **GREEN** |
| `oor_repeat`: any single out_of_range | RED |
| `long_overlap`: `>=` 2000 | RED |
| calls per C1 candidate without rounds = all | RED |
| `parts_budget_refusals` = 0 | **GREEN** |
| `tokens` = 0 | **GREEN** |
| `oor_repeat_samples` = 0 | **GREEN** |
| `c1` over labelled rather than samples | RED |
| `labelled_not_candidates` = 0 | **GREEN** |
| `c1_candidate` without step 5 | **GREEN** (all `specgen1c/tests`: 742 passed) |
| `c1_candidate` without M2 flags | **GREEN** (all `specgen1c/tests`: 742 passed) |

Against `test_specgen1c_labels.py`: label twice, a yes with a reason, rater, blind order by key record, blind order by
prompt only, key id twice, set mismatch, note type: **all RED**.

Probes (my copy only, not for commit): E1 (a judge rater accepted and counted) and E2 (yes 6 > 5 candidates). Both
confirmed.

## Commit-message claims checked

- "Guards proved by mutation: ... the request check ... drift ...": partly. The messages half is guarded and the seed
  half isn't (E5). Drift is guarded for `src_tree`, `spike_tree.stage1c` and `files` only (E4).
- "C4, A8" guarded: as unit functions, yes. As the per-pipeline counts, no (E7).
- "S-1 for every call": by code, through the generic digest check; no test reaches a retry's or a round's (E8).
- "Its save and resume ran in node against stubs": not reproducible from the tree (E12).
- S-3 N4 closed by a golden rather than the digest: acceptable. Separately, a legend edit would also change the
  rebuilt messages, which `Recorded`'s digest check refuses at scoring.
