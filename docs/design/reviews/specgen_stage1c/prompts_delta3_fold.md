# Prompt review, delta 3: the fold

Delta 3 (`prompts_delta3.md`, one reader for the executor, trust and text lenses) read delta 2's fold: 0 BLOCKER,
1 SHOULD-FIX, 4 NIT. The statuses below the line are the author's proposals; the reviewer's are in its report.

**Statuses the reviewer set on delta 2's findings:** fixed: D2-1, N2-b, D2-2, D2-4, D2-5, E2, E3, E4, E6/D10, N2-c,
N2-d; fixed in part: D2-3, E5; deferred: N2-a, D11; no change: E7; open: E1.

**A correction to delta 2's fold table:** its "312 tests pass" left out that the coverage command exits non-zero, at
99.96% against `fail-under=100`, for one branch in `tests/conftest.py` (`9->exit`) that no delta touched. Every source
module is at 100%.

| Finding | Proposed | What |
|---|---|---|
| E1 `over_budget` names width to a heavy object | fixed | The reviewer's third option, which changes no check: "the object weighs more than 500 kg, or a primitive reaches below 0 cm on some axis". Step 2 holds every high side to 300 cm, so that is the only way an object reaches step 4 too wide; a new test shows a high side past 300 cm stopped before step 4 with no schema, and it went red with stage 1b's reach check disabled. |
| E5 `source` half | no change | `source` is defined beside the other keys; the numbered list shows what the parts are, and a guessed `source` changes no check. |
| F1 `text_hashes` reads the files when called | deferred to step 5 | The runner hashes the bytes each loader parsed. Nothing runs a batch before then. |
| F2 every arm names all three files | fixed by stating it | Brief §9, O165a (4) and `records.pipeline` say the three files are named read or not: a fixed set no runner can trim, at the cost of a split pipeline on an edit to an unread file. |
| F3 N2-a names the wrong field | fixed | Plan step 4 says the hosted object's `name`. |
| F4 the dry run's go | fixed | Approved (O165b); plan step 4 cites it. |
| F5 "the fewest primitives" | fixed | Reverted to "how many primitives the part will be built from"; the round's later bullet says built parts have at least it. A test holds both. |
| D2-3, D11 | as F4 | Both fire on the dry run. |

**The rounds stop here (owner, 2026-12-12: "stop the rounds").** This is the third paper round
on the prompt text, and each has found new SHOULD-FIX items in text the previous fold added, the point at which the
charter stops paper rounds; what is left is mechanism (F1) and the owner has ruled the rest: O165a confirmed, A14 kept as is and the dry run approved (O165b). Checks after this fold: 313 tests pass; source modules at 100% branch coverage;
mypy shows only stage 1b's `jsonschema` stub error; ruff is clean.
