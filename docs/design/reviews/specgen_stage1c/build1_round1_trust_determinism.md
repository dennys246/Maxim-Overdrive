# Stage 1c build piece 1, round 1: Trust boundary, and Determinism and replay

Scope: `git diff --cached 9e63720` in the specgen1c-build worktree. I wrote nothing in the tree. All scratch work is under `/private/tmp/claude-501/s/905353619423/scratchpad/tb1c/`: the fuzz scripts, case scripts, and a planted copy of `spikes/` in `plant/`.

No blockers. Three SHOULD-FIX and three NIT findings follow.

## SHOULD-FIX

**S1. `spikes/specgen1c/parts.py::read_parts`: a part name with a trailing newline passes the name pattern and reaches the next prompt.**
- **Defect:** names are held to pack 4's pattern `^…$` by jsonschema. jsonschema applies `pattern` with `re.search`, and Python's `$` also matches just before a final `\n`.
- **Failure scenario, verified with `tb1c/cases.py`:**
  - `{"format":"parts-1","parts":[{"name":"seat\n",…,"on":["floor"]}]}` passes `check_list`.
  - `feedback.count_sentence` then produces `'parts_count: part 0 (seat\n) is listed with 1 primitives but has 0.'`.
  - `insert` writes `"name": "seat\n"` into the plan, and the view prints it.
  - A list can hold both `seat` and `seat\n`. `_duplicate_name` treats them as distinct, but they read identically in feedback and in the view.
- **Where it is reachable:** not in the local lane, because llama.cpp's compiled grammar can't emit the newline. It is reachable wherever the schema is checked on this side without a grammar: the hosted lane (brief §7, "the schema checked on this side") and any unconstrained run.
- **Bound:** brief §3's one exception is exceeded by a single character per name, not arbitrary text. Each sentence still holds only whole numbers and names.
- **Related, not this diff:** stage 1b's hosted r1 check has the same `$` behaviour for r1 plan names. Under T3 without T2, those names enter the view, so the view inherits it in a hosted lane.
- **Fix (verified):** after the schema check, hold every name and every non-floor `on` entry to `re.fullmatch` of the schema's own pattern, and refuse a miss as `parts_read`/`form`. In the planted copy, both newline cases became `parts_read form`, a good list still passed, and all 165 tests passed. Add both strings to the `parts_read` parametrize list.

**S2. `spikes/specgen1c/parts.py::insert`: re-serializing the reply erases evidence the hosted check needs, and the parse ignores the arm's read mode.**
- **Defect 1, repeated keys:** `insert` re-reads the reply with `protocol.parse_reply(…, "A3")`, which is plain `json.loads` (last key wins), then rebuilds it with `json.dumps`.
  - Verified: `{"format":"r1p",…,"primitives":[{"bad":1}],"primitives":[]}` comes back with one `primitives`.
  - `specgen1b.reply._repeats` was True on the raw text and False on the inserted text.
  - Scenario: a hosted r1p reply with a repeated key would count as a schema break under O110. Once it passes through `insert`, stage 1b's `read`/`breaks_schema` checks the cleaned text and counts it as a clean reply.
- **Defect 2, fenced replies:** `insert` always parses as A3. A fenced reply (`json` fence around an r1p object) is returned unchanged (verified). The docstring's "for step 1 to refuse with the same parser" is then false for a non-grammar read: under A0, step 1 accepts the fenced object and step 2 refuses it for its format, not its content.
- **Trigger:** no caller exists yet. This bites when the runner piece wires up the hosted lane.
- **Fix (unverified):** apply the r1p schema check and the repeated-key check to the raw reply before inserting, or insert into the object that stage 1b's `read` already parsed (with the arm's A0/A3 mode) instead of into text.

**S3. `spikes/specgen1c/records.py::check_sample` accepts call sequences the loop cannot produce, including two calls with one seed.**
- **Failure scenario, verified with `tb1c/rec.py`:** a sample whose calls are two `round` calls, both round 1 with seed 21003, with no list or geometry call and `scored: 0`, reads as "ok".
  - `seeds.py`'s promise that no two calls of one sample share a seed holds only for the schedule function, not for the file reader.
  - Example: a runner that resumes and repeats round 1 writes a file that reads clean. The calls-per-C1-candidate bar (`C_max`) and the scored object then rest on an impossible record.
- **Fix (unverified):** refuse a repeated (role, attempt, round), and refuse a round call or a scored round in a sample with no geometry call. Better still, require calls in schedule order (list attempts, geometry attempts, rounds 1 to k).

## NIT

**N1. `records.py::_check_key`:** the check `prompt["seen"] in (True, False, None)` compares with `==`, so `seen: 1`, `0` and `1.0` are accepted (verified: `seen=1` reads ok). Fix (unverified): `seen is None or type(seen) is bool`.

**N2. No Hypothesis property test on the trust boundary (B9).** `read_parts`/`check_list` is model-output parsing, and the standard asks for a property test that it never raises.
- I ran two scratch property tests:
  - `tb1c/fuzz.py`: 3,000 arbitrary JSON values, 2,000 arbitrary texts and 3,000 near-schema lists. Nothing raised; every result was a `PartsList` or a `Fault`.
  - `tb1c/fuzz2.py`: 20,000 structured lists. These reached every `parts_ref` cause (duplicate 14,502, on_unknown 2,196, floor_name 1,648, on_self 691, no_chain 7) and 956 passes. On every pass, names were unique, none was `floor`, there were at most 12, and every `plan_parts` entry's `rests_on` was valid with a chain to the floor.
- Neither reached `parts_budget`. A property test should add strategies that do, and count how far its examples get.

**N3. The hash-seed test covers one path only.**
- **The test is real.** In the planted copy I added `",".join(set(obj.names))` to `view.contacts`, and `test_the_view_is_one_text_under_two_hash_seeds` went red (`shelf,peg,legs,lamp,top` against `top,legs,lamp,peg,shelf`).
- **The gap:** it renders only the table object without a list (`listed=None`), so the T2 coverage path never runs in the two processes. That path has no set iteration today.
- **Records and seeds** have no two-process test. They also have no set or dict iteration into output: `pipeline` digests use core's c14n, and floats such as 0.7 digest fine. The brief §9 scorer test is still owed by a later piece.

## What I checked (and what held)

**Tests and coverage**
- 165 tests pass in about 4 s.
- With `--cov-branch`, every module in `spikes/specgen1c` is at 100%. The only partial branch is `tests/conftest.py` line 9, so the coverage claim holds.

**Parts reader rejection paths** (`test_a_reply_that_isnt_one_parts_list_of_the_form_is_parts_read`, `test_each_parts_ref_cause_in_the_briefs_order`, the budget tests)
- Covered: truncated input, empty input, non-JSON, a repeated key, NaN, an integer past 2**53, 1e999, 100k-deep nesting, a non-object, the wrong format, an empty list, 17 parts, an extra key, count 0/9/2.0/True, bad source, bad function, bad name, `on` lengths and an `on` given as a string, a missing key, every `parts_ref` cause and its order, both budget causes, and references checked before the budget.
- My own cases also held:
  - 5,000-digit integers, 10 MB names, and trailing garbage are all `form`.
  - Nesting of 500 to 20,000 levels in `on`, in an extra key or in `parts` is `form`, never a raise. `RecursionError` is caught.
  - A cycle is `no_chain`.
  - `floor` beside a part name is `on_unknown`.

**`insert` robustness:** nesting of 900 to 5,000 levels in `primitives` or an extra key never raised. A model-written `parts` never survives `insert` (tested).

**Feedback injection**
- `list_message` carries only the whole numbers in a `Fault`.
- History lines carry only `{round}`.
- `count_sentence` is the only sentence that carries a name.
- `read_sentences` refuses a sentence whose slots differ from its fixed set (tested).
- No model text other than part names reaches feedback; the trailing-newline case is S1.

**Determinism**
- No clock, RNG, `hash()` or environment read in the package.
- Sets appear only in membership checks and in `sorted(...)` (in `view.chains`). `dict.fromkeys` is keyed by integers in insertion order.
- `rounds` compares flags as frozensets by subset, so order never matters.
- `tests/test_determinism.py::…hidden_sources…` scans the new package through `spike_roots()` and passes.
- `ALLOWED_SPAWNS` names the one new spawn, which runs with an explicit environment.

**Seeds:** the schedule test enumerates every allowed input and asserts the seeds are pairwise distinct. `records.check_call` holds each call's seed to `call_seed`, and refuses bool, float, list and dict attempts and rounds (verified).

**Records reader** (verified): refuses a non-mapping key, prompt or pipeline; a step that isn't text; a bad digest; a mismatched pipeline digest; a bool as `scored`; and a float seed.
