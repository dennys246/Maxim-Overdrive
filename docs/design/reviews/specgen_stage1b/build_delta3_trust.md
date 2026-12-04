# Stage 1b build, delta round 3: Trust boundary

Reviewed: the delta 2 fold, 15f2f80..59d2dae, in `spikes/specgen1b/`. Lens: every stage 1b file reader and the checks on model output.

**Bottom line:** TE1/WN2, TE2, TE3, TE4 and TE5 are fixed in the tree. I reran every delta 2 probe against 59d2dae and none crashes. The new refusals name the file, and the line where there is one. The new step 5 floor (50) is honest, and on its own it catches the fzm1 regression (41 < 50).

There is one new SHOULD-FIX. It is a reader the fold didn't touch, and my delta 2 probes missed it too: `--test-prompts` given a missing path or a directory crashes the scorer with a traceback at the final test. There are also three NITs.

## What ran

Everything ran from `<scratchpad>/review/delta3/trust/`, using the worktree's `.venv` read-only with `PYTHONDONTWRITEBYTECODE=1`. Nothing was written to the worktree (`git status` is clean afterwards). The sealed prompts directory was never touched.

| Script | What it does | Result |
|---|---|---|
| `hdr2.py` (delta 2's, rerun) | 41 targeted header and sample edits through `runset.load` (via the test's `load`) | 0 crashes. Iterations 0, -1, 99 and 10^30 now get `refused: <file>: iterations count from 1 to 10 (plan §4), not N`. The harmless edits are accepted as before. Each accepted file now shows up in `Context.incomplete` (18 prompts missing from a 2-sample file), which is correct |
| `fuzzset2.py` | Random single-field edits of a valid B2 tuning file: 600 on any row (seed 7) and 400 on the header (seed 8). The values include 0, -1, 11, 10^30 and NaN | any row: 295 accepted, 305 refused, **0 crashes**. header: 198 accepted, 202 refused, **0 crashes**. Delta 2 had 6 TE1 crashes in 2,500 |
| `jsonl.py` (delta 2's plus 20 cases) | Whole-line hazards through `runset.load`, `labels.read_key` and `labelpage.main` | All refused, each naming the file and line: 5,000- and 4,301-digit integers, 200,000-deep nesting, invalid UTF-8, a directory, a missing file, a symlink loop, a BOM, a blank line, NaN, -Infinity, a repeated key in the header, a repeated key nested in a sample's `key`, and a repeated key in a key file. A 4,300-digit integer and 5,000-deep closed nesting parse, and are then refused on keys. CRLF is accepted (correct). The page escape still holds. The details are under "Checked, no finding" |
| `labels_probe.py` (delta 2's plus 32 cases) | Items, key and labels at the boundaries | Integers ±(2^53−1) are accepted and ±2^53 refused, in box coordinates, cylinder `r` and key `weight`. Floats up to 1.7e308 are accepted. Refused: min = max on one axis or all, r of 0, 0.0 or -0.0, z equal or reversed, an empty `prims` list, zero items, and 10^400 anywhere. r = 1e-300 is accepted (positive). The three CRASH lines carried over from delta 2 are my harness, as recorded then |
| `run_fz.py` (a copy of the committed fuzz test that prints its counter) | 600 examples, `PYTHONHASHSEED` 0 and 123 | Identical under both seeds; PASS. step5/r1 58, fed/r1/step5 14, causes: form 109, duplicate_name 49, primitive_unknown 63, self_rest 69, floor 44, part 25, domain 1 |
| `run_fzm1.py` | The copy with TD1's old generator (random `rests_on` and `part`) | FAIL at the first assertion: step5/r1 = 41 < 50 |
| `run_fzm1only.py` | fzm1 with the cause-set assertion deleted | FAIL on step5/r1 = 41 < 50. The floor catches the regression on its own |
| `tp.py` | Readers the fold didn't touch: `prompts.read_test_prompts` and `freeze.read_manifest` | Missing path → `FileNotFoundError`, directory → `IsADirectoryError`, bad UTF-8 in the manifest → `UnicodeDecodeError`. None of these is caught by `scorer.main` (TF1, TF4) |

## Statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| TE1, WN2 | fixed | `runset._check_prompts` turns `slice_ids`' `ValueError` into `FileRefused` naming the file. Measured: 4 of 4 targeted cases and 0 of 1,000 random ones crash (delta 2: 10 crashes). The test is `test_a_tuning_iteration_outside_the_plans_range_is_refused` at 0, 11 and -1. The catch is wider than the fault it handles (TF2, NIT) |
| TE2 | fixed | `strict.read_jsonl` refuses `OSError`/`UnicodeDecodeError` on read, and on parse `ValueError`/`RecursionError`, repeated keys (`_no_repeats`) and NaN/±Infinity (`_no_constant`). Each refusal is `<file> line N` or `<file>: not a readable UTF-8 file`. All four delta 2 crashes and 16 more hazards are refused (`jsonl.py`). The docstring claims more than this does (TF3, NIT) |
| TE3 | fixed | `labelpage._number` and `labels._key_row` hold integers below 2^53. The boundary is exact: 2^53−1 is accepted and 2^53 refused, in both readers. 10^400 is refused, with no `OverflowError` |
| TE4 (with DR2) | fixed | `MIN_R1_STEP5 = 50` sits between the replaced generator's 41 and the measured 58. Deleting the cause-set assertion still leaves fzm1 red, so the floor alone catches the regression. The docstring is accurate: every cause still in `REACHED_CAUSES` is reached at least 25 times (the minimum is `plan_rest/part`, 25). Dropping `domain` from the floor is honest, because `test_specgen1b_checks.py::test_a_value_beyond_the_coordinate_domain_is_out_of_range_before_anything_converts_it` (10,001 cm) and the 10,000 cm `reach` and `outside_extent` tests hold it. Residual: the margin is 8 examples (14%) under a derandomized strategy, so any change to the strategy has to re-measure. The comment says so |
| TE5 | fixed | `_drawable` refuses a box with min ≥ max on any axis, a cylinder with r ≤ 0 (including -0.0) or z[0] ≥ z[1], and `_items` refuses a file with no items. An empty `prims` list was already refused. Tests: `test_specgen1b_labelpage.py` lines 116–130. One weakness: every item refusal still reads "needs a text id, a prompt and the page's primitives", so a labeller isn't told which primitive failed or why. That's a diagnostic weakness, not a defect, and I don't count it |

## New findings

### SHOULD-FIX

**TF1. `prompts.py::read_test_prompts` (via `scorer.py::prompt_meta`): a missing or directory `--test-prompts` path crashes the scorer at the final test.**
- `read_test_prompts` calls `path.read_bytes()` before anything checks it. `scorer.main` catches `FileRefused`, `FileExistsError`, `FreezeRefused` and `FrozenMismatch`, but not `FileNotFoundError` or `IsADirectoryError`.
- Measured (`tp.py`): a missing path gives `FileNotFoundError` and a directory gives `IsADirectoryError`, both uncaught.
- This only happens once stage 1b is frozen, because `freeze.check()` runs first and refuses an unfrozen tree. That is exactly when the owner passes `--test-prompts`.
- Failure scenario: at the final test the owner mistypes the sealed file's path, or passes its directory. The scorer exits with a stack trace instead of `scorer: refused: <file>`.
- Pre-existing. Round 1 and deltas 1 and 2 missed it, including my own delta 2 probes, which tested the file's content and never its path. It is TE2's class (unreadable path) in the one reader that doesn't go through `read_jsonl`.
- Fix (unverified): in `read_test_prompts`, turn `OSError` from the read into `FileRefused` naming the file, and test a missing path and a directory.

### NIT

**TF2. `runset.py::_check_prompts`: the `except ValueError` covers more than the iteration range.**
- The `try` encloses `prompts.tuning_pool()` (stage 1's `protocol.load_prompts`) and all of `run_ids`/`slice_ids`.
- Any `ValueError` raised there is reported as the run file's fault (`<run file>: <message>`). That includes `UnicodeDecodeError`, which is a `ValueError`, from a damaged stage 1 dev prompts file, and `run_ids`' own "has no tuning prompts".
- Failure scenario: stage 1's `prompts_dev` file is damaged. The scorer refuses the first run file and blames it, while the real cause is somewhere else.
- Unlikely: stage 1's data is hashed (`protocol.check_frozen` runs first). It still goes against "catch the narrowest type".
- Fix (unverified): check the range where the header is read (`records._check_header`, against `max_packs`), or catch only around `slice_ids`.

**TF3. `strict.py::read_jsonl` docstring: "Strict as the wire protocol's JSON" overstates it.**
- `simcore.protocol.strict_json.decode` also refuses integers of magnitude 2^53 or more, floats that overflow (`1e999` → inf), lone surrogates and nesting past 32. `read_jsonl` refuses none of these.
- Measured (`jsonl.py`):
  - `1e999` in `wall_s` parses to inf; `_check_attempt` refuses it downstream.
  - 5,000-deep nesting parses.
  - A lone surrogate in `raw` is accepted and scored. The page's `json.dumps` escapes it, so nothing crashes.
- I found no unchecked field where this changes a verdict. The defect is that the comment claims the wire's rule.
- Fix (unverified): word the docstring as what it does (repeated keys and the NaN/Infinity literals), or use the wire's `parse_float`/`parse_int` hooks.

**TF4. `freeze.py::read_manifest`: bytes in `freeze.sha256` that aren't UTF-8 raise `UnicodeDecodeError`, which isn't caught by `scorer.main` (`tp.py`).**
- The manifest is the package's own frozen file, so this is very unlikely. I note it because it is the last plain `read_text` among stage 1b's readers.
- Fix (unverified): refuse it as `FreezeRefused`.

## Checked, no finding

- **Seed check (SA1, my lens):** a key's `seed` is held to `type(v) is int` by `records._sample_key`, so `True` and lists never reach the set arithmetic in `_check_prompts`. The refusal names the file and the seeds.
- **Incomplete counting:** a prompt sampled twice can only differ by seed, and that is refused first. A count of missing prompts can't go negative (it is a set difference).
- **New refusals name the file:**
  - TE1, the seed check and the run reader: `<file>:` or `<file> line N`.
  - Items: the file name and the item id.
  - The `_no_repeats` message echoes the repeated key names, cut to 80 characters. That goes to the operator's stderr, not to model feedback.
- **Model text in feedback:** the fuzz copy still asserts that no object name appears in any message. The fold didn't change `feedback.py`, `check.py` or the reply path. Delta 2's `fuzz3.py` result (no model strings in 3,600 replies) still applies to unchanged code.
- **Every other input path:** `--labels`, the key file, items, a missing labels dir and a file passed in place of a directory all go through `read_jsonl` and are refused.
- **The page:** lone surrogates in a prompt or a material write a valid page, because `json.dumps` escapes them, and `</script>` stays escaped.
- **U+2028 written raw inside a JSON string:** `str.splitlines` splits the line, so the file is refused, not crashed. The tool's writers use `json.dumps` (`ensure_ascii` on), so they never produce such a file.

## Counts

- 0 BLOCKER, 1 SHOULD-FIX (TF1), 3 NIT (TF2, TF3, TF4).
- TE1/WN2, TE2, TE3, TE4, TE5: fixed. None open, deferred or rejected.
- Probes: 41 targeted header cases, 1,000 random run-file edits, about 36 JSONL cases, about 85 label, key and item cases, and 4 fuzz-test runs (2 seeds and 2 mutants). Crashes: only the three in `tp.py`, from readers the fold didn't touch (TF1 ×2, TF4).

Scripts and outputs: `<scratchpad>/review/delta3/trust/` (`hdr2.py`/`hdr2.out`, `fuzzset2.py`/`fs_any.out`/`fs_head.out`, `jsonl.py`/`jsonl.out`, `labels_probe.py`/`labels_probe.out`, `run_fz.py`, `run_fzm1.py`, `run_fzm1only.py` with copies in `fz/`, `fzm1/`, `fzm1only/`, and `tp.py`).
