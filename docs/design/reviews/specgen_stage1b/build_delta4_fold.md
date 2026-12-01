# Stage 1b build, delta round 4 fold: the author's account

Delta round 4 (`build_delta4_executor_trust.md`) read 59d2dae..70c8143 with the Executor and Trust lenses, set TF1 to
TF4, N1 and N2 to fixed, and found two NITs. The same commit folds an owner ruling on the sealed test file. **Every
status is the author's proposal** (O25). Each guard was proven by deletion on the mini (the list is in the fold commit).

| Id | Fold | Proposed |
|---|---|---|
| D4-1 | A reader row with a negative 2**53 literal: the bound is on the magnitude | fixed |
| D4-2 | `_integer`'s message counts characters, as the wire's does | fixed |
| Sealed file format (owner, 2026-11-30) | The sealed test file, written by another session, is version 0 with a `split` name beside `prompts`; its per-prompt keys match the reader. Read from its key names, value types and hash only, never its content (the hash, 1588ab05…5225913, matches the one the owner recorded). The owner ruled that the reader follows the file, so the file and its hash stay untouched: `read_test_prompts` takes version 0 and `{version, split, prompts}`, `split` non-empty text. Tested on stand-in files of that shape; the README's "not verified" line is replaced | fixed (owner ruling) |

The reviewer's observation on `labelpage._number` keeping a bound the reader now owns is noted: it is the only guard
for `_prims_ok`'s direct callers, which the tests exercise, so it stays.

## Delta round 5

Delta round 5 (`build_delta5_executor_trust_wire.md`) set D4-1, D4-2 and the format change to fixed, traced the format
end to end, and found one NIT, folded: D5-1, a test prompt's `family` must be non-empty (as its refusal said) and a
`template` text; proven by deletion on the mini. Its residual risk, that the sealed file's *values* (`hard`,
`single_ok`, strata, unique ids, no stage 1 id) are checked by nobody until the final test, goes to the owner: closing
it means reading the file, which only the owner can authorise.

## Record ids after the merge with main

Main took O101 and O102 for other records (#94, #95) before this branch merged, so this branch's records were
renumbered (`scripts/records.py renumber`): the build rulings O101 → **O103**, the contact-path ruling O102 → **O104**,
the step 2 codes and C0 ruling O103 → **O105**. The review reports and fold accounts in this directory are verbatim
and keep the ids they were written with.
