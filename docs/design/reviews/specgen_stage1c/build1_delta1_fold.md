# Stage 1c build piece 1, delta 1: fold

The delta 1 reports are `build1_delta1_executor_trust.md` and `build1_delta1_architecture_wire_determinism.md`. Both
set the statuses of the round 1 findings, so this table covers only the new findings. Neither report found a blocker.
The Executor and Trust report has one should-fix, and the two reports have eight nits between them. The author folded
them all. Each mutation below was run on the tree, the named test was run, and the file was restored. The scripts are
`<scratchpad>/fold1c/mut_d1.py` and `mut_d2.py`.

| Report | Id | Finding | What was done | Proof | Reviewer status |
|---|---|---|---|---|---|
| ET | SF-1 | `insert` keeping an extra key is untested; dropping it would hide a hosted schema break | The reviewer's verified test, `test_an_r1p_reply_with_an_extra_key_keeps_it_for_r1s_checks` | red with only R1_KEY_ORDER kept | open |
| ET | N1 | A pack without `schemas.r1_h3` raises a traceback, and its drift is blamed on `formats.yaml` | `parts.py::_pack_r1_h3` refuses with the pack's name; `test_the_formats_file_is_refused_by_name_against_a_pack_without_r1_h3` has two rows | 2 red with the wrap's catch changed | open |
| ET | N2 | The property never feeds arbitrary text or JSON | `test_any_text_or_json_gets_a_list_verdict_and_insert_never_raises`: text, JSON, and JSON as one part, 600 derandomized examples; `check_list` gives a verdict and `insert` returns text in both modes. Reach is `parts_read/form` 600, with a floor of 300 | red when `read_parts` stops catching `Refused`. Dropping the dict check survives because it is an equivalent mutant: the schema already refuses a value that isn't an object | open |
| ET | N3, AWD N-D3 | `insert`'s docstring says "step 1 refuses" a repeat, which is true only for hosted; and `insert`'s `grammar` could differ from `check_attempt`'s | The docstring names the hosted and local paths. Plan step 3 says both take the call's one `constrained` value | wording | open |
| AWD | N-D1 | A sentence with an unbalanced `{` raises a bare `ValueError` | `feedback.py::_held` refuses it as "isn't a format string"; a new row in the sentences table | red with the `try` removed | open |
| AWD | N-D2 | Plan item 17 says every extra refusal is one the schema makes, but the 1 MiB cap isn't | Item 17 names the byte cap and why the token cap reaches first | wording | open |
| AWD | N-D4 | The PACK_4 and `Standing`-from-`Outcome` deferrals live only in the fold table | Plan steps 3 and 4 each now carry its clause | wording | open |
| AWD | N-D5 | `SCHEDULE` and `ROLES` are two tuples of the same roles; plan §2's ruff line is stale | `seeds.SCHEDULE` owns the order, `ROLES = SCHEDULE`, and `records` imports it. Plan §2 says "no `SLF001`" | 212 pass; roles are only ever checked by membership | open |

Results after the fold:
- `pytest spikes/specgen1c spikes/specgen1b tests/test_isolation.py tests/test_tooling_config.py -q`: 777 passed.
- `pytest spikes/specgen1c`: 212 passed. Branch coverage is 100% on every package module; only `tests/conftest.py` is
  partial (`9->exit`).
- `ruff check` on src, tests, scripts and both spikes: clean. `ruff format --check spikes/specgen1c`: clean.
- `mypy --strict` on the package and the two touched test modules: only stage 1b's existing `jsonschema` stub error.
- The plan is 2,152 words.

The delta 1 reviewer for Executor and Trust overwrote the worktree's ignored `.coverage` file, which it had been told
not to write. Nothing tracked or staged changed.
