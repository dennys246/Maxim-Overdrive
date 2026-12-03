# Stage 1b C2 build, delta 1: Architecture and Wire integrity
Reviewed: aff9bab..3f76f2d (phase6/specgen1b-c2).

**What I ran:**
- `pytest -q specgen1b/tests` from `spikes/`: 446 passed and 1 failed. The failure is the expected freeze-manifest red: `freeze.sha256` doesn't yet list `hosted.py`, and the refreeze is still to come.
- `ruff check spikes/specgen1b`: clean.
- `scripts/lint_standards.py`: PASS.
- An AST count of function-body sizes: nothing new is near 40 lines. The largest are `run._run` at 29 and `check_attempt` at 31; `read_instrument` at 43 by my rough count is pre-existing and untouched.
- One throwaway test, `<scratchpad>/delta-aw/test_empty_turn.py` (finding S1 below).

I did not open the sealed directory.

## Status table

| Finding | Status | Evidence |
|---|---|---|
| Arch S1 / Wire N5 (cap not pinned; one ledger per file) | **open, in part** | The cap is fixed. It is pinned at `instrument.yaml` `final_test.c2_spend_cap_usd: 150`. `instrument._check_final_test` accepts only a positive int. `run._c2_cap` refuses `--spend-cap-usd` and `--limit` on a test run, and caps a probe at $10 or less (`hosted.PROBE_CAP_MAX_USD`). That half matches O110(4). The other half is not fixed: see S2 below. |
| Arch S2 / Det N2 (C2's request sits unfrozen) | fixed, until the refreeze | `hosted.py` is in `freeze.FROZEN` and holds the request, reply, prices, `MAX_TOKENS`, `EFFORT`, `MAX_RETRIES` and the ledger. `serve.py` keeps only the client, the clock and the call. The header records `decoding.schema_sent_digest`. It only holds once `freeze.sha256` is regenerated; the red test shows it isn't yet. |
| Arch S3 (16,000 tokens had no ruling) | fixed | O110(3); `hosted.MAX_TOKENS = 16_000`. |
| Arch S4 (lockfile headers deleted) | fixed | The 3-line header is back in both `constraints/py3.12.txt` and `py3.14.txt`. jsonschema and its four transitive packages were added, and no existing pin moved. |
| Arch N1 / Wire N4 (two owners of the header; SDK version twice) | rejected: a NIT, the author's call | Reason accepted: both copies are in `MUST_MATCH`, so they can't diverge silently. The `engine`/`decoding` replacement is now one function, `c2_host`, merged with `{**head, **host}`. |
| Arch N2 (`--hosted-model` redundant) | rejected: no defect | It is a confirmation, checked in `_c2_cap`. |
| Arch N3 (`final_test` as a dataclass) | rejected: a NIT, the author's call | `_check_final_test` checks all three keys. The type is now `dict[str, Any]`, looser than before. |
| Arch N4 / Executor S2 / Trust N1 / Det N1 (meter undercounts) | fixed | `Spend.reserve` writes the worst case × (1 + 2) before the call. `settle` writes the reported tokens plus `retries_taken` × the worst case. `_total` keeps an unsettled call at its reservation. I confirmed `APIResponse.retries_taken` exists in SDK 2.16.0 (`_response.py`), and the client is built with `max_retries=2`. The docstring's claim is now true. |
| Arch N5 (corrupt ledger line gives a traceback) | fixed | The ledger is read through `strict.read_jsonl`, and `FileRefused` is in `run.main`'s caught list. Each rejection is tested (`test_a_ledger_that_isnt_this_codes_is_refused…`). |
| Arch N6 (probe header lacks pack and iteration) | fixed, in part | The header now has `pack_sha256`, `iteration`, `engine` and `decoding`. `spike_tree` and the code identity are still absent; a NIT, the author's call. |
| Arch N7 / Wire N2 (refusals not counted apart; context-window stop) | fixed | `reply.read` maps finish `refusal` to `hosted.DECLINED`, which shows in `scorer.cell_metrics.classes`. `model_context_window_exceeded` becomes an overflow, read as truncated. Both are tested. |
| Arch N8 (lockfile moves every header) | rejected: informational, no defect | |
| Wire S1 (a capped C2 run blocks §6's rule) | fixed | `require_complete` now refuses only when `what == "b-arms"`. `records.WHATS` has exactly three kinds (b-arms, a3-rerun, c2), so a3-rerun stays exempt as before. The only other reader of `ctx.incomplete` is `score`'s `incomplete_runs` report, which still lists C2. A C2 test row was added. |
| Wire S2 (torn tail blocks the C2 resume) | fixed | `run._start_date` calls `generate.repair_tail` before `read_run`, and refuses a header with no date. The test `…resumes_after_a_torn_line…` covers it. |
| Wire N1 (the digest isn't what was sent) | fixed | `c2_host` and `hosted.request` both go through `hosted.sent_schema` of `pack.schema(C2)`. `loop.request_body` passes the schema through as `dict(schema)`. |
| Wire N3 (C2's tokens include thinking) | rejected: a NIT, the author's call | The header says thinking is on. The promise to note it "for the report" is not recorded anywhere in the tree. |
| Wire N6 (no shipped-shape C2 test; stale comment) | fixed | `_c2_run` is in the hash-seed test's run set, and the comment on the A0 test is rewritten. |

## New findings

No BLOCKERs.

### SHOULD-FIX

**S1. `hosted.py::request` and `loop.py::run_sample`: an empty reply that ends normally still crashes the run.**
- **Scenario:** C2 answers with `stop_reason: end_turn` and no text, or whitespace only.
- **What happens:**
  1. The reply reads as a parse failure and is fed back.
  2. The loop appends `{"role": "assistant", "content": ""}`.
  3. On the retry, `hosted.request` raises a plain `ValueError` ("C2 never sends an empty assistant turn").
  4. `ValueError` is not in `run.main`'s caught tuple, so the run ends in a traceback.
  5. The sample's earlier attempts are lost, the first call is already charged, and a resume redraws the same prompt.
- **Verified:** `<scratchpad>/delta-aw/test_empty_turn.py` raises at `hosted.py:85`.
- **Scope:** O110(1) closed this hole only for `refusal`. The guard turns the API's 400 into a local crash, not a handled outcome.
- **Fixes (unverified):**
  - Either the owner rules what an empty normal-stop reply is, for example a parse failure that ends the sample, or one sent with a placeholder turn.
  - Or, as the minimum, raise `hosted.HostedReplyRefused` from `hosted.reply` when an `end_turn` has no text, so the run stops cleanly with "refused".
- Either way, add a test.

**S2. `run.py::_c2_out` and `hosted.Spend.open`: the final test's $150 is per run file, not per final test.**
- The ledger is `out.with_suffix(".spend.jsonl")` under the free `--out-dir`.
- **Scenario:** a second `c2 --test` run with a new `--out-dir` opens an empty ledger and may spend another $150. The scorer's one-file-per-cell rule only refuses later, after the money is spent.
- O110's own reason names "reruns in new directories each had a full $150". The fold pinned the cap's value but not its scope.
- **Fix (unverified):** keep the final test's ledger at a path that doesn't depend on `--out-dir`, for example under `spikes/specgen1b/runs/` keyed by the pack's SHA-256 and the model. Or record an owner line that the cap is per run file.

### NIT

**N1. `reply.py::read` and `loop.py::ends`: the decline rule is not limited to C2.**
- `finish == "refusal"` becomes `declined` and ends the sample for every arm. O110 says "for C2 only", and the loop docstring says "(C2 only; O110)".
- It is harmless today: all 2,366 committed attempts in `runs/` finish `"stop"`, and llama-server never emits `refusal`.
- Still, the frozen rule says something different from the code. Gate it on the arm being hosted, or on `schema is not None`.

**N2. `loop.py::run_sample` and `outcomes.py::_b_outcome`: one owner per contract.**
- The rule "the full schema is applied when `arm.hosted`" is written twice: `pack.schema(arm) if arm.hosted` and `pack.schema(a) if a.hosted`.
- The re-derivation test would catch a divergence, but `check_attempt` already has `arm`. Deciding there, given the pack's schema, would leave one site.

**N3. `reply.py` imports `hosted` (separation of concerns).**
- Step 1's pure parse module now imports the API module only for a string constant and a validator. That pulls `anthropic` into every scorer and local-arm import path.
- `DECLINED` and `schema_errors` belong with reply and check; `hosted.py` then needs only the request, the reply mapping and the ledger.

**N4. `hosted.py::schema_errors`: the name and docstring promise errors; it returns a bool.**
- Suggest `breaks_schema`.

**N5. A claim in the docstrings and README.**
- They say C2 is "scored on B2's output space". jsonschema counts `1.0` as an integer, while B2's grammar can't emit `1.0` for an integer field, so the two spaces are close but not identical.
- What happens to such a value afterwards is decided by later steps (convert or check), not by step 1.
- I didn't trace those steps; it belongs to the Trust lens. Either soften the claim or verify it.

## Contract consumers checked, no further finding

- **`declined`:** `check_attempt` gives no fault and no verdict. `loop.ends` stops; nothing is fed back.
- **`declined` in `outcomes`:** the code is `None`, so `classes` shows a bare `declined`. `m1_pass` is false, so it is never a C1 candidate in `labelsets.test_items` or the iteration draw.
- **`declined` elsewhere:** `labelpage` reads no class. No document lists a closed set of classes.
- **`schema` keyword:** passed only by `loop.run_sample` and `outcomes._b_outcome`. No other caller of `check_attempt` or `reply.read` exists outside the tests, and the default `None` leaves the B arms unchanged.
- **`decoding` keys** (`schema_sent_digest`, `full_schema`, `client_retries`; `schema_sent` and `retries` removed): the only reader is `records.done` through `MUST_MATCH`. No C2 run file is committed.
- **Ledger line format** (`{call, reserved_usd}` / `{call, settled_usd}`): the only reader is `hosted._total`, and no ledger is committed.
- **`final_test.c2_spend_cap_usd`:** read by `_check_final_test` and `run._c2_cap` only. `runset._pinned_pack` reads only `pack_sha256`.
- **README:** its commands and its summary match the code apart from N5.
- **O110 coverage:** the frozen-file changes are exactly O110(1)–(4) and its §6 sentence. The one addition beyond them is `MAX_RETRIES = 2`, which changes only the client's retries and the meter, not what is scored.
