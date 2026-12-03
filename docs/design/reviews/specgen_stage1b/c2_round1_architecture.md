# Stage 1b C2 build, round 1: Architecture
Reviewed: origin/main..aff9bab (phase6/specgen1b-c2).

## Architecture lens: phase6/specgen1b-c2 (origin/main..aff9bab)

**What I read:** the full diff; `records.py` (HEADER_KEYS, MUST_MATCH, done), `runcell.header`, `loop.run_sample`, `reply.read`, `check.check_attempt`, `outcomes._b_outcome`, `provenance`, `freeze.py` (FROZEN/UNFROZEN), and O107/O108/O109. I ran `ruff check spikes/specgen1b/` (clean) and an AST count of function bodies: the largest are `_run` 30, `parse_args` 28 and `_run_c2` 27, all under the 40-line cap. I diffed the lockfiles against origin/main and checked the API facts (Fable 5.2 at $8/$40 per MTok, `output_config.effort`/`format`, `transform_schema`, thinking billed as output) against the installed SDK 2.16.0 and the claude-api reference. I did not open the sealed test-prompt directory.

No BLOCKERs.

### SHOULD-FIX

**S1. `run.py::_run_c2` and `serve.py::Spend.open`: the cap is neither pinned nor global.** O109 says "150 US dollars for the whole C2 run". In the code:
- The cap is a free CLI float. `--spend-cap-usd 1500` runs, and only the header records it. The model, by contrast, is pinned in the frozen `instrument.yaml` and the run refuses any other.
- The ledger is `out.with_suffix(".spend.jsonl")`, so there is one ledger per output file. Each probe (new file, since a probe refuses an existing one), each test run in a new `--out-dir`, and each re-probe after a crash starts again at $0 with a fresh 150.

Failure scenario: three probes and one test run in a new directory each meter up to 150 independently, and nothing ever sums them. Fix (unverified): pin `spend_cap_usd` beside `c2_model` in `final_test`, or as a `serve` constant next to `C2_EFFORT`. Keep one ledger per C2 campaign that probes also charge, or get the owner to rule that probes are outside the cap.

**S2. `serve.py::hosted_request`: what C2 is actually asked sits in an unfrozen module and is recorded only as prose.** The function sets the transformed schema, `max_tokens` 16,000 and effort `high`. These are instrument choices, not IO.
- The header's `schema_digest` is the digest of the untransformed pack schema (`outcomes._b_outcome` requires that).
- What was actually sent is described only by the string `"schema_sent": "anthropic.transform_schema of …"` plus the SDK version.
- An SDK upgrade that changes `transform_schema`, or an edit to `serve.py` between the probe and the test, leaves no data trace beyond `spike_tree`, which the scorer does not compare.

On the question you asked: the cost argument for keeping this in `serve.py` is weak. `freeze.py` lists FROZEN explicitly, so a new module means editing `freeze.py`, but `freeze.py` is re-hashed in the refreeze that is already required. A pure `hosted.py` (translation, price table, reply mapping) would be frozen and need no `SPIKE_HOST` exemption. `serve.py` would keep the client, the clock and the ledger IO. Minimum alternative (unverified): add `digest(transformed schema)` to `decoding`.

**S3. 16,000 output tokens for C2 is a pre-registration choice with no record.** Brief §6 gives B arms A3's decoding (4,096). O109 names the effort and the cap but not C2's `max_tokens`. `max_tokens` decides C2's `truncated` outcome class, and thinking counts against it. The header records the value, so it isn't hidden, but it changes the instrument beyond what O107 and O109 authorize. Fix: get an owner line, either an amendment to O109 or a new record, before the refreeze.

**S4. `constraints/py3.12.txt` and `py3.14.txt`: the hand-written header was deleted.** Regenerating with `--no-header` dropped three comment lines: O32's provenance, the exact `uv pip compile … --extra dev --extra maxim` command, and the drift-job note. I grepped `tests/`, `scripts/` and `.github/`, and nothing else holds the regeneration command. No test caught the loss. Every pin otherwise only gained lines; no existing version moved (verified by diffing package lines against origin/main). Fix: restore the three lines (verified the deletion; the restore is unverified).

### NITs

**N1. The header now has two owners (`run.py::c2_host`, `head.update(...)`).** The frozen `runcell.header` builds llama.cpp's `engine` and A3's `decoding`, and unfrozen `run.py` overwrites both. I grepped every reader of `head["engine"]` and `head["decoding"]`. Only `records.done` uses them (equality via MUST_MATCH), plus `c2_host` itself reading back `engine.date`, so no reader breaks today. But the shape of C2's header is now defined outside the frozen side, with no validation. At the refreeze, consider letting `header()` take `engine` and `decoding`. Separately, `runtime` and `engine.sdk` both state the SDK version.

**N2. `--hosted-model` is redundant.** It must equal `inst.final_test["c2_model"]`. This is a confirmation, not a second owner, so acceptable. `PRICES_USD_PER_MTOK` is a third place the id appears, but a mismatch there refuses loudly in `Spend.open`.

**N3. `Instrument.final_test: dict[str, str]`.** A frozen `FinalTest(pack_sha256, c2_model)` dataclass would make a misspelled key fail type checking instead of raising KeyError at run time ("push invariants into types").

**N4. `serve.py::hosted` has `max_retries=6` with `timeout=900`.** A request that times out client-side but completed server-side is billed and retried, and the ledger never sees it. When the final `APIError` stops the run, nothing is charged at all. The bound is about $0.65 per lost attempt, up to 7 per call. O109 accepted "from the token counts the API reports", so this is a documented divergence, not a breach. Still, the docstring's "the meter never counts less than the invoice" is false here, and also for cache writes (priced at the input rate rather than 1.25x). Cache writes are moot today because no `cache_control` is sent. Fix: correct the comment, or log the reserved worst case on an `APIError`.

**N5. `serve.py::Spend.open` crashes on a corrupt ledger line.** `json.loads` on a mid-file corrupt line raises `JSONDecodeError`, which `run.main` doesn't catch, so the run ends in a traceback instead of `run: refused`.

**N6. `run.py::_c2_probe`: the probe header records the model, engine and decoding, but not the pack's SHA-256, the iteration or `spike_tree`.** It has no reader either. The probe exists to size the thinking-token assumption behind the cap, so it should name which pack and code it ran. Keeping probes out of the run format is sound: records allows C2 only on split `test`, and a probe written as a run file would be scoreable.

**N7. A refused prompt is not counted separately.** A `stop_reason` of `refusal` becomes finish `refusal` and is classed `parse_failure` (A3 parse). C2 is the ceiling diagnostic, and a safety refusal is not the same as "the model can't do the task". The scorer's report can't separate the two without reading raw `finish`. Suggest reporting the count of refusals.

**N8. The lock change moves `lockfile` in every header.** Rescoring k01–k04 now reports `lockfile` as moved and needs `--rescore-on-this-tree`. That is expected; it is listed so it isn't a surprise.

### Judgments on the specific asks

- **No server-side fallback: correct.** A fallback would answer under C2's pinned model id and break O109's "C2 runs Claude Fable 5.2", turning the ceiling diagnostic into a mix of models. `hosted_reply` also refuses any `message.model != model`, so even an accidental fallback stops the run rather than mislabelling it. Feeding a refusal back as an unreadable reply is honest; N7 covers how it is reported.
- **Root cause vs band-aid:** the `_one_file_per_cell` change fixes a real defect (before it, a C2 file could never pass, since it required one of the engine's local models). `_pinned_pack` is the pin O107 deferred to "C2's client". Both are root fixes.
- **Changes to frozen files:** instrument, instrument.yaml and runset carry exactly the O107 pack pin and the O109 model pin. Beyond those, S3 (max_tokens) and the schema transform (S2) are the only instrument choices O107 and O109 don't explicitly cover.
- **Lock placement in `dev`: right.** `testpaths` includes `spikes/specgen1b/tests`, and `serve.py` imports `anthropic` at module level, so the gate environment must have it. The `>=2.16` floor matches the house style for non-contract tools, and the lock pins 2.16.0.
- **Size and complexity:** within limits, ruff clean.
