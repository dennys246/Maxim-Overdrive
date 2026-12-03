# Stage 1b C2 build, delta 2: all lenses

Reviewed: 3f76f2d..7e17b18 (phase6/specgen1b-c2).

One reviewer, all five lenses (Executor, Architecture, Wire integrity, Trust boundary, Determinism and replay). No
real API call was made: every client ran with a dummy key and `ANTHROPIC_BASE_URL=http://127.0.0.1:9`. The sealed
test set was not opened. Every mutation below was restored byte for byte (checked against the original bytes), and
`git status` is clean of my edits; the only file I add is this report.

## Status of delta 1's findings (reviewer, O25)

| Finding | Status | Evidence |
|---|---|---|
| Exec SF-1 / Trust S2: missing key | **fixed** | Real SDK with a cleared environment (`env -i`): `anthropic.Anthropic(max_retries=0)` builds a keyless client (`api_key=None`), so the old `except` could never fire. `serve.client` now refuses an unset, empty or blank key, and also when only `ANTHROPIC_AUTH_TOKEN` is set. With a dummy key it returns a real `Anthropic` client (`max_retries=2`, `timeout=900`). Mutation `if not key` → `if False`: `test_the_client_refuses_..._with_the_real_sdk` and `test_c2_refuses_before_any_request...[NOKEY]` go red. End to end (`<scratchpad>/delta2/nokey.py`, the real `run.main` with `choose_prompts` set to fail if it is called): rc 2, no sealed read, no ledger file. The only side effect is an empty ledger directory (see N3). |
| Exec SF-2, AW S2: ledger per `--out-dir` | **fixed** (in one checkout; see N2) | `run._c2_ledger` sends the test ledger to `C2_LEDGERS/c2-test-<pack16>-<model>.spend.jsonl`. Mutation (always use the ledger beside the run file): `test_the_final_tests_cap_holds_across_runs_in_any_directory` and `..._resumes_after_a_torn_line...` go red. |
| AW S1, Exec NIT-1: empty reply crashes | **fixed** | `loop.run_sample` breaks on `arm.hosted and not reply.content.strip()`. That is the same `.strip()` that `hosted.request` uses to refuse an empty assistant turn, so the two can't disagree. Removing the clause turns `test_an_empty_hosted_reply_ends_the_sample` red. The scorer re-derives the sample as it was recorded: `check_attempt("", "stop", …)` is a parse failure, `loop.scored` picks the only attempt, and `records` checks no ending rule that this sample could break. |
| AW N1: decline rule limited to C2 | **fixed** | `reply.read` declines only when `schema is not None`. Dropping that condition turns `test_a_refusal_finish_is_a_decline_only_for_a_hosted_arm` red. No committed run under `runs/` has `"finish": "refusal"` (all 2,366 attempts are `stop`), so no recorded B-arm verdict changes. |
| Exec NIT-2, AW N5: 20.0 and repeated keys | **fixed** | Putting back the stock `Draft202012Validator` turns the `[20.0]` case red. Replacing `grammar and _repeats(...)` with `False` turns the repeated-key case red. |
| AW N3, N4: `reply` imports `hosted`; bool `schema_errors` | **fixed** | `hosted.py` no longer imports `jsonschema` or `reply`. `DECLINED` and `breaks_schema` now live in `reply.py`, and `schema_errors` is gone. |
| Exec S3 + model-echo NIT: no written trigger | **fixed** | The README lists what the probe must show (N4 covers one vague item). |
| Trust N2: say a resume repeats the call | **fixed** | Both `HostedReplyRefused` messages now say so. The call is settled before its reply is read, so the claim is true. |
| Exec NIT-3: docstring shows a refused command | **fixed** | The test command has no `--spend-cap-usd`, and the probe's has `--spend-cap-usd 5`, which `_c2_cap` accepts. |
| Exec NIT-4: header mismatch refuses after the sealed read | **deferred** (by the reviewer) | Why: nothing is sent, and the read happens in-process at the test itself. Trigger: the instrument refreeze that must list `hosted.py` (today's expected red), or the next change to `runcell`, whichever comes first. |
| AW N2: "full schema when hosted" decided in two places | **rejected** (reviewer) | Why: `check_attempt` has no pack, and the two sites are held together by a test. Mutation in `outcomes._b_outcome` (`schema=None`): `test_c2_is_re_derived_under_the_full_schema_the_loop_held_it_to` goes red. The same test, through `loop.run_sample`, also covers the loop's side. |

## Runs

- Spike suite (`spikes/`, `../.venv/bin/python -m pytest -q specgen1b/tests`): 451 passed and 1 failed. The failure is
  the expected one: `test_this_tree_is_the_frozen_one...`, where `freeze.sha256` doesn't list `hosted.py`. After the
  run, no file appears under `spikes/specgen1b/runs/`, so no test leaves `C2_LEDGERS` unpatched. The only
  `--test` C2 runs are in `test_specgen1b_hosted.py`, and all of them go through `_stand_in`.
- Root: `tests/test_isolation.py tests/test_determinism.py`: 181 passed.
- Crash fuzz (`<scratchpad>/delta2/fuzz.py`) on `check_attempt` for C2 with the full schema:
  - 3,000 Hypothesis JSON values placed in each field and at the top level, plus 3,000 arbitrary texts under
    `stop`, `refusal` and `length`.
  - Nesting at depths 10 to 100,000, both as arrays and as objects, in real fields and in an extra key.
  - NaN, ±Infinity, `1e400`, a lone surrogate and a 5,000-digit integer.

  Nothing crashed. `_repeats` runs only when `grammar=True`. C2 is always constrained (`b_arm_sampler` never passes
  `constrained=False`, and the scorer's `constrained` follows the header's non-null digest), so `parse_reply` has
  already parsed the whole reply with `json.loads` into a dict, and the second parse can't fail. A deep or odd value
  is caught by the validator before `_repeats` is reached.
- The strict integer checker doesn't change any local verdict: `schema` is passed only when `arm.hosted` (in
  `loop.run_sample` and `outcomes._b_outcome`), and the A3 rerun never calls `reply.read`.

## New findings

No BLOCKER and no SHOULD-FIX.

**N1 (NIT), `spikes/specgen1b/README.md` lines 48 to 53, O110 (2): the documents no longer match the code.**
- The README still says "C2's spend is held by a ledger beside its run file". For the final test that is now false:
  the ledger is `runs/c2-test-<pack16>-<model>.spend.jsonl`.
- The README says "C2 ends a sample at a decline", but the code also ends a sample at an empty reply (O110 (1) as
  amended).
- O110 (2) says replies are validated "against r1 itself (`jsonschema`, the reference validator)". The code holds
  integers to JSON integers and refuses a repeated key, which the reference validator doesn't do.

Failure scenario: whoever runs the final test, or reads the pre-registration amendment, looks for the ledger in the
wrong place. They also can't see from O110 why a reply that the reference validator accepts was scored as a parse
failure. Fix (unverified): update the two README sentences, and name both additions in O110 (2), since that is the
amendment to the pre-registration.

**N2 (NIT), `run.py::_c2_ledger`: the cap holds within one checkout only.** The ledger is in the working tree under
`spikes/specgen1b/runs/` and is untracked until someone commits it. A rerun from another worktree, or from the Mac
mini, starts from a fresh $150.

Failure scenario: a test run stops at the cap here, and a rerun in another clone spends up to $150 more. Fix
(unverified): the README should say that the final test runs from one checkout and that its ledger is committed
after each run, or the ledger's location should be stated where O110 (4) is.

**N3 (NIT), `run.py::_run_c2` and the refusal test: no assertion that a refusal leaves no ledger.**
- `Spend.open`, which can rewrite a torn ledger tail, and `C2_LEDGERS.mkdir` both run before `serve.client` refuses
  the key.
- I confirmed by hand that no ledger file is written; only an empty directory is created.
- `test_c2_refuses_before_any_request...` asserts that the sealed prompts aren't read and that no request is made, but
  it doesn't assert that no ledger is created. A future reorder could therefore put a reservation before a refusal
  without any test going red.

Fix (unverified): in that test, assert that `tmp_path / "ledgers"` holds no `*.spend.jsonl`.

**N4 (NIT), `README.md` "Before C2's test run": one of the probe's checks can't fail.** Its last item, "the thinking
size per attempt … against O109's estimate of 3,000", has no threshold. "If any fails" therefore can't apply to it,
and the probe can't block the test run on its thinking size. Fix (unverified): state what ratio to the 3,000 estimate
counts as a failure, or relabel the item as a measurement to report.
