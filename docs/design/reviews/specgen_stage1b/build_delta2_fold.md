# Stage 1b build, delta round 2 fold: the author's account

The six delta 2 reports in this directory (`build_delta2_*.md`) read 1de3889..15f2f80. This is the author's account of
how each new finding was folded. **Every status is the author's proposal** (O25); the next delta round's readers set
them. The owner ruled three points (2026-11-30): a run that stopped short is named and the rule refuses it (SA2); brief
§4 states step 4's engine-written exception (BN1); plan §5 cites O103 (SA3, WN3).

## How fixes were checked

Every code fold has a test, and every new guard was proven by deletion: 27 single mutations, each on the mini against
the tests that guard it, with caches removed and bytecode writing off; all 27 red (the list is in the fold commit). The
package's tests pass (348). Two corrections to delta 1's account are made in place: its WD2 row (XN6) and its
AD3/AD4/BB3 row, which claimed O103 covered the brief's part of step 4's exception (BN1). Its W14 row now cites code,
not an unreachable WIP commit (WN4).

## SHOULD-FIX

| Id | Fold | Proposed |
|---|---|---|
| SA1, WN1, DR1 | The seed is the frozen instrument's: `runcell.run_cell` and `a3_sampler` take it from `inst`, and `run.py` no longer passes one. `runset._check_prompts` refuses a sample at any other seed. Tests: a sample's seed edited to another is refused; `run.main`'s files carry the instrument's seed | fixed |
| WN2, TE1 | `_check_prompts` turns `slice_ids`' `ValueError` for an iteration outside the plan's range into a refusal naming the file; tested at 0, 11 and -1 | fixed |
| TE2 | `strict.read_jsonl` refuses an unreadable file or path, bytes that aren't UTF-8, an integer past the digit limit, nesting too deep, a repeated key and NaN or Infinity, each naming the file and line (the wire's strict JSON). Tested through `records.read_run` | fixed |
| SA2 | `runset` records each run that stopped short (file, kind, prompts missing); the output lists them under `run_set.incomplete_runs`; `scorer.require_complete` refuses plan §6's rule when a B-arm or C2 run is short (owner). Tested in `runset` and through the CLI | fixed |
| SA3, WN3 | Plan §5's parenthesis now cites O103 (owner) | fixed |

## NIT

| Id | Fold | Proposed |
|---|---|---|
| XN6 | `require_complete` also refuses the rule when a decided model has no runs of an arm the rule reads (a test A3 rerun scored alone crashed at `decision`) | fixed |
| BN1 | Brief §4: "no name (step 4's engine-written `code (field)` excepted)" (owner); cuts keep the brief at 2,499 words | fixed |
| NA2 | Brief §4 step 2 cites O103 for `domain` too; the README cites O103 for step 2's outcomes in place of restating them | fixed |
| NA1 | `labels.iteration_set`, `TEST_SET` and `set_name` build every label set's name; `labelled` takes the slice's population from the scorer, not by parsing the name | fixed |
| NA3 | Kept: the run kinds are frozen together, and `records._check_header` refuses an unknown kind before `_check_what` reads it | rejected (reason above) |
| TE3 | `labelpage._number` and `labels._key_row` hold integers below 2**53, as the wire's strict JSON does, so a huge integer is refused, not an `OverflowError` | fixed |
| TE5 | The page refuses a box with min not below max, a cylinder with r ≤ 0 or bottom not below top, and an items file with no items | fixed |
| XN2 | Tests: NaN and Infinity in a primitive are refused (the reader refuses them first in a file) | fixed |
| XN1 | Test: a B arm labelled `a3-rerun` on `stage1-a3` is refused | fixed |
| XN3 | Test: an overflowed A3 attempt is re-derived as truncated | fixed |
| XN4 | The `run.main` test runs iterations 1 and 3 | fixed |
| XN5 | `TEST_IDS` are possible dev prompts outside slice 2 | fixed |
| DR2, TE4 | The fuzz test's step 5 floor is 50, above the 41 the replaced generator reaches; `domain`, reached once, is held by its unit test, not a floor | fixed |
| DR3 | The two-hash-seed test also draws the final test's set under two seeds, from a frozen copy with a stand-in sealed file | fixed |
| WN4 | See above | fixed |
