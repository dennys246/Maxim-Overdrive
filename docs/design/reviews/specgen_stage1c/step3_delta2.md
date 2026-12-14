# Delta 2: stage 1c step 3 (7929305..ffed679)

Reader: Executor, with Architecture, Wire integrity and Determinism eyes. Export `rv3_d2` at ffed679, no .git. Fold
diff: `step3_fold2.diff`.

## What I read and ran

- Read the fold diff in full, both delta 1 reports, `step3_delta1_fold.md`, the edited `step3_round1_fold.md`, plan
  steps 2 to 6, O164, `t2.py`, `listcall.py`, and stage 1b's `reply.py` and `loop.py` hosted path (O110).
- Imports resolve to the export (`rv3_d2/spikes/specgen1c/t2.py`, `.../listcall.py`, `.../specgen1b/loop.py`, checked
  by a temporary test that I deleted afterwards).
- Ran with the build venv, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`:
  - `pytest spikes/specgen1c/tests`: **475 passed** (472 plus the three new tests);
  - `ruff check` and `ruff format --check` on `spikes/specgen1c`: clean;
  - `mypy` with the gate's config: no issues in 189 files.
- Mutation: `scratchpad/d2mut/mut.py` applies one mutant at a time, in sequence. Each replacement is asserted to occur
  once. The harness runs the whole `spikes/specgen1c/tests` with `-x`, then restores the file and checks it with
  `filecmp`. At the end, `cmp` of `t2.py` and `listcall.py` against copies taken before the first mutant: identical.
- `wc -w` on the plan: **2,495**, the number the fold table states (budget 2,500).

## Mutation results (whole suite)

| Mutant | Result | Killed by |
|---|---|---|
| `fed_back`: count sentences before stage 1b's | RED | `test_stage_1b_s_faults_come_before_the_count_in_one_turn` |
| record `faults`: counts before stage 1b's | RED | same |
| `insert(..., grammar=False)` | RED | `test_a_fenced_geometry_reply_is_read_under_the_grammar_and_refused` |
| `check_attempt(..., grammar=False)` | RED | same |
| refusal by name (`t.arm.name != "B3"`) | RED | `test_an_arm_is_judged_by_its_flags_not_its_name` |
| refusal by flags **and** name | RED | same |
| warning passes `prompt=""` | RED | `test_a_budget_refusal_warns_as_it_happens_...` |
| warning passes `seed=0` | RED | same |
| warning passes the call's seed (`call_seed(seed, LIST, ...)`) | RED | same |
| warning prints the whole prompt (`{prompt!r}`) | **SURVIVES** | none |
| warning cuts at 30 characters | **SURVIVES** | none |
| warning without `!r` (`'{prompt[:40]}'`) | **SURVIVES** | none |

The fold's three new tests each fail when their own mechanism breaks, as the fold table claims. The D3 test also kills
the subtler mutant, a name check added on top of the flags. The three survivors are in D4's new text (N-1 below).

## Answers to the questions asked

**Is `prompt[:40]!r` safe for any prompt string?** Yes, as it stands.
- I probed it with:
  - embedded newlines and both kinds of quote;
  - ESC (`\x1b[31m`) and U+202E (right-to-left override);
  - accented letters, an emoji, and 25 copies of `e` plus a combining accent.
- `repr` escapes `\n`, `\x1b` and `‮`. None of `\n \r \x1b ‮` reaches the output. Quotes are escaped. The
  output is at most about 4 × 40 + 2 characters.
- Printable non-ASCII is kept as written. That is safe on stderr, whose `errors` is `backslashreplace` (checked), so
  `print` can't raise on an ASCII console.
- A 40-code-point cut can split a combining sequence. That affects only how the text looks.
- None of this safety is under test (N-1).

**Does it leak anything into records?** No.
- The warning goes only to `warn` (by default `print` to stderr). No record field receives it.
- The record already carries the full prompt (`SAMPLE_KEYS` has `prompt`, and the key has `prompt`), so the warning
  reveals nothing new.
- In the final test the warning would print sealed-set text to stderr, but by then the set has been unsealed (plan
  step 6's exit test). That is not a new exposure, provided nobody commits run logs; that rule already holds.

**The plan edits.**
- Step 3 now says "counted per sample, O164". Step 5's "Deferred here" says "it counts a step's list refusals by code
  (O164)", which covers `parts_budget` per step and also O164's "every list refusal is counted by code". So each count
  is stated once.
- The capital "Both" is fixed.
- "`parts.PACK_4` becomes pack 5" became "pack 5 replaces pack 4". That is more accurate: `PACK_4` now lives only in the
  tests' `_support1c.py`.
- Dropped from step 3:
  - "in step order" for stage 1b's sentences. The order is stage 1b's own feedback order, which the `t2` docstring
    still states, and the `sorted` mutant was equivalent in delta 1.
  - "which `insert` and step 1 are given". That is mechanism, not contract.
  - Neither drop loses a contract.
- Step 6 gains the hosted-path item for T2's and T3's loops (SF-A). See N-2 for its wording.
- The hunks touch no heading. Total: 2,495 words.

**The round 1 fold table's reviewer column, row by row against both delta 1 reports.** Faithful on every status, with
three small departures:
- **S4:** the column copies only Exec's status: "fixed; leftovers D5, D7". AWD's Arch SF3 row adds "(The Exec S4 row
  shares this half.)", which marks S4's second half open from AWD's side. The SF3 row records that "open", but the S4
  row doesn't.
- **Det SF-1:** "fixed; hash deferred (both)". AWD wrote "fixed", with the reason "As SF2", which carries the hash
  deferral. Acceptable.
- **Det NIT3:** AWD's remark, "step 6's new frozen instrument is the moment to hold `t.inst.retries == RETRIES`", is
  carried nowhere: not in the column, not in plan step 6. It was a remark, not a status, so this is a NIT at most (N-3).

Everything else matches, including the delta 1 fold's corrections section. Every delta 1 finding has a row in
`step3_delta1_fold.md`: Exec's D1 to D7, and AWD's SF-A, SF3, NIT B, C and D.

## Findings

No BLOCKER. No SHOULD-FIX.

### N-1 (NIT). `listcall.py::budget_warning`: the 40-character cut and the `repr` are unguarded; the docstring overclaims

**Unguarded.** Both tests use short, plain prompts ("a stool", "a small stool"). Three mutants pass all 475 tests:
- printing the whole prompt;
- cutting at 30 characters;
- dropping `!r`.

**Failure scenario:** a refactor drops `!r` to "clean up" the quotes. A prompt containing a newline or an ESC sequence
then splits the warning line or recolours the operator's terminal, and every test stays green.

**Overclaim.** The docstring says "The sample is its prompt and seed". The record's sample key is (step or `final`,
pipeline, prompt-set hash, prompt, seed) (`records.py`, brief §9), and two prompts that share their first 40 characters
print the same warning. Within one T2 batch, prompt and seed are enough unless that prefix collision happens, so the
cost is low.

**Fix (unverified):** a test whose prompt is longer than 40 characters and contains a newline and a quote, asserting
the exact escaped prefix. That kills all three survivors. Also, either word the docstring "names the sample within a
batch", or print the whole `repr` and keep it bounded some other way.

### N-2 (NIT). `stage1c_plan.md` step 6, Files: "reading A0 and ending on a decline" restates part of O110 and leaves out the rest

The line cites "stage 1b's hosted path (O109, O110)" and then restates two parts of that path. Stage 1b's path also:
- ends a sample on an **empty** hosted reply (`specgen1b/loop.py:130-131`, "can't be fed back as a turn", O110);
- holds the full schema on this side (`loop.py:119`).

**Failure scenario:** step 6's builder takes the restated list as the whole list, ends T2's geometry loop only on
`DECLINED`, and feeds an empty assistant turn back. This partial restatement is exactly what the one-owner rule exists
to prevent.

**Fix (unverified):** "T2's and T3's loops on that path too (A0, O110's ends)", or drop the two restated items and
keep the citation alone.

### N-3 (NIT). AWD's Det NIT3 remark is carried nowhere

**What's missing:** "step 6's new frozen instrument is the moment to hold `t.inst.retries == RETRIES`" isn't in the
round 1 table or in plan step 6.

**Failure scenario:** step 6 freezes an instrument whose `retries` differs from `seeds.RETRIES`, which is read from the
build's instrument. Then T2's loops count retries from the wrong source.

**Fix (unverified):** a deferral row with step 6's frozen instrument as its trigger. No plan words needed.

### N-4 (NIT). `step3_round1_fold.md` S4 row: AWD's "shares this half" is not copied

**What's wrong:** the S4 row reads as unanimously fixed.

**Fix:** append "(AWD: second half open, as SF3)". This is moot now that SF3 is fixed below.

## Status of delta 1's rows (`step3_delta1_fold.md`)

| Id | Reviewer status | Reason |
|---|---|---|
| D1 | fixed | The test is in the tree. It asserts `["parts_overlap", "parts_count"]` in the record and the sentence order in `fed_back`. The swapped `fed_back` and the swapped record order are both red. |
| SF-A | fixed | Plan step 6 now owns the hosted path for T2's and T3's loops, with step 6 as the trigger. The wording restates part of O110 (N-2, NIT). |
| SF3 | fixed | Plan step 5: "it counts a step's list refusals by code (O164)". That covers O164's per-code count and the per-step `parts_budget` count, stated once. (The fold table's "`parts_budget` among them" isn't in the text, and doesn't need to be.) |
| D2 | fixed | The fenced-reply test is in the tree. Each `grammar=True` literal set to `False` is red. |
| D3 | fixed | The renamed-B3 test is in the tree. Refusal by name is red, and so is a name check added to the flags. |
| D4 | fixed | The warning names the prompt's first 40 characters (as a `repr`) and the seed. An empty prompt, seed 0 and the call's seed are each red. `repr` is safe for any string, and nothing reaches a record. The cut and the `repr` are unguarded, and the docstring overclaims (N-1, NIT). |
| NIT B / D5 | fixed | "Both" is capitalised. Step 3 says "counted per sample", and step 5 owns the step's count. |
| NIT C | fixed | As D5: the per-step count is stated only in step 5. |
| D6 | fixed | The row now records the S-3 note edit. Step 2's exit test "and S-3 below" points at a done note, which O165d owns. That is accurate. |
| D7 | fixed | The test is renamed `..._counts_only_parts_budget_refusals`, and "(only a list call has one)" is removed from `budget_refusals`. |
| NIT D | fixed (docstring); the per-role count stays deferred, trigger step 4's `round.py` (N6) | The stale claim is gone. Whether step 4 wants a roleless or a per-role count is step 4's open N6 item, already in its "Deferred here". |

New in this round: N-1 to N-4, all NIT. No BLOCKER and no SHOULD-FIX, so by the charter the delta rounds can stop once
these NITs are folded or deferred.
