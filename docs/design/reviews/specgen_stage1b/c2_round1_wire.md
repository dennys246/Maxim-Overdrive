# Stage 1b C2 build, round 1: Wire integrity
Reviewed: origin/main..aff9bab (phase6/specgen1b-c2).

## Wire integrity review: aff9bab (plus the O108 and O109 records), `origin/main..HEAD`

**Method.** I read every consumer of the changed contracts outside the hunks: `records.py` (`_check_header`, `done`, `MUST_MATCH`), `runcell.header` and `run_cell`, `runset.load` and its checks, `outcomes._b_outcome` and `_cost`, `scorer.cell_metrics`, `objective`, `require_complete`, `decision` and `_labels`, `labelsets.test_items`, `labels._key_row` and `read_key`, `provenance.drift`, `drift.compare`, `loop.run_sample` and `attempt_record`, `reply.read`, and stage 1's `protocol.parse_reply`. I built a C2 test-run fixture through the real path with no API calls: `run.main c2 --test` against a FakeAPI, then `records.read_run`, then `runset.load` together with an R/B2 test run, then `scorer.cell_metrics`, `objective`, `labelsets.test_items` and `require_complete`, then a torn-tail resume. Script: `<scratchpad>/review-wire/test_c2_wire.py` (run from `spikes/`).

**What the fixture showed.** The C2 file round-trips. Its cell is `claude-fable-5-2/C2`, shown beside the B cells. `objective` and `decision` read only S and R. Its C1 candidates are drawn as `c1` in the test set. `finish` maps as the loop expects: `end_turn` → `stop`; `max_tokens` → `length`, which reads as truncated; `refusal` → `parse_failure`, which is fed back. The sent schema's digest differs from the header's `schema_digest`. The torn-tail resume exits 2.

### Contract table

| Contract | Producers (before → after) | Consumers | What each consumer gets, before → after |
|---|---|---|---|
| Header `engine` (persisted) | `runcell.header` (llama.cpp) → for C2, `run.c2_host` replaces it | `records.done` (`MUST_MATCH`); `run.c2_host` on resume (`engine.date`) | Nothing else reads `engine`. A resume matches when the date is kept. |
| Header `decoding` | `runcell.header` → `c2_host` for C2 | `records.done` only | It matches on resume. A different `--spend-cap-usd` refuses the resume, which is correct. |
| Header `runtime` | `serve.local` → `serve.hosted` (`anthropic-python <ver>`) | `done` only | OK, but the SDK version is also in `engine.sdk` (see N4). |
| Header `model.id` = `claude-fable-5-2` | `run._run_c2` | `runset._one_file_per_cell` (new allowed set), `records.read_run` key check, `scorer._cells`, `objective` and `decision` (S and R only), `labels` key rows (any text), `labelsets.test_items` (`HOSTED`) | C2 sits beside the rule, never inside it (O58), with one exception: S1 below. |
| `schema_digest` (r1's schema, not what was sent) | `runcell.header(schema=pack.schema(C2))` | `outcomes._b_outcome` (pack match, and `grammar=True`) | Consistent for re-derivation. The sent schema is not described by a digest (N1). |
| `final_test` (instrument) | `instrument.yaml` | `run.frozen_pack`, `_run_c2`, `runset._pinned_pack`, `_one_file_per_cell` | One owner: the instrument. The price table in `serve.PRICES_USD_PER_MTOK` refuses loudly if the model drifts. |
| `generate.Reply` from `serve.hosted_reply` | new | `loop.run_sample` → `check_attempt`; `records._check_attempt`; `outcomes._cost` (M9) | `reasoning_chars` 0 is read by no consumer. `completion_tokens` includes hidden thinking (N3). |
| Ledger `.spend.jsonl`, probe `c2-probe-*.jsonl` | new | `Spend.open` only; no scorer reads them | `read_run` refuses both, which is loud and correct. |
| Request body → Messages API | `loop.request_body` → `serve.hosted_request` | API | Assistant turns are replayed as plain text with no thinking blocks. On Fable 5.2's history-editing check this is safe: the check only fires on a replayed thinking block, and dropping all of them is allowed (from the claude-api reference). |

### BLOCKER

None.

### SHOULD-FIX

**S1. `scorer.py::require_complete` (with `serve.py::Spend.reserve` and `SpendCapReached`): a capped C2 run blocks plan §6's rule.**
- `require_complete` refuses `--decide` if any run other than an A3 rerun is short, and that includes `what == "c2"`.
- Before this diff, a short C2 was a fault. Now stopping at the cap is a designed outcome of the code under O109.
- Scenario: C2 spends its $150 at prompt 150 of 178. The owner runs `scorer --runs <B files> <C2 file> --labels … --decide` and gets "these stopped short: {p04-test-claude-fable-5-2-C2.jsonl: 28}". The only way through is to drop the C2 file from the decision scoring, which removes C2 from the report it is supposed to sit beside. C2's completeness gates the rule, so C2 is inside the rule, against O58.
- Proposed fix (unverified): limit `short` in `require_complete` to `B_ARMS`, and keep reporting C2's shortfall in `run_set.incomplete_runs`. That is already done (`scorer.score` emits every incomplete run).

**S2. `run.py::c2_host` reads the run file before `run_cell` repairs a torn tail, so the resume this commit advertises fails after a mid-write stop.**
- `c2_host` calls `read_run(out)` to recover `engine.date`.
- `generate.repair_tail(out)` only runs later, inside `run_cell`.
- Verified in the fixture: append a partial line to the C2 file, rerun, and the run is refused with "line 5: not strict JSON", exit 2.
- The ledger handles this case (`Spend.open` repairs first); the run file does not. The docstring promises "A stopped run resumes", and the hosted test only covers a clean stop.
- Proposed fix (unverified): call `generate.repair_tail(out)` before the `read_run` in `c2_host`, or read the date with the same repair. Add a torn-tail case to `test_the_final_tests_c2_run_resumes_on_the_date_it_started`.

### NIT

**N1. `runcell.header` `schema_digest` for C2 / `run.c2_host` `decoding.schema_sent`.**
- For A3 and the B arms, the digest means "the schema the server decoded under". For C2 it is the schema before transformation.
- Verified: the digest of the sent `transform_schema(...)` output (`sha256/c14n-1:4cd1…`) differs from the header's (`d814…`).
- The prose in `schema_sent` plus `engine.sdk` lets someone reconstruct it, but no field digests what actually went out.
- Proposed fix (unverified): add `decoding.schema_sent_digest = digest(anthropic.transform_schema(schema))`. `decoding` is free-form and already in `MUST_MATCH`, so no reader changes.

**N2. `serve.py::_FINISH` maps `refusal` to a parse failure in the scorer.**
- `refusal` passes through `reply.read`, and `parse_reply("")` reads it as `parse_failure`. In `scorer.cell_metrics.classes` and S2, a safety decline looks the same as unreadable JSON.
- The raw `finish: "refusal"` survives in the file, but no scorer output counts it. For a ceiling diagnostic, refusals should be visible.
- Separately, the SDK's `StopReason` includes `model_context_window_exceeded`. It is unmapped, so `HostedReplyRefused` stops the run after the call is charged, and every resume retries the same prompt and stops again. This is unlikely at these prompt sizes.

**N3. `outcomes._cost` (M9 `tokens_per_sample`): C2's `completion_tokens` include always-on hidden thinking; the local arms run with thinking off.**
- The fixture showed 6,667 tokens per sample for C2 against 150 for B2.
- This is honest as recorded, since the header says thinking is on. But the report puts those numbers side by side without saying so.

**N4. One owner per contract: the SDK version is written twice in the C2 header.**
- It appears as `runtime` ("anthropic-python 2.16.0") and as `engine.sdk`.
- Both are in `MUST_MATCH`, so they can't diverge silently, but one of them is redundant.

**N5. O109's 150 dollar cap has no owner in code.**
- `--spend-cap-usd` takes any positive number, and the instrument pins the model but not the cap.
- Each probe gets its own fresh ledger, so probe spend is not counted toward O109's "150 dollars for the whole C2 run" and each probe can spend its own full cap.
- The header records the cap, but no reader checks it against O109.

**N6. Claims: `tests/test_specgen1b_scorer.py::test_c2_is_re_derived_without_the_grammar_it_ran_without` describes a path the shipped C2 never produces.**
- Its comment says "C2 ran with no grammar (its schema digest null)", and it builds a header with `schema_digest=None`.
- `_run_c2` always runs constrained, with a non-null digest, through `b_arm_sampler`.
- The test still guards the unconstrained branch in `outcomes`, but no test takes a shipped-shape C2 header (non-null digest, replaced `engine` and `decoding`) through `runset.load` and the scorer. My fixture did, and it passes. Consider committing an equivalent.

### Checked, no finding

- `records.done` and the resume `MUST_MATCH`: OK apart from S2.
- `provenance.drift`: it reads only `src_tree`, `lockfile`, `data_sha256` and `spike_tree.stage1`, none of which change for C2.
- `drift.compare`: dev A3 only.
- `labelsets.test_items` and the `labels` key rows: C2 keys are valid text, and `cut` affects only S's B arms.
- `_pinned_pack` and `_one_pack`: C2 is held to the frozen pack.
- `runset._check_what`: `c2` ↔ `HOSTED`.
- `hosted_reply` token counts: cache tokens are folded into `prompt_tokens`, and `Spend.charge` uses the same function, so the ledger and the run file agree.
- Prices match the claude-api reference ($8 / $40).
- Capability without a caller: none. The `client=` parameter of `serve.hosted` is a test seam; the shipped path uses the default.

No repository files were edited.
