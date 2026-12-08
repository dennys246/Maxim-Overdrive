# Delta round, Trust boundary

Reviewer: Trust boundary lens, read-only. Diff: `git diff bfe5365..3299cc1` (HEAD 3299cc1). Mutation plants ran in a
`git archive 3299cc1` copy under the scratchpad, imported first through `PYTHONPATH` (checked: `simcore.__file__`
resolved to the copy), with `PYTHONDONTWRITEBYTECODE=1`. Nothing in the worktree was touched. The machine's load
average was 21 to 27 throughout, so every timing below is noisy.

## Summary

No BLOCKER. The reader's behaviour is now right where round 1 asked for it. Refusals name their line, a file of bare
newlines costs nothing, the one-form rule holds, and the unreachable handler is gone. But two of the folds have no
test behind them: deleting either one leaves every test green. The new property test also reaches less than its
docstring and the README say. Three SHOULD-FIX, two NIT.

## Round-1 statuses

| Finding | Status | Evidence |
|---|---|---|
| SHOULD-FIX 1 (refusals don't name their line) | **open** (the code is fixed; nothing guards it) | Probes on the golden: a blank line, `actor_id: true`, `issued_tick: 0` and `power_w: 20000` each come back as `intent log line 2: …` with the right code. A 2,000-example run of the fold's own strategy produced no unnamed refusal except the end-of-text newline check (NIT A). But no test asserts that a refusal names its line: making `_at` a pass-through left `test_intent_log`, `test_replay`, `test_formats` and `test_refusals` green (1,887 passed). Round 1 asked for that test. |
| SHOULD-FIX 2 (budget never costed; whole text split first) | **fixed** (allocation half); **deferred** (time half) | `_lines` yields one line at a time. 64 MiB of bare newlines is refused at line 1 in under 1 ms, with RSS flat (120 → 120 MiB). The time half is deferred to the known gap, with step 7 as its trigger. I accept that deferral only once SHOULD-FIX C is folded, because the trigger it cites does not exist. |
| NIT 1 (one form per typed value) | **open** (the code is fixed; nothing guards it) | Probe: `"power_w":20000` is refused, `BAD_SHAPE`, `line 2: not the line its record writes`. Both new checks have no test (SHOULD-FIX A). |
| NIT 2 (`issued_tick` blamed on `observed_tick`) | **fixed** | Probe: `issued_tick: 0` gives `issued_tick must be from 1 to 1, got 0`, `OUT_OF_RANGE`. In `intents.py` the bound is now `minimum=1` and the default derives from `issued`. |
| NIT 3 (unreachable handler) | **fixed** | `_decoded` no longer has an `except`. |
| NIT 4 (no never-crash property test) | **open** (the test exists, but it reaches only the parser) | Measured below (SHOULD-FIX B). |

## New findings

### SHOULD-FIX A: `src/simcore/host/intent_log.py::_record` and `::read_log` (header line): the one-form checks have no test

**Defect.** The NIT 1 fold added two refusals: the record line (line 350) and the header line (line 364). Coverage
of `test_inputs`, `test_intent_log` and `test_replay` over `intent_log.py` reports exactly these two lines as missed
(98%, 2 of 198 statements). I replaced both conditions with `if False:` in the copy, and all five relevant modules
stayed green (1,898 passed). `test_a_line_must_be_its_own_c14n_1_text` tests the c14n check in `_decoded`, not this
one.

**Failure scenario.** A later change to `record_document`, or a constructor that normalises a value, quietly drops
the rule. Two different files then replay as one session again, and the gate's branch coverage still falls short of
the 100% aim. The CLAUDE.md rule is that every rejection path of a trust boundary gets its test, and that a fix
starts with a red test.

### SHOULD-FIX B: `tests/test_intent_log.py::test_the_log_reader_reads_or_refuses_any_edit_of_a_real_log_and_never_crashes`: its reach stops at the parser, and its docstring overstates it

**Defect.** The strategy inserts characters from `{}[]":,.-0123456789ex\n` at random offsets. That alphabet almost
never yields a document that parses, and when one does, it is almost never a different valid value.

**Measured** with the test's own strategy and edit function, `database=None`:

- **300 examples:** 15 accepted, 273 refused past line 1, 12 refused with no line named.
- **2,000 examples:**
  - Codes: `BAD_JSON` 1,528 (76%), `BAD_SHAPE` 179, `UNKNOWN_FIELD` 167, `BAD_IDENTITY_KEY` 66, `UNKNOWN_KIND` 10,
    `MISSING_FIELD` 6.
  - Codes that never appeared: `NOT_INT`, `NOT_FINITE`, `OUT_OF_RANGE`, `DUPLICATE_KEY`. Those are the typed-value
    and tick-rule paths.
  - Accepted: 44, but only 5 of them differ from the unedited log. Every accepted example has all 9 batches.

**Plants:** each replaces one `raise Refused(...)` with `raise KeyError`, then the test is run.

| Where the plant went | Result |
|---|---|
| `intents._bounded`'s range refusal | green |
| `TickRule.check`'s duplicate-intent refusal | green |
| `_close`'s "tick N where tick M was due" | green |
| `_record`'s one-form refusal | green |
| `_decoded`'s c14n refusal (control) | red |

**Failure scenario.** This is the case NIT 4 named: a constructor change lets a `KeyError` or `TypeError` escape from
a typed field. The test stays green, because its examples die in `strict_json`. The docstring's "280 refused past
line 1" counts depth by line, not by stage. Almost all of those examples are `bad_json`, so the number reads as reach
the test doesn't have; it was also unseeded (I measured 273 and 15 accepted at 300, against the claimed 280 and 13). Round 1's shape mutated JSON values per line (set a path, delete, duplicate, swap); it reached
`not_int` 432, `not_finite` 35, `out_of_range` 3 and `duplicate_key` 1 in 5,000 examples.

**Proposed fix (unverified as a committed test).** Mutate decoded line values and re-encode them in c14n, then count
the reach by refusal code.

### SHOULD-FIX C: `docs/known_gaps/a-hostile-intent-log-holds-its-reader-for-minutes.md`: its trigger names a checklist item that doesn't exist

**Defect.** The gap's `closes_at` says step 7's "checklist item derives the read budget from these numbers (B5)". In
`docs/plans/checklists.md`, Step 7's only new item for 6c is about `from_documents` and `Recorder`. A search for
"read budget" and "hostile" in `docs/plans/` and `docs/roadmap.md` finds nothing.

**Failure scenario.** Step 7 works from its checklist, so its author never sees this item. The host then loads a
log at startup with no read budget, and a 64 MiB hostile file holds it for minutes. The deferral of round 1's
SHOULD-FIX 2 rests on this trigger.

**Proposed fix (unverified).** Add the item to Step 7's checklist, citing the gap.

### NIT A: `src/simcore/host/intent_log.py::read_log`: the trailing-newline refusal names no line

`intent log: every line ends in a newline, the last one too` is the one refusal that names no line. It was 82 to 116
of every 2,000 fuzz examples. The docstring promises "a Refused naming the first line at fault". The refusal is
about the text's end, so it is clear enough, but the promise is literal. Either name the last line or narrow the
docstring.

### NIT B: the known gap's numbers can't be reproduced from the tree

The gap gives no probe script and no machine load. Under load 21 to 27, my rerun measured:

| Input | Measured | Gap |
|---|---|---|
| tick lines (10k and 40k) | 100 to 310 µs a line | 76 µs |
| `imagine` records, 4,096 boxes (about 400 KB each) | 0.7 to 2.1 s a record | about 0.68 s (113 s / 167) |
| 64 MiB of bare newlines | under 1 ms, RSS flat | matches |

Every measurement is at or above the gap's numbers, so the gap reads as a floor on an idle machine. Step 7 is meant
to derive its budget from these numbers, and it can't re-measure them without the script.

## Gates the fold touched: what held

- **`simcore/core/inputs.py::build`.**
  - Each document passes its own `Format.read`, and refusals keep their reader's code.
  - `test_inputs` covers an unknown version for each of the five documents and for a recipe, `DANGLING_REFERENCE`
    through `FuelCatalogue`, set-order independence and formatting independence.
  - Duplicate recipe names are refused by `FuelCatalogue._names_once` before the sorted digest could hide them.
  - `Scene.from_dict` reads the scene again through `SCENE`, so the identity and the built scene come from the same
    reader.
  - 100% covered.
- **`simcore/adapters/loaders.py::read_recipe_documents`.** It returns documents as parsed, under `_recipe_files`'
  name and total-size rules. Its gate row points at `test_inputs`, which covers a `BAD_NAME` refusal. The
  `read_document` row is gone with the function.
- **`simcore/host/recorder.py::Recorder.step`.** Every refusal is raised before anything is logged or stepped, and
  each has a test:
  - the tick rule (reader-refused batch);
  - the line budget (`OVER_BUDGET`);
  - a re-read mismatch (`BAD_SHAPE`);
  - the log budget (`OVER_BUDGET`, and the log continues after it);
  - closed after a step around the recorder, or after an interrupt.

  The writer's line check counts the newline, and the reader's doesn't, so the writer is one byte stricter, which is
  the safe direction. 100% covered.
- **`read_log` crash surface.** No exception other than `Refused` in 2,300 fuzz examples, nor in the probes. An empty
  text and a lone `"\n"` are both refused with codes.
- **`scripts/lint_gates.py` rows.** `TickRule.check`, `Recorder`, `Recorder.step` and `inputs.build` are "meets",
  each with tests in its named module. The "no input" rows (`TickRule.close`, `raised_name`, `step_tick`, `world_of`,
  `Header.sem`, `header_of`) take only typed values the host has already built. The statuses are honest.
