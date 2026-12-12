# Stage 1c build piece 1, round 1: Architecture and Wire integrity

Scope: `git diff --cached 9e63720` (23 files), read against stage1c_brief.md §3–§5, §7, §9, the plan, and stage 1b's `strict`, `reply`, `faults`, `solids`, `outcomes`, `records`, `freeze` and `loop`. Only the scratch dir was written.

## SHOULD-FIX

**SF-1. `spikes/specgen1c/parts.py::insert`: a hosted `r1p` reply with a repeated key passes steps 1–5. Stage 1b refuses the same reply.**
The defect: `insert` parses with stage 1's loose `protocol.parse_reply`, where a repeated key resolves last-wins, then re-serializes with `json.dumps`. Step 1's `breaks_schema(..., grammar=True)` therefore never sees the original text, and its `_repeats` check (O110; `test_c2_is_held_to_json_integers_and_unrepeated_keys_as_r1s_grammar_holds_b2`) can't fire. The list read, by contrast, is strict. So one sample reads two JSON dialects.
What I ran: arm C2 with its full schema and `grammar=True`, using a 40 cm wood box.
- An r1 reply whose primitive holds `"material": "steel", "material": "wood"` → `parse_failure`.
- The same text as `r1p` → `insert` → `check_attempt` → `accepted`, `m1_pass=True`.

Failure scenario: in the final test's hosted lane under T2, a hosted geometry reply that stage 1b counts as a schema break becomes an M1 pass, a C1 candidate and a labelled object. This contradicts brief §7: the schema is checked on this side, and a break counts as a call. The local lane can't hit this, because the grammar can't emit a repeat. That is why this is SHOULD-FIX rather than BLOCKER. Trigger at the latest: step 3, which wires `insert`.
Fix (unverified): parse in `insert` with the same strict parser `read_parts` uses (see SF-2). On a refusal, return `content` unchanged, so step 1 refuses it with its own class.

**SF-2. `spikes/specgen1c/parts.py::_strict_object`: four `noqa: SLF001` reaches into stage 1b's private hooks, when the repo already has a public owner of this rule.**
Plan §3 item 17 offers only two options: the private hooks or a copy. It misses a third. `simcore.protocol.strict_json.decode` is "the wire's one JSON parser" (CLAUDE.md layout), and it is the rule stage 1b's `read_jsonl` says it follows. It is public, it is in `src`, and spikes already import `simcore`. Waiving SLF001 in non-test code to reach a frozen module's privates is a band-aid. The pyproject comment states that src and scripts never reach private names.
`decode` refuses more than stage 1b's hooks do: depth past 32, lone surrogates and U+0000. Every `parts-1` string is held by a pattern, enum or const, so the verdicts are identical.
Verified:
- I ran 10 inputs through both parsers: NaN, 2**53, 2**53−1, a repeated key, 1e400, deep nesting, a lone surrogate, NUL and a plain object. Every input `_strict_object` refuses, `decode` also refuses. Where only `decode` refuses (deep nesting, a lone surrogate, NUL), the `parts-1` schema would refuse anyway.
- In a scratch copy I swapped `_strict_object` for `decode(content, max_bytes=1<<20)`, re-raising `Refused` as `ValueError`. All 165 stage 1c tests passed.
Using it for `insert` too (SF-1) gives one dialect per sample.

**SF-3. `spikes/specgen1c/records.py::check_header` / `_check_key`: the run key's identity fields have a form the brief doesn't state, and one of them disagrees with the only existing producer.**
- `prompt_set` must be a `sha256/c14n-1:` digest (`check_digest`). The brief says "the set's hash is in the frozen instrument" (§7). Stage 1b's frozen instrument records that hash as a bare 64-hex SHA-256 of the file's bytes (`freeze.py::write`, `--prompts-test-sha256`, `_HEX64`). If stage 1c's freeze follows stage 1b, the runner must either rehash in another scheme, which breaks the key-to-instrument match, or be refused.
- `pipeline`'s `pack` and `engine` are free text. If a runner writes a pack name (`pack_05`), an edited pack keeps the same pipeline digest, so two pipelines share one key and records merge across them. Stage 1b identifies packs by content hash (`outcomes.packs_by_hash`).
- Plan §3 item 16 lists the record's choices but not these.

Fix (unverified): state each field's form in plan §3 (a content hash, and which scheme), and hold `pack` and `engine` to it in `check_header`. Make `prompt_set` the scheme the instrument records, or record the c14n form in the instrument.

## NIT

- **N1. `parts.py::read_formats`** checks only two of the copied values (the name pattern and the function enum). `parts.maxItems: 16` (the yaml comment calls it "r1's own") and `on.maxItems: 4` are also copies of pack 4's `r1_h3` (`parts.maxItems` 16, `rests_on.maxItems` 4), and nothing holds them. Scenario: if either drifts above r1's limit, a list that passes `parts-1` is inserted as an r1 that breaks r1's schema, so a valid list becomes a geometry fault. Fix (unverified): compare both in `read_formats`. Also note `PACK_4` is hard-coded, while step 3 moves T2 to pack 5.
- **N2. `parts.py::read_formats`, `feedback.py::read_sentences`**: a malformed own file crashes with a non-`FileRefused` exception. Verified:
  - `parts_read: x` gives `AttributeError`.
  - Renaming `on` gives `KeyError`.
  - `parts_1: []` gives `TypeError`.

  Stage 1b's convention is a `FileRefused` naming the file. These are committed files, so the impact is low.
- **N3. `rounds.py::Standing.c1_candidate`** restates stage 1b's C1-candidate rule (`outcomes.Outcome.c1_candidate`: M1, not degenerate, no step 5 fault). Only the test uses it: the property "the loop never lowers a C1 candidate" (`test_specgen1c_rounds.py:120`). So the brief's guarantee is proven against a copy. Stage 1b is frozen, so drift is unlikely, but step 4 should derive standing from stage 1b's `Outcome` and test against that.
- **N4. `rounds.py` imports `ROUNDS` from `seeds.py`.** The loop's length is owned by the seed schedule. It belongs to `rounds.py`, with `seeds.py` importing it, since the schedule depends on the loop and not the other way round.
- **N5. `grids.py::MAX_CELLS` / `_cells`** relies silently on `imagination.Budget.max_extent_m = 3.0` (30 cells × 10 cm). The error text says "not an object M1 passed", but nothing ties the two numbers. If Budget's extent rises, `render` raises on an M1-passing object partway through a round. Fix (unverified): derive the check from `DEFAULT_BUDGET.max_extent_m`, as `parts.MAX_PRIMITIVES` does for the primitive limit.
- **N6. `measure.py::footprint`, `_z_overlap`** re-implement `solids._footprint` and `solids._z_overlap`. This is acceptable for display-only code, and the module docstring keeps the contact decision with `solids`. Noted so a later reader doesn't take them for a second contact rule.
- **N7. `records.py::_count`**: `_whole(v) and isinstance(v, int)` is redundant. `_whole`, `_count` and `_text_or_none` are copies of stage 1b's privates (small, acceptable).
- **N8. `pyproject.toml`**: the new `"spikes/specgen1c/tests/**" = ["PLR0915", "SLF001"]` waives SLF001 for tests that reach no private name (grep found none). It is harmless parity with 1b, but it is a waiver nothing uses.
- **N9. `tests/test_isolation.py` ALLOWED_SPAWNS comment** says "PATH, HOME and PYTHONPATH only". The env also sets PYTHONHASHSEED. The comment is slightly inaccurate.

## Contract table (formats and calls this piece adds or newly reads)

| Contract | Producer | Consumers now / next | Held by |
|---|---|---|---|
| `parts-1` (formats.yaml v1) | the model (step 3, under a grammar) | `parts.read_parts` / step 3's `listcall` | schema + strict parse; pattern and enum checked against pack 4 and the instrument (N1 for the rest) |
| `r1p` | the model (pack 5, step 3) | `parts.insert` → stage 1b's steps 1–5 unchanged | `_R1P_KEYS`, `R1_KEY_ORDER`; SF-1 for hosted |
| `view-1` / `view-1a` | `view.render` | step 4's round message | `STOOL_VIEW` golden in tests; two-hash-seed spawn test; no version in the instrument yet (step 6, per brief §9) |
| feedback sentences v1 | feedback.yaml | `list_message`, `count_sentence`, `history_line` / steps 3–4 | slot sets checked at read |
| `specgen1c-run` v1 | runner (step 5) | `records.read_run` / scorer | keys, version, seed = schedule's; SF-3 |
| seed schedule | `seeds.call_seed` (geometry through `protocol.retry_seed`) | records reader; runner | exhaustive disjointness test |
| Fault steps 0 and 6 | `parts._fault`, `listcheck` | stage 1c sentences only; stage 1b's `feedback.message` never sees them (plan step 3) | plan §3 item 8 |
| testpaths, ruff ignores, prepush ruff args, ALLOWED_SPAWNS | this diff | gate; `test_tooling_config`, `test_isolation`, `_testroots.spike_roots` scans | `test_the_gate_lints_and_formats_every_path_it_tests` cross-checks prepush's ruff args against `spike_roots()`, so the two can't drift |

## What I checked (and what held)

- **Tests and lint:**
  - `pytest spikes/specgen1c/tests`: 165 passed, matching the claim.
  - Stage 1b and 1c tests together: 617 passed (no conftest or support-module collision).
  - `tests/test_isolation.py` and `tests/test_tooling_config.py`: 113 passed.
  - ruff check and format are clean.
  - `mypy --strict` on the package is clean once the test directory is on MYPYPATH. The one remaining error is stage 1b's pre-existing missing jsonschema stubs.
  - Branch coverage of the package is 100%. The only partial branch is in `conftest.py`.
- **Reuse:**
  - No second owner of contact, base or chain: `view` uses `solids.touches`, `overlaps`, `joined` and `base_of`.
  - The budget is read from `DEFAULT_BUDGET`.
  - Retry seeds come from `protocol.retry_seed`.
  - The function list comes from `load_instrument`.
  - The name pattern is checked against pack 4.
  - `listcheck.passes` reuses `loop.passes`.
  - Stage 1b and stage 1 files are not edited by the diff.
- **Layer:** everything stays in `spikes/specgen1c/`. Nothing in `src/` imports it. Only `simcore.core` digest and refusals are imported from src.
- **Sizes:** no function is near 40 code lines. Modules are at most 231 lines and each has one job. `parts.py` holds the schema file, the reader, the reference and budget rules and the insertion, all for the one `parts-1` contract. That is acceptable.
- **Determinism:** the spawn test passes an explicit env and works in `tmp_path`. No set or dict order reaches the text (`chains` sorts).
- **Grid size:** pack 4's cylinder centres at 0 with radius up to 150 could reach 45 cells. M1's 3 m extent limit prevents that, which is why N5 is a NIT and not a defect.
- **Plan word count:** 1,991, under the 2,500 budget.
