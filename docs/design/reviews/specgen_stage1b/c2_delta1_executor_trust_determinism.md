# Stage 1b C2 build, delta 1: Executor, Trust boundary, Determinism and replay
Reviewed: aff9bab..3f76f2d (phase6/specgen1b-c2).

## Summary

The fold mostly holds, but the fold table claims two things the tree doesn't deliver. Most important: **a missing API key is still not refused.** With the real SDK, a run with no key reads the sealed prompts first, then dies with a traceback (Trust S2, new SF-1). The second claim is that Executor S3 was deferred to the probe, but that deferral isn't recorded anywhere.

The questions you asked:
- **B-arm and A3 verdicts are unchanged.** I rescored every committed run set (k01, k02, k03, k04, k04-paired-p02, each with a3-dev) on an archive of aff9bab and on 3f76f2d, under PYTHONHASHSEED 1 and 2. Each set gave one output digest across all four runs, so the bytes are identical.
  - To get past the stale manifest, a stub in `<scratchpad>/delta-etd/rescore.py` returns the manifest from `freeze.check`.
  - No local run file has `finish: "refusal"`: 18,979 are `stop` and 9 are `length`. So `reply.read`'s new decline branch, which isn't gated on `hosted`, can't fire for a local arm.
- **The ledger never goes negative.** Every row is checked to be at least 0, and a settled call replaces its reservation.
  - I found no under-count apart from cache writes priced at the input rate, and no request asks for caching.
  - Over-counts are possible (an unsettled 4xx stays at 3 × its worst case), and that is the safe direction.
- **Rescoring a C2 run stays bit-identical across hash seeds.** `_c2_run` is now in `test_the_scorer_scores_and_draws_alike_under_two_hash_seeds`.

**Suite:** 446 passed, 1 failed, and the failure is the expected `test_this_tree_is_the_frozen_one...` (manifest lacks `hosted.py`).

**Mutations:** I made six, each restored byte-for-byte, and every one turned a test red. `git status` was clean at the end.

| # | Mutation | Result |
|---|---|---|
| M1 | `DECLINED` removed from `loop.ends` | 2 red |
| M2 | `outcomes` without the full schema | 1 red |
| M3 | `settle` without the retries term | 1 red |
| M4 | `_start_date` without `repair_tail` | 1 red |
| M5 | overflow mapping removed | 1 red |
| M6 | `reserve` ignores the call's worst case | 1 red |

## Status table

| Finding | Status | Evidence |
|---|---|---|
| Executor B1 (a decline sends an empty turn; the run stalls) | **fixed** | `test_a_decline_ends_the_sample...`; M1 red. `hosted.request` refuses an empty assistant turn. A narrower version remains (NIT-1). |
| Executor S1, Wire S2, Det SF1, Trust S4 (a torn tail blocks the resume) | **fixed** | `run._start_date` repairs the tail before `read_run`, and refuses a header with no date via `FileRefused`; the resume test tears a line; M4 red. |
| Executor S2 (meter), Trust N1, Det N1, Arch N4 (meter undercounts) | **fixed** | Read `Spend.reserve`, `settle` and `_total`: reserve before the call at 3 × worst case, and an unsettled call keeps its reservation. A torn line can only be a reservation for a call never made, or a settle line whose reservation survives. M3 and M6 red. |
| Arch S1, Trust S5, Wire N5, Executor S2 (cap) | **fixed in part, open in part** | **Fixed:** the cap is pinned. `final_test.c2_spend_cap_usd` is held to a positive int (three new parametrized cases), and a test run refuses `--spend-cap-usd`. **Open:** the ledger is still per `--out-dir` (SF-2). |
| Executor S3 (retries drop thinking blocks; schema complexity) | **open** | The fold says it is deferred to the probe, citing "README; O110". Neither names it: grepping both for thinking, complexity and retry finds nothing. A `deferred` status needs the trigger written down, e.g. "the probe confirms attempt 2 succeeds before `--test`". |
| Arch S2, Det N2 (what C2 is asked sits unfrozen) | **fixed** | `hosted.py` is in `freeze.FROZEN`. It isn't in `tests/test_determinism.py::SPIKE_HOST`, so the determinism scan covers it. It reads no clock. |
| Trust S1 (ledger fails open or crashes) | **fixed** | `strict.read_jsonl`, exact keys, type and range checks; 12 parametrized rejections (NaN, negative, an int cost, call 0, a float call, an extra key, a missing key, a repeat, settled without a reservation, a repeated key, a list, garbage). |
| Trust S2 (sealed read before a refusal; a missing key is a traceback) | **open** | The order is fixed. The missing-key refusal does not happen with the real SDK 2.16.0 (SF-1). |
| Trust S3 (C2 scored on a looser output space) | **fixed** | `schema_errors` sits in `reply.read`, reached from both the loop and `outcomes`; M2 red. Fuzzed with 100k-deep nesting, 4,000-digit ints, 1e999, NaN, 5,000 parts and a 2M-character intent: every one ended `parse_failure`, none raised. A residual gap is NIT-2. |
| Det SF2, Wire N6 (no C2 run in the hash-seed test) | **fixed** | `_c2_run` (constrained, with a decline) is in the hash-seed test, and the test passes. |
| Det SF3, Wire N2 (a context-window stop halts the run) | **fixed** | `hosted.reply` maps it to an overflow, which reads as truncated; M5 red. |
| Trust N2 (message should say a resume repeats the call) | **open** (NIT) | The `HostedReplyRefused` text is unchanged. Failing closed is fine. |
| Det N3 (tests read the wall clock) | **fixed** | I made `serve.today` raise: only the expected freeze test went red. |
| Det N4 (stale comment) | **fixed** | The comment is rewritten, and the new full-schema re-derivation test goes red under M2. |
| Trust N3, Executor NIT (`--limit` ≤ 0, `--probe-iteration` 99) | **fixed** | Parametrized refusals in `test_c2_refuses_before_any_request...`. |
| Executor NIT (`ValueError` outside `main`'s tuple) | **open** | See NIT-1. |
| Executor NIT (cache-write wording) | **fixed** | The `hosted.py` docstring now says no request asks for caching. |
| Executor NIT (exact `message.model` match) | **open** | Not in the fold table. Only the probe can show it; record it with Executor S3's trigger. |
| Trust N4 | no finding | — |

## New findings

**SF-1 (SHOULD-FIX). `serve.py::client`: a missing key is not refused, and the test asserting it stands in an SDK behaviour that doesn't exist.**
- `anthropic.Anthropic()` 2.16.0 does not raise without a key. It raises `TypeError("Could not resolve authentication method...")` at request time.
- I ran the real `_run_c2` path with the key unset, `HOME` moved and `ANTHROPIC_BASE_URL` set to a closed port (`<scratchpad>/delta-etd/t/test_nokey_real.py`). The result:
  - the stood-in sealed prompts were read;
  - the ledger got `{"call": 1, "reserved_usd": 2.0382}` for a call never made;
  - `run.main` raised an uncaught `TypeError`, a traceback rather than a refusal.
- Each keyless launch of the final test therefore reads the sealed set and permanently takes about $2.04 of the $150 cap.
- `test_c2_refuses_before_any_request...[NOKEY]` and `test_the_client_refuses_...missing_key` both monkeypatch `Anthropic` to raise `AnthropicError`, so they pass while the shipped path fails.
- Fix (unverified): after building the client, refuse when no credential resolves. I verified that `api_key` and `auth_token` are both `None` with no key, but the SDK's `default_credentials` path also needs handling. Then test with the real constructor and a cleared environment.

**SF-2 (SHOULD-FIX). `run.py::_run_c2` and `_c2_out` with `hosted.Spend.open`: the final test's ledger is per `--out-dir`.**
- A second `--test` run with another `--out-dir` gets a fresh run file and a fresh $150 ledger, and samples the sealed set again.
- O110's own reason for ruling (4) names this ("reruns in new directories each had a full $150"), and the tree doesn't close it.
- `runset` would refuse two C2 test files in one scoring set, but only after the money is spent.

**NIT-1. `hosted.py::request` with `loop.run_sample`: B1's stall survives for an `end_turn` with empty or whitespace text.**
- Such a reply is a parse failure, so it is fed back, and the next request carries an empty assistant turn. `request` then raises `ValueError`.
- `ValueError` is not in `run.main`'s tuple (only its subclass `FileRefused` is), so the run ends in a traceback, and a resume repeats it.
- Nothing is spent, because `request` raises before `reserve`. Under structured outputs this is unlikely.

**NIT-2. `hosted.py::schema_errors`: Draft 2020-12 treats `20.0` as an integer, and duplicate keys pass `protocol.parse_reply`.**
- Measured: `max_cm: [20.0,…]`, `part: 1.0` and `rests_on: [0.0]` end in class `refused` (a world refusal), not `parse_failure`. A duplicated `intent` key is accepted.
- B2's grammar can't emit any of these, and the API's integer constraint very likely can't either. The class split and feedback could still differ from B2's.

**NIT-3. `run.py` module docstring:** it still shows the final test's command with `--spend-cap-usd 150`, which the run now refuses.

**NIT-4. `runcell.run_cell` (`records.done`):** a resume whose header no longer matches the file (say, after an SDK upgrade) refuses after `_c2_prompts` has read the sealed file. Nothing is sent. This predates the fold and B-arm runs do the same, but it is a remaining "refusal after a sealed read".

All scratch files are under `<scratchpad>/delta-etd/`. I edited nothing in the worktree, made no API call and set no key.
