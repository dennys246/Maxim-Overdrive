# Stage 1c build piece 1, round 1: fold

The author folded the three round 1 reports into the staged tree; nothing is committed (signing waits for the owner). Every "red" below was run: mechanism mutated in the tree, named test run with `PYTHONDONTWRITEBYTECODE=1`,
file restored byte for byte (md5 checked). The script is
`<scratchpad>/fold1c/mut.py`. "Red against the old code" means the round 1 function was put back in place of the new
one. Reviewers set the status column.

| Report | Id | Finding | What was done | Reviewer status |
|---|---|---|---|---|
| Executor | SF-1 | `insert` parses as A3 only and launders repeats | `parts.py::insert` takes `grammar` and parses as `reply.read` does (A3 or A0). Under a grammar, an `r1p` reply that repeats a key is passed on unchanged (`_repeats_a_key`, which is stage 1b's public `breaks_schema` with an empty schema). Tests: `test_a_fenced_reply_read_without_a_grammar_is_inserted_and_passes_m1` and `test_a_repeated_key_in_an_r1p_reply_reaches_step_1s_repeat_refusal` (hosted C2, pack 4's schema; a clean control passes M1). Both red against the old code; the first red with the parse fixed to "A3", the second without the repeat check. `test_without_a_grammar_a_repeat_is_read_as_step_1_reads_an_r1_with_it` holds the A0 path to the verdict stage 1b gives r1 | open |
| Executor | SF-2 (a) | Disc corner cells | `test_a_disc_marks_only_the_cells_it_meets_inside_its_bounding_square`: a 50 cm disc at (50, 50) gives `..000000..`, and the tangent cell (corner at 30, 40, 50 cm) stays empty. Red under `if False:` and under `<=` | open |
| Executor | SF-2 (b) | Front `from_high` | `test_from_the_front_and_the_side_the_face_nearer_the_viewer_shows` (parts at y 0 and y 50; side view too). Red with Front `from_high=True` | open |
| Executor | SF-2 (c) | Chain sort order | The code changed (NIT 1). Red under `max` in place of `min` and red against the old BFS | open |
| Executor | SF-2 (d) | `read_run` compares the step only | Rows added for a key with another `pipeline` and another `prompt_set`. Red (2 rows) when only `key.step` is compared | open |
| Executor | SF-2 (e) | `_filled` subset | `test_a_fault_whose_indices_dont_fit_its_sentence_is_a_bug` now covers an extra index too. Red under the subset check | open |
| Executor | SF-2 (f) | `_pair` max depth | `test_a_pair_of_parts_overlapping_twice_prints_the_deeper_overlap` (2 cm and 4 cm). Red under `min(depths)` | open |
| Executor | SF-3 | `check_sample` accepts impossible histories | `records.py::_check_schedule`: calls run list, geometry, then rounds. Attempts count from 0 and rounds from 1, each the next one, so no (role, attempt, round) repeats. A round needs a geometry call before it. `_check_scored`: `null` only with a list call and no geometry call. Ten new rows in `test_the_run_reader_refuses_what_isnt_its_format`. Red (8 rows) without `_check_schedule`. Red (1 row) without the list-call condition | open |
| Executor | NIT 1 | Chain tie rule doesn't match the plan | The code now matches the plan's words. `view.py::_levels` gives BFS levels, and `chains` steps to the lowest-index neighbour one level closer. `test_a_chains_tie_goes_to_the_lowest_index_one_level_closer_to_the_floor` uses the reviewer's 0, 1, 5, 3, 7 case and expects `7 -> 3 -> 1 -> floor`. Red against the old code (`7 -> 5 -> 0`) | open |
| Executor | NIT 2 | No B3-form test | `test_the_stool_in_b3s_form_inserts_passes_and_reads_as_in_b2s`: it passes M1 and the list check, and gives the same `view-1` text as B2 | open |
| Executor | NIT 3 | `scored: null` too wide | Folded with SF-3 | open |
| Executor | NIT 4 | A missing key in `r1p` gives `plan_form` | `insert` now inserts into any `r1p` reply without `parts` of its own and keeps its other keys as written. Step 2 or the hosted schema then judges a missing or extra key as it judges r1's. `test_an_r1p_reply_missing_a_key_is_judged_as_r1_judges_it_not_as_a_plan_fault` compares with a hand-written r1. Red against the old key-set rule. `test_an_r1p_reply_with_parts_of_its_own_loses_them` is red if the `parts` condition is dropped. Plan §3 item 7 reworded | open |
| Executor | NIT 5 | `type: ignore` in parts test | `STOOL` narrowed locally and the ignore removed | open |
| Executor | NIT 6 | mypy on the tests unverified | `mypy --strict`, `MYPYPATH=src:spikes:spikes/specgen:spikes/specgen1c/tests`, on the package's modules and on `_support1c` plus the six test modules: only stage 1b's existing jsonschema stub error each. `conftest.py` not checked | open |
| Trust | S1 | Trailing-newline names pass `pattern` | `parts.py::_whole_names`: every name and `on` entry is held to `re.fullmatch` of the schema's pattern, and a miss is `parts_read`/`form`. Two rows added (a name `block\n`, and an `on` entry `block\n`). Red (2 rows) without the check | open |
| Trust | S2 | `insert` rewrites the reply | Folded with Executor SF-1 | open |
| Trust | S3 | Two calls with one seed accepted | Folded with Executor SF-3 (the repeated round 1 row) | open |
| Trust | N1 | `seen: 1` accepted | `seen is None or type(seen) is bool`. Rows `seen: 1` and `seen: 0.0` added. Red (2) under the `in (True, False, None)` check | open |
| Trust | N2 | No Hypothesis property on `parts-1` | `test_every_parts_list_gets_a_verdict_and_a_pass_keeps_the_briefs_bounds`: 600 examples, derandomized, each pass held to the brief's bounds, and reach counted against floors. Measured: pass 157, form 63, duplicate_name 37, floor_name 61, on_unknown 55, on_self 52, no_chain 57, parts_budget/parts 46, parts_budget/primitives 72. Red with the primitives budget removed. The floors can fail: the first generator reached parts_budget/parts 0, no_chain 0, primitives 2, and was red | open |
| Trust | N3 | Hash-seed test misses the T2 path | The probe now also renders the stool under T2 (with its list). Red when a set of names is printed in coverage (`legs,seat` against `seat,legs`) | open |
| Arch | SF-1 | Hosted `r1p` repeat passes M1 | Folded with Executor SF-1; the reviewer's repeated `material` case is one of the two test cases | open |
| Arch | SF-2 | Four `noqa: SLF001` | `read_parts` now parses with `simcore.protocol.strict_json.decode(content, max_bytes=MAX_LIST_BYTES)` (1 MiB) and catches `Refused`. The noqas and the `specgen1b.strict` import are gone, and plan §3 item 17 is reworded. Red (3 rows: repeat, NaN, 2⁵³+1) under plain `json.loads` | open |
| Arch | SF-3 | Identity fields' forms unstated | `records.py`: `prompt_set` and `pipeline.pack` are a 64-hex SHA-256 of the file's bytes (`SHA256_HEX`, fullmatch: freeze.py's and `Pack.sha256`'s scheme). `pipeline.engine` is a `sha256/c14n-1:` digest of its configuration mapping, because it is an entry in a file, not a file. Stated in the module docstring and plan §3 item 16. Six rows added, and the other-scheme test now uses `engine`. Red without each check (pack 1, engine 2, prompt_set 4) | open |
| Arch | N1 | maxItems unchecked | `parts.py::_COPIES` also compares `parts.maxItems` and `on.maxItems` with r1_h3's. Two rows added; each is red without its entry. `PACK_4` is still hard-coded: step 3 (pack 5) is where that changes | open |
| Arch | N2 | Malformed own files crash | `read_formats` turns `KeyError`/`IndexError`/`TypeError` from the schema walk into `FileRefused`. `feedback.py::_list_faults` and the `rounds` shape check do the same for the sentences file. Six rows added. Red (3) with the wrap off, and red (2) with the list_faults check off | open |
| Arch | N3 | `Standing.c1_candidate` copies stage 1b | The property removed. The loop property now judges C1 with stage 1b's own `Outcome.c1_candidate` (`_c1` in `test_specgen1c_rounds.py`, `degenerate` = any M2 flag). A `Standing` from a revision's `Outcome` waits for step 4's round code | open |
| Arch | N4 | `ROUNDS` owned by seeds | `rounds.py` owns `ROUNDS`, and `seeds.py` imports it | open |
| Arch | N5 | `MAX_CELLS` vs `Budget` | **Not derived.** The brief fixes 30 × 30, so deriving the cap from `Budget` would let a Budget change break the brief silently. Added `test_every_object_m1_can_pass_fits_the_grids` instead (M1's extent fits the cap). Red with `MAX_CELLS = 29` | open |
| Arch | N6 | `measure` re-implements footprint/z overlap | No change (the reviewer called it acceptable; the docstring keeps contact with `solids`) | open |
| Arch | N7 | `_count` redundancy | `_whole` is now a `TypeGuard[int]`, and the redundant `isinstance` is gone from `_count` and `_check_scored` | open |
| Arch | N8 | Unused SLF001 waiver | Removed from `pyproject.toml` for `spikes/specgen1c/tests/**`; ruff is clean | open |
| Arch | N9 | ALLOWED_SPAWNS comment | Now names PYTHONHASHSEED | open |

## Results (exact tails)

- `pytest spikes/specgen1c spikes/specgen1b tests/test_isolation.py tests/test_tooling_config.py -q -p no:cacheprovider`:
  `772 passed in 105.02s`. `test_the_gate_runs_every_tests_directory_in_the_tree` passed with everything staged.
- Coverage run: 207 passed; every module at 100% except `tests/conftest.py` (88%, `9->exit`, as both reviewers
  saw), total 99.94%, so `fail_under=100` exits non-zero.
- ruff check and format on the gate's paths: clean. Over `.`: 411 errors and 36 files to reformat, none in a file
  this branch touches.
- mypy: see Executor NIT 6.
- Sizes (`lint_sizes.check_sizes` on the package): no problem. The largest module is `parts.py` at 267 lines (the
  largest test module is 343). The plan is 2,106 words.
