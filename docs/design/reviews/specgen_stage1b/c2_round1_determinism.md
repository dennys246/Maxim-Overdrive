# Stage 1b C2 build, round 1: Determinism and replay
Reviewed: origin/main..aff9bab (phase6/specgen1b-c2).

## Determinism and replay lens: aff9bab (with O108 and O109), `git diff origin/main..HEAD`

### What I ran
- The spike tests `test_specgen1b_hosted.py` plus the C2, frozen-pack and hash-seed tests in `test_specgen1b_scorer.py` (`-k "hosted or hash_seeds or c2 or frozen"`): 37 passed.
- `tests/test_determinism.py` from the worktree root: 107 passed.
- Two throwaway probes in `<scratchpad>/review-det/`:
  - `test_review_det.py::test_c2_hashseed` builds a C2 test run through the real path: `serve.hosted` against a fake API, the header `_run_c2` writes including `run.c2_host`, `runcell.run_cell`, replies that include a `refusal` stop. It sits beside a full B-arm test set. I scored it under PYTHONHASHSEED 1, 2 and 3, ran `--check`, and drew `--draw test` under seeds 1 and 2. The output bytes are identical across seeds, `--check` passes with one digest, the label sets are byte-identical and the key holds C2 items. **PASS.**
  - `test_review_det.py::test_torn_tail_resume` **FAILS**; see SHOULD-FIX 1.
- No real API calls were made.

### Answers to the questions asked
- **Does anything scored depend on the clock, hash order or the API?** No.
  - The scorer never reads `engine` (where date and sdk sit), `decoding`, `runtime` or `machine`. I grepped scorer, runset, outcomes, stats, rules, labels and labelsets.
  - Every verdict is re-derived from `raw` and `finish`, with `grammar` taken from `schema_digest`.
  - `finish="refusal"` goes through `reply.read` as an ordinary parse; only `"length"` is special.
  - `wall_s` (the API latency) feeds M9's cost, but it is read back from the file, so it is deterministic once recorded.
  - The API's nondeterminism ends at the recorded reply, which is what O109 accepted.
- **Different day, SDK version or machine on resume:**
  - Date: kept from the file (`c2_host`) and covered by a test.
  - SDK: an upgrade changes both `engine.sdk` and `runtime`, both are in `MUST_MATCH`, so the resume refuses loudly. The lock pins `anthropic==2.16.0`.
  - Cap: a changed `--spend-cap-usd` changes `decoding.spend_cap_usd`, so it refuses.
  - Machine: deliberately excluded from `MUST_MATCH`, as in stage 1. A resume on another machine is accepted, and the header keeps the first machine's label. That is harmless for a hosted model.
- **Ledger against run file after a crash mid-sample:** consistent. The ledger is written per call after the reply arrives, and the run file per finished sample. On resume, the unfinished sample's calls stay in the ledger, the sample is redone, and both are charged, which matches real spend. Edge cases are below.
- **Determinism scan:** it still scans `run.py`, `runset.py`, `instrument.py` and the new test module. Only `serve.py` is exempt (see NIT 2).

### Findings

**SHOULD-FIX 1: `spikes/specgen1b/run.py::c2_host`, a torn last line blocks the C2 resume.**
- `c2_host(..., resumable=True)` calls `read_run(out)` to recover the start date. It runs before `run_cell`, which is where `generate.repair_tail(out)` happens.
- Failure scenario: a kill or a full disk during the per-sample write leaves a partial last line. The restart prints `run: refused: p04-test-claude-fable-5-2-C2.jsonl line 4: not strict JSON` and exits 2. The run can't resume without someone editing the sealed-set run file by hand, yet the docstring and README promise "a stopped run resumes". B arms don't have this problem, because their header doesn't read the file first.
- Reproduced in `test_review_det.py::test_torn_tail_resume`.
- Proposed fix, **verified**: call `generate.repair_tail(out)` in `c2_host` before `read_run` when `resumable` is set. Applied by monkeypatch in `test_fix.py::test_fix`, the resume passes and the file ends with 3 samples. The red-first test belongs beside `test_the_final_tests_c2_run_resumes_on_the_date_it_started`.

**SHOULD-FIX 2: `spikes/specgen1b/tests/test_specgen1b_scorer.py::test_the_scorer_scores_and_draws_alike_under_two_hash_seeds` has no C2 run.**
- The plan §7 guard (two hash seeds, one digest, the same draw) covers only the B arms and the A3 replay. C2 brings a new model id outside `arms.yaml`, a new cell key `claude-fable-5-2/C2`, a new header shape (`engine`/`decoding` from `c2_host`), a `refusal` finish, and a new branch in `runset._one_file_per_cell` (`allowed = {c2} if HOSTED`).
- Failure scenario: a later edit that walks C2 cells or models through a set (C2 is the only model outside the engine's list) would pass the committed suite and could break the final test's digest or blinding order.
- My probe shows it holds today. Proposed fix, **verified** in `test_review_det.py::test_c2_hashseed`: add one hosted-path C2 run to `test_runs` in that test.

**SHOULD-FIX 3: `spikes/specgen1b/serve.py::hosted_reply` (`_FINISH`), a content-dependent stop halts the run, and resume redraws the sample.**
- `model_context_window_exceeded` is in the pinned SDK's `StopReason` (checked in `anthropic/types/stop_reason.py` at 2.16.0). So are `pause_turn` and `tool_use`. Each raises `HostedReplyRefused`, which stops the run (exit 2).
- On resume, `run_cell` discards the unfinished sample's attempts and samples it again from attempt 0 on a nondeterministic model.
- Failure scenario: a sample whose conversation reaches the context limit on attempt 3 never gets recorded. Locally that case is written as `context_overflow=True`, i.e. class truncated. For C2 it is either redrawn until it happens to fit, which filters what reaches the scorer and slants C2's rates upward, or it recurs every time and the run can never finish. Either way C2 records what local arms record differently. Likelihood is low at about 3k-token prompts, but this is a measurement bias, not just a crash.
- Proposed fix, **unverified**: map `model_context_window_exceeded` to a recorded `Reply(..., context_overflow=True)`, as `generate.Server` does for llama's overflow. Any stop left unmapped should still refuse.

**NIT 1: `spikes/specgen1b/serve.py::hosted` with `Spend`, ledger accuracy under SDK retries.**
- `anthropic.Anthropic(max_retries=6, timeout=900.0)` retries inside a single `messages.create`. `reserve` covers one call's worst case, and `charge` records only the usage of the attempt that succeeded.
- Failure scenario: a client-side timeout or a connection drop after the server has finished generating (which is billed) is retried, and the billed attempt never reaches the ledger. The meter then counts less than the invoice, against O109's "enforced by the client". Separately, `repair_tail` on the ledger drops a torn line, losing up to about $0.64 per crash.
- Small at this scale. A note in the README, or `max_retries=0` with `run_cell`'s resume doing the retrying, would close it (unverified).

**NIT 2: `tests/test_determinism.py::SPIKE_HOST`, whole-file exemption of `serve.py`.**
- `serve.py` now holds `hosted_request`, `hosted_reply` and `Spend` as well as the clock reads. `hosted_reply` makes the `raw`/`finish` that the scorer re-derives from.
- A future `hash()`-ordered or clock-dependent edit there would be invisible to the scan. Moving `today()` and the `time.monotonic` wrapper into a small host-only module, and exempting only that, would keep the translation layer scanned (unverified).

**NIT 3: `spikes/specgen1b/tests/test_specgen1b_hosted.py`, two tests read the real wall clock.**
- `test_the_cap_stops_a_run_before_its_first_request` and `test_an_api_error_after_the_sdks_retries_stops_the_run_for_a_resume` don't monkeypatch `serve.today`. `_c2_probe` calls `c2_host`, and therefore `datetime.now`, before the first sample. Each test then writes a probe header holding today's date.
- No assertion depends on the date, but this breaks "no wall clock in tests", and the scan can't see it because the read happens inside exempt `serve.py`.
- Fix (unverified, trivial): add `monkeypatch.setattr(serve, "today", ...)` to both tests.

**NIT 4: `spikes/specgen1b/tests/test_specgen1b_scorer.py::test_c2_is_re_derived_without_the_grammar_it_ran_without`, stale comment.**
- The comment says "C2 ran with no grammar". `run._run_c2` now runs C2 constrained: `b_arm_sampler` defaults to `constrained=True`, sends `output_config.format`, and the header carries a non-null `schema_digest`.
- The scorer is consistent with the run in both modes, so there is no determinism defect. The test now covers a path the shipped run never takes, and the constrained C2 path's re-derivation is tested only by my scratch probe (see SHOULD-FIX 2).

### Not findings
- The one red freeze-manifest test is expected: the owner rewrites the manifest.
- `_pinned_pack` and `_check_final_test` are deterministic (sorted sets, regex).
- Probe files are refused by `read_run` and can't enter the scorer.
