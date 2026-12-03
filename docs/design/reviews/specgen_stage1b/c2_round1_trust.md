# Stage 1b C2 build, round 1: Trust boundary
Reviewed: origin/main..aff9bab (phase6/specgen1b-c2).

Trust boundary review of phase6/specgen1b-c2 (origin/main..aff9bab). Read-only. I did not touch the sealed directory. I made no API calls. Throwaway scripts are in `<scratchpad>/review-trust/` (fuzz.py, fuzz2.py, ledger.py).

**Headline:** no crash path found in the frozen checks. Of the 55 adversarial replies run through `check.check_attempt(..., grammar=True)` on pack_04's r1 schema, every one ended in a class; none raised. That includes out-of-range `part` and `rests_on` (-1, 99, 10**30), wrong array lengths (0/2/4 for `min_cm`, 1/3 for `center_xy_cm` and `z_cm`), radius 0/-5/10**30, 10**4000, `1e999`→inf, NaN, nesting 100k deep, 400 primitives, 17 parts, a 100k-character intent, refusal text and an empty reply. There are no BLOCKERs. The real problems are a meter that fails open and a false claim about what the checks enforce.

## SHOULD-FIX

**S1. `serve.py::Spend.open` fails open on a hand-edited or corrupt ledger, and crashes on a malformed one.** Lines are read with plain `json.loads`, and nothing checks their values. Measured with ledger.py:
- `{"input_tokens": NaN, ...}`: spent=nan, and `reserve` allows every call. `nan + worst > cap` is always False, so the $150 cap is gone for the rest of the run.
- `-Infinity`: spent=-inf, every call allowed.
- `{"input_tokens": -100000000}`: spent=-$800, so $950 of headroom.
- Float or bool token counts are accepted.
- A string value raises TypeError. A list line raises TypeError. A missing key raises KeyError. A garbage or blank line raises JSONDecodeError. None of these is in `run.py::main`'s refusal tuple, so each is a traceback, not a refusal.

The code's own writes are always ints, so the trigger is a hand edit, a merge or a corrupted file. But this is the only thing holding O109's dollar limit, and it trusts its input completely. None of these rejection paths is tested: `test_specgen1b_hosted.py` covers only the torn tail and invalid caps.
- Proposed fix (unverified): read the ledger with `strict.read_jsonl`, which already refuses NaN/Infinity and repeated keys. Require `exact_keys {"input_tokens","output_tokens"}` and `type(v) is int and v >= 0`. Raise `FileRefused`. Add a test per rejection.

**S2. `run.py::_run_c2` reads the sealed test prompts before refusals it could make first.** Current order:
1. Model check.
2. `--limit` check.
3. `frozen_pack`.
4. `choose_prompts`, which reads and parses the sealed file.
5. `Spend.open`, which refuses an invalid cap or an unpriced model, and per S1 can crash on the ledger.
6. `serve.hosted`. With no credentials, `anthropic.Anthropic()` raises `anthropic.AnthropicError`. That is not an `APIError`, so it is uncaught and prints a traceback after the sealed file has been read.

Concrete case: forgetting to export `ANTHROPIC_API_KEY` at the final test opens the sealed set and then dies with a traceback. No prompt leaves the machine, but the "no sealed read before a refusal" rule is broken, and a missing key is not reported as a refusal.
- Proposed fix (unverified): open the meter and build the client before `choose_prompts`. Catch `anthropic.AnthropicError` (or check credentials) as a refusal. Test the order with a monkeypatched `prompts.read_test_prompts` that fails if it is called.

**S3. Under the API's weakened schema, C2 passes M1 with replies that r1's grammar makes impossible for B2. The serve.py docstring claims otherwise.** The `serve.py` module docstring says the dropped bounds "return in the description and steps 1 to 5 check them, as for any reply". `transform_schema` drops `minimum`/`maximum`, `pattern`, `maxLength`, `maxItems`, and every `minItems` greater than 1 (so `min_cm` loses its length 3). Measured with fuzz2.py, all `m1_pass=True, passes=True` on C2:
- `min_cm [-5,0,30]` (grammar minimum is 0).
- `rests_on` with 5 entries, duplicates included (maxItems 4).
- `intent` of 100,000 characters (maxLength 300).
- A part name of `"SEAT!! "×500` (pattern).
- 20 parts (maxItems 16).

These are caught by the existing checks: >32 primitives (`over_budget`), a bad top-level `name` (`over_budget`), out-of-range `part`/`rests_on` (`plan_ref`), wrong array lengths (`bad_shape`), and radius ≤0 (`out_of_range`). No crash results. The cost is that C2's ceiling is scored on a looser output space than the B arms it is compared with, and the module doc says the opposite.
- Fix: the owner or author decides. Either correct the docstring and record the divergence (header `decoding.schema_sent` plus a known-gap note), or validate the raw text against the untransformed schema in `serve.hosted_reply` and decide how a violation is classed. `check.py` is frozen, so this is a ruling, not a quick fold. Unverified.

**S4. `run.py::c2_host` reads the run file before `run_cell` repairs a torn tail.** On resume it calls `read_run(out)`, and `strict.read_jsonl` refuses a torn last line before `generate.repair_tail` runs inside `run_cell`. A kill mid-write, the case resume exists for, gives "refused: … not a JSON object" until someone hand-trims the file. Also, `["engine"]["date"]` is never validated by `_check_header`, so a header without it raises KeyError (a traceback).
- Proposed fix (unverified): call `generate.repair_tail(out)` before `c2_host`, and read the date through a checked accessor that raises `FileRefused`. I confirmed the refusal by reading the code, not by running it.

**S5. The cap is per ledger and comes from the CLI, not pinned to O109's "150 dollars for the whole C2 run".**
- `--spend-cap-usd 1000` is accepted. Nothing compares it with O109 or `instrument.yaml`, and `runset` does not check `decoding.spend_cap_usd`.
- Each probe writes its own ledger with a fresh full cap, so probes plus the test run can spend several times $150.
- The ledger records no cap or model, so the `Spend.open(ledger, 5.0, …)` resume in the test raises the cap freely. For the test file, `records.done` does catch a changed cap through the header's `decoding`. Probes have no such check.
- Proposed fix (unverified): put `c2_spend_cap_usd: 150` in `final_test`, refuse any other value before any read, and either share one ledger across probes and the test run or charge probes to a separate cap the owner named.

## NIT

- **N1. `serve.py::Spend.charge`, `hosted`: the meter can undercount.** `max_retries=6` with `timeout=900`: a timed-out attempt the server may already have billed is retried, and only the last reply is charged. A crash between `create` returning and the ledger write drops that call. `repair_tail` on a torn ledger line drops a billed call. Each is at most about $0.70 per event, inside a reservation that already over-estimates, but the docstring's "never counts less than the invoice" holds for prices only.
- **N2. `serve.py::hosted_reply`: stop reasons not in `_FINISH` stop the whole run** (HostedReplyRefused, exit 2). This covers `model_context_window_exceeded` and `pause_turn`, for example. A restart replays the same prompt and pays again each time until the cap ends it. A fail-closed stop is acceptable; say in the run's error message that resuming repeats the call.
- **N3. `run.py::_run_c2`: `--limit 0` or a negative value is accepted** (`chosen[:-1]`). Probe only.
- **N4. `message.model != model` is fine:** model IDs come back without a date suffix and no fallback is configured. With no fallback, a `refusal` comes back as finish "refusal", is recorded, and records accept any text finish.

## Checked and clean

- **API key:** never read or written by the code. Only the SDK reads it from the environment. It is absent from headers, the ledger, the probe file and the error messages.
- **Headers carry no private details:** provider, `"messages"`, the date, the SDK version and a machine label (default "unnamed"). The endpoint is not involved for C2. Refusal messages may print the pack path, on stderr only.
- **What leaves the machine:** the frozen pack's system text, examples, prompts and feedback, the transformed schema, effort and max_tokens, sent to Anthropic. The model and pack are pinned before any request (`frozen_pack`, `_check_final_test`), which matches what O109 accepted.
- **`instrument.py::_check_final_test`:** refuses non-hex64 and non-matching IDs.
- **`runset.py` `_pinned_pack` and the C2 model restriction:** correct as written.
