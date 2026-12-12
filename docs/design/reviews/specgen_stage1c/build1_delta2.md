# Stage 1c build piece 1, delta 2

**Summary:** no BLOCKER and no SHOULD-FIX. All eight delta 1 findings are fixed, apart from the second half of ET N1. I re-ran every claimed mutation, and each turns red. The fold adds or leaves four NITs. The worktree was not written: every run used a `--shared` clone at 691a5dc in `/private/tmp/claude-501/s/905353619423/scratchpad/delta2c/clone`, and the fold patch reverse-applies cleanly to that clone, so the reviewed diff is the tree.

## Status of the delta 1 findings (reviewer-set)

| Report | Id | Status | Evidence (all mutations re-run by me in the clone, then restored) |
|---|---|---|---|
| ET | SF-1 | **fixed** | Dropping `+ [k for k in body if k not in R1_KEY_ORDER]` turns `test_an_r1p_reply_with_an_extra_key_keeps_it_for_r1s_checks` red. |
| ET | N1 | **fixed in part; open for the misblame** | The traceback is fixed. The catch narrowed to `KeyError` alone, `TypeError` alone, or the old unwrapped line each turn one row red. The second half of the finding ("a missing path in r1_h3 is reported as parts_1's") is not fixed: see N-A below. |
| ET | N2 | **fixed** (weak reach, see N-B) | `read_parts` catching `KeyError` in place of `Refused` turns the property red. Dropping the dict check survives. I accept that this is an equivalent mutant: the schema's `type: object` refuses a value that isn't an object first. |
| ET N3 / AWD N-D3 | docstring, one `constrained` | **fixed** | The `insert` docstring now separates the hosted and local repeat paths. Plan step 3 says both checks take the call's one `constrained` value. |
| AWD | N-D1 | **fixed** for unbalanced braces | Replacing `except ValueError` with `except KeyError` turns the new sentences row red. A residual gap is in N-C. |
| AWD | N-D2 | **fixed** | Item 17 now names the 1 MiB cap. Brief §6 sets the cap at multiples of 1,024 tokens, so a 1 MiB reply is truncated first, as the item says. |
| AWD | N-D4 | **fixed** | Plan steps 3 and 4 each carry the clause. See N-D for one ambiguity. |
| AWD | N-D5 | **fixed** | `seeds.SCHEDULE` owns the order, `ROLES = SCHEDULE`, and plan §2 is corrected. `SCHEDULE.index` can no longer miss a role. Reordering to (geometry, list, round) or to (list, round, geometry) turns `test_a_run_file_round_trips_and_its_key_is_the_briefs` red. |

**The `ROLES` order change.** Nothing depends on it.
- `ROLES` is used only for membership: `seeds.call_seed`, and `records.check_call`, which runs before `_check_schedule`.
- The order shows up only in the text of two error messages. Those now print `['list', 'geometry', 'round']`.
- No test matches that text: the seeds test matches `"role"`, and the records test matches `"role 'judge'"`. Grep finds no plan or brief text that quotes the list.

**The `_pack_r1_h3` exceptions.** They are the narrowest types.
- `read_yaml_mapping` already refuses a pack whose top level is not a mapping.
- After that, `["schemas"]["r1_h3"]` can raise only a `KeyError` (key missing) or a `TypeError` (`schemas` is a list, string, int, null, date or bytes).
- An `IndexError` can't occur, because the key is a string.
- I probed a list, a string, an int and null for `schemas`: each gives `FileRefused pack_05.yaml: no schemas.r1_h3 …`.
- One exception escapes, and the fold did not add it: a missing pack file raises a `FileNotFoundError` from stage 1b's `read_yaml`. The same happens for any missing file this reader is given, and the docstring's promise covers "a file of another shape", not a missing one.

**Plan step 3's clause on pack 5.** It is a checklist item and sits in the right place. The contract already has an owner: brief line 61 says a `parts-1` name follows "r1's part-name pattern". Which pack file supplies r1 is mechanism. N-D covers its wording.

## New findings

### BLOCKER
None.

### SHOULD-FIX
None.

### NIT

**N-A. `spikes/specgen1c/parts.py::read_formats` / `_copies`: a pack whose `r1_h3` exists but has another shape is still blamed on `formats.yaml`.**
- **Scenario** (probe `scripts/packprobe.py`): set `r1_h3` to null, a list or `{}`, or drop its `properties.parts.maxItems`. Each gives `FileRefused formats.yaml: parts_1 isn't the schema this code reads`.
- This is the second half of delta 1's ET N1, so the fold table overstates "fixed". It matters at step 3, when pack 5 is edited.
- The mismatch message also hard-codes "must be pack 4's" whatever `pack_path` is.
- **Fix (verified):** have `_pack_r1_h3` return `{what: _schema_at(r1_h3, *there) for what, (_, there) in _COPIES.items()}` inside its try, catching `(KeyError, IndexError, TypeError)`. `_copies` then takes those owners and walks only `parts_1`'s paths. With that change all four cases name `pack_05.yaml`, and the 212 tests pass. The message text needs a word changed ("no schemas.r1_h3 …" becomes "r1_h3 isn't the schema …"), and the mismatch message should use `pack_path.name`.

**N-B. `tests/test_specgen1c_insert.py::test_any_text_or_json_gets_a_list_verdict_and_insert_never_raises`: the floor can't fall, and `insert`'s `r1p` path is never reached.**
- **Measured** (`scripts/reach.py`, the test's own strategy, derandomized):
  - All 600 of 600 examples end at `parts_read/form`. None reaches `parts_ref`, `parts_budget` or a pass.
  - In `insert`, every example takes the "none" or "rewrite" branch. Zero take the `r1p` branch, and `_repeats_a_key` is called zero times.
- The floor of `EXAMPLES // 2` is a round number, not derived. It can fall only if junk starts to pass, or to be refused with another code.
- The no-raise claim for `insert` therefore stops at its first two branches. A 2,000-example fuzz I ran of `r1p` objects with arbitrary extra values, fenced and unfenced, in both modes, raised nothing. So this is a coverage gap, not a bug.
- **Fix (verified as a probe, `scripts/r1pfuzz.py`):** add an arm that sets `"format": "r1p"` on an arbitrary dict, and give it a floor on reaching `insert`'s `r1p` branch.

**N-C. `spikes/specgen1c/feedback.py::_fields` / `_held`: a sentence that parses but can't be filled passes the load and raises at feedback time.**
- **Scenario** (`scripts/fbprobe.py`): each of these is accepted by `read_sentences`, then raises when the sentence is filled:
  - `{round!z}`: `ValueError` (unknown conversion);
  - `{round:{x}}`: `KeyError 'x'`, because a nested field in a format spec isn't counted as a slot;
  - `{round:Q}`: `ValueError` (unknown format code).
- That breaks the docstring's "refused, never a traceback" in spirit: the traceback moves from load to mid-run.
- Before the fold this gap already existed. The fold's "isn't a format string" check covers only parse errors.
- **Fix (verified):** have `_fields` refuse any field with a non-empty conversion or format spec. The shipped `feedback.yaml` uses neither. With the fix, all three are refused at load with the new message, and the 212 tests pass.

**N-D. `docs/design/research/specgen_spike/stage1c_plan.md` (step 3's clause, and line wrapping).**
- Step 3 says "pack 5's r1 schema", but pack 5 holds both `r1_h3` and `r1p`. `r1p` has no `parts`, so a step 3 author who reads it as `r1p` gets a `KeyError`, which is misblamed per N-A. `_pack_r1_h3` reads the key `r1_h3`. **Fix (unverified):** write "pack 5's `r1_h3`".
- Plan lines 69, 96 and 152 are now 160, 127 and 170 characters, where the file was otherwise wrapped at 120. Cosmetic; no lint checks it.

## What I ran

- **Package tests:** `pytest spikes/specgen1c/tests -q -p no:cacheprovider --no-cov` in the clone, with `PYTHONDONTWRITEBYTECODE=1`. The exact tail:
  ```
  ....................................................................     [100%]
  212 passed in 3.32s
  ```
- **Wider set:** `pytest spikes/specgen1c spikes/specgen1b tests/test_isolation.py tests/test_tooling_config.py -q -p no:cacheprovider --no-cov` gives `777 passed in 64.73s (0:01:04)`. That matches the fold's count.
- **ruff:** `ruff check --no-cache src tests scripts spikes/specgen1b spikes/specgen1c` gives `All checks passed!`. `ruff format --check spikes/specgen1c` gives `18 files already formatted`.
- **mypy --strict** by module (`_support1c`, `test_specgen1c_insert`, `test_specgen1c_parts`, with MYPYPATH as stage 1c uses it): only stage 1b's existing `jsonschema` stub error. `-p specgen1c` run from `spikes/` shows the same error, plus `_support1c` import-path errors that my invocation caused, not the code.
- **Mutations:** `scripts/mut.py`, nine mutants. Eight are red, as listed in the table. The one survivor is the equivalent dict-check mutant.
- **Probes and verified fixes:** `reach.py`, `r1pfuzz.py`, `packprobe.py` and `fbprobe.py`, plus two in-place fix trials that were restored with `git checkout`. The clone ends clean.
- **Not run:** `scripts/prepush.sh`, and the default tier's full suite.
- **Files:** all under `/private/tmp/claude-501/s/905353619423/scratchpad/delta2c/`. The scripts are in `scripts/`; the clone is `clone/` and is clean.
