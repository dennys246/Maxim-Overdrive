# O187 (impossible stratum out, panel runs keyed `panel`): review round 1

Commit eed044b on `phase6/specgen1c-o187`, read by Executor, Architecture and Wire integrity, each on their own
export. Result: 1 BLOCKER, 3 SHOULD-FIX, 7 NIT. The readers' findings are summarized below; the statuses in the fold
table are the author's proposals, for a delta reader to set. The BLOCKER needed the owner's ruling, which became
O187 (3).

## Executor

Ran the suite (663 passed), probed the panel path through `_main`, counted the pool, and grepped for stale wording.
Every factual claim held: 23 of 150 prompts `impossible` (15.3%), both draws filter on `prompts.POSSIBLE`, 117 left to
draw, panel keys name step `panel`, `for_step` is in the header only, and a second panel run is refused within one
`--out` (exit 2 with and without `--resume`), accepted under another.

- **E-1 (SHOULD-FIX), `test_specgen1c_runset.py`:** no test pins N4's refusal; deleting `run`'s `path.exists()` branch
  or dropping `for_step` from the header leaves the suite green.
- **E-2 (NIT), brief §9:** "(step, `final` or `panel`, pipeline, …)" reads like a six-field tuple.
- **E-3 (NIT), O187:** `for_step` is the first step that shows a pipeline, implied but never said; 5b's page depends on it.
- **E-4 (NIT), brief §7, §9:** edited lines run past the wrap width; the panel paragraph's cut isn't in the commit message.

## Architecture

The cut of "never in an R&D batch" loses no contract: §7's batch rule and "chosen once before P" carry it. Word budgets
hold (brief 2,494; plan 2,496; O187 270). Front matter and `amends: [O164]` are valid; the author-set fold statuses
are marked as the author's.

- **A-1 (SHOULD-FIX), `step5a_round1_fold.md` N4 row and plan step 5 "Deferred here":** the scorer's cross-file
  refusal is in O187 and the fold table only, not in the list 5b's builder reads; the row mixes `fixed` and deferred.
- **A-2 (NIT), O187 (2):** "a second panel run … is refused" holds only within one `--out`.
- **A-3 (NIT), brief §7 line 127:** about 140 characters against a 120 wrap.
- **A-4 (NIT), O186:** O187 narrows O186's "dev pool less the panel" but `amends` names only O164.

## Wire integrity

Both parts of the ruling already run on the shipped path; no caller is missing; `specgen1c-run` v1 already accepted
`panel`.

- **W-1 (BLOCKER), O187's last sentence and the N4 row:** a step's batches are independent permutations at one seed,
  so they share prompts (every pair of k05 to k14 shares 1 to 6; the author measured 10 batches holding 102 distinct
  prompts in 200 samples). Their keys collide, so a scorer refusing a key two files hold could not score past a step's
  first batch, and one that doesn't would count repeats twice. The fix is a contract decision.
- **W-2 (SHOULD-FIX), plan step 5 "Deferred here":** the same gap as A-1.
- **W-3 (NIT), the N4 row:** "fixed" overstates a duty deferred to unbuilt code.

## Fold (author's proposed statuses)

The owner ruled W-1 (O187 (3)): a step's batches are disjoint slices of one shuffle, five a pass, and the next pass
reshuffles at seed `1000 + 10i + p` and samples at the next base seed, so no key repeats.

| Finding | Fold | Proposed status |
|---|---|---|
| W-1 | `draws.batch(step, b, …)` replaces `batch_ids(k, …)`; batches numbered 1 to 10 within a step; the instrument is v2 (no `first_batch`, `max_batches` at most 10, sample seed plus passes below 100); file `P-b01-…`; the draw records the pass. Tests: every (prompt, seed) of a step's ten batches is distinct, a pass is disjoint, steps and passes shuffle apart, P's first batch pinned, a second-pass run samples at seed 1. Eight mutants red (disjointness, pass seed, reshuffle, per-step seed, the bound on b, the instrument check, the runner's seed and pass record) | fixed |
| E-1 | test: a panel run for T1 after P is refused with and without `--resume`, bytes unchanged; red with `path.exists()` removed or `for_step` dropped (this test alone) | fixed |
| A-1, W-2 | plan step 5 "Deferred here" names "the scorer refuses a key two run files hold (O187, N4)", replacing TD-4, which O187 (3) retires; the N4 row reads deferred | fixed |
| W-3 | the N4 row reads `deferred` to step 5b's scorer | fixed |
| A-2 | O187: refused into one directory; across directories, by the 5b scorer | fixed |
| E-3 | O187 says `for_step` is the first step that shows the pipeline | fixed |
| A-4 | `amends: [O164, O186]` | fixed |
| E-2 | not changed: a clearer key costs four words the brief, which cannot grow, doesn't have | rejected (budget) |
| A-3, E-4 | §7's new sentence is rewrapped at 120; the commit names the cut | fixed |

## Delta 1 (the reader's statuses, on 9d7858e)

The delta reader set every row from its own export, with ten mutants red: W-1, E-1, A-1/W-2, W-3, A-2, E-3, A-4 and
A-3 **fixed**; E-2's rejection **accepted** (the brief is at its cap; a NIT); E-4 **fixed in part**, brief §9's line
still 122 characters. Shuffle seeds span 1010 to 1059, clear of stage 1b's 1001 to 1004 and the panel's 4000; keys
are unique over ten batches for batch sizes 20 to 117. Four new NITs, folded in the next commit (author's proposed
statuses), and no BLOCKER or SHOULD-FIX:

| Finding | What was wrong | Fold | Proposed status |
|---|---|---|---|
| D-1 | `step5a_round1_fold.md`'s AW-6/TD-4 row still read deferred, though O187 (3) retires it | a closing note there: numbering within a step and `draws.batch`'s bound (tested) retire it | fixed |
| D-2 | the instrument's sample-seed boundary was untested (`>` to `>=` stayed green) and its message didn't match the check | an accept test at sample 90 (last pass seed 99); the message names `sample + max_batches - 1`; the `>=` mutant is now red | fixed |
| D-3 | brief §7 never said what a pass is | "disjoint slices, five a pass", at 2,496 words: "the possible strata less the panel's prompts" became "possible-stratum prompts less the panel's", and "and the owner may stop sooner" a parenthesis | fixed |
| D-4, E-4 | a fold-table line at 161 characters; brief §9's line at 122 | both rewrapped; no changed brief line is over 120 | fixed |
