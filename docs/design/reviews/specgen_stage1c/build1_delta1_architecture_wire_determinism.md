# Stage 1c build piece 1, delta 1: Architecture, Wire and Determinism

**Summary:** no BLOCKER and no SHOULD-FIX. Every round 1 Architecture/Wire finding and every Determinism item is fixed, deferred with a trigger, or rejected for a sound reason. The fold adds five NITs; the one that matters is N-D1, where a docstring claims "never a traceback" and a probe shows one.

Nothing in the worktree was written, staged or committed. All experiments ran in `/private/tmp/claude-501/s/905353619423/scratchpad/delta1c_awd/`:
- `tree/`: a plain copy of the worktree.
- `mut/`: a copy for mutations.
- `clone/`: a `--shared` clone at 9e63720 with the worktree's staged diff applied, for the tests that need git.
- `probes/`: the probe scripts.

## Status of round 1 findings (reviewer-set)

| Report | Id | Status | Reason |
|---|---|---|---|
| Arch | SF-1 (a hosted `r1p` repeat passes M1) | **fixed** | `insert(content, listed, *, grammar: bool)`: `grammar` is keyword-only and required, so leaving it out is a `TypeError`. Every caller passes it (grep). Under a grammar, a repeat is passed through unchanged and step 1's hosted repeat check refuses it (`test_a_repeated_key_in_an_r1p_reply_reaches_step_1s_repeat_refusal`, which includes my `material` case). |
| Arch | SF-2 (four `noqa: SLF001`) | **fixed** | `read_parts` now uses `simcore.protocol.strict_json.decode`; no noqa and no `specgen1b.strict` private import remain. Probed whitespace, CRLF, a trailing newline and pretty-printing: all pass as before. The only new refusal is in N-D2. |
| Arch | SF-3 (identity field forms) | **fixed** | `pack` and `prompt_set` must fullmatch `[0-9a-f]{64}`. That matches `Pack.sha256` (`hashlib…hexdigest()`) and `freeze._HEX64`'s lowercase 64-hex. `engine` must be a `sha256/c14n-1:` digest. Plan §3 item 16 states this; rows cover a short value, a c14n value, uppercase, a trailing newline, a pack name and an engine name. |
| Arch | N1 (maxItems unchecked) | **fixed** for the copies. `PACK_4` hard-coded is **deferred**, trigger step 3 (pack 5). I accept the deferral, but see N-D4. |
| Arch | N2 (malformed own files crash) | **fixed** for the shapes covered. A residual hole is N-D1. |
| Arch | N3 (`Standing.c1_candidate` copy) | **fixed** for this piece: the copy is gone, and the property uses `Outcome.c1_candidate` via `replace(...)`. `degenerate=bool(m2_flags)` matches `outcomes._degenerate` (`any(s.degenerate.values())`). Building `Standing` from a revision's `Outcome` is **deferred**, trigger step 4, which has no round code yet. I accept that, but the trigger lives only in the fold table and a docstring (N-D4). |
| Arch | N4 (`ROUNDS` owned by seeds) | **fixed** | `rounds.py` owns it and uses it (lines 81, 93); `seeds` imports `specgen1c.rounds`, and `rounds` imports nothing in the package. The direction is clean and there is no cycle. |
| Arch | N5 (`MAX_CELLS` vs Budget) | **fixed (by a test; the rejection of derivation is upheld)** | The brief fixes 30 × 30, so a test that ties Budget to the cap is the right guard, rather than deriving the cap. I checked that `test_every_object_m1_can_pass_fits_the_grids` and the existing `test_an_object_wider_than_30_cells_is_refused` (which renders 3,000,000 µm → 30 cells) together hold the boundary. Mutating `>` to `>=` in `_cells` turns the existing test red. Imagination's `+1e-9 m` slack is under 1 µm, so it can't reach a 31st cell. |
| Arch | N6 (`measure` re-implements footprint and z overlap) | **rejected** | This is display-only; contact stays with `solids`, as the docstring says. My round 1 note was not a defect. |
| Arch | N7 (redundant `_count` check) | **fixed** | `_whole` is now a `TypeGuard[int]`. |
| Arch | N8 (unused SLF001 waiver) | **fixed** | ruff is clean. Plan §2 is now stale (N-D5). |
| Arch | N9 (ALLOWED_SPAWNS comment) | **fixed** | |
| Det | S3 (two calls with one seed) | **fixed** | `_check_schedule`; ten rows. |
| Det | N1 (`seen: 1` accepted) | **fixed** | |
| Det | N3 (the hash-seed test misses T2) | **fixed** | The probe now also renders the stool under T2. I planted `",".join(set(obj.names))` in `coverage`'s listed branch and the test went red. That red may come partly from the in-process `STOOL_VIEW` comparison, but it fails either way. |
| Det | records and seeds have no two-process test | **deferred**, trigger step 5 (the scorer test under two `PYTHONHASHSEED`s in plan step 5's exit test) | Recorded in the plan. |

## Answers to the specific questions

- **`grammar` on `insert`:** keyword-only and required. It is a separate argument from `check_attempt`'s `grammar` (see N-D3).
- **Role order and contiguity:** list, then geometry, then rounds. Attempts start at 0 and rounds at 1, with none skipped, and a round only after a geometry call. This matches brief §4: the list comes before any geometry, a failed list means no geometry, and a geometry call retries. It matches §5: rounds run after the scored geometry, are never retried, and there are at most 3. It matches §7's seed table: round k is `20000 + 1000k + s` with k from 1 to 3, as `call_seed` holds it. Plan §3 item 16 now states it, and the docstring and plan steps 3 and 4 agree. The order rule is new contract, not in the brief, so a runner that writes calls sorted by seed would be refused. The plan now owns that rule, which is correct.
- **Hash forms:** 64-hex is stated in plan §3 item 16 (the owner), with the code's `SHA256_HEX`, and is consistent with `freeze.py` and `Pack.sha256`. c14n is owned by `simcore.core.digest`. There is no contradiction; the docstring restating the plan is normal for this repo.
- **Chain tie rule:** `_levels` is a multi-source BFS, so each level is a unique distance. The walk steps to the `min` index among the neighbours one level closer. `_adjacent` is symmetric, so that `min` is never empty. The result is the lexicographically smallest shortest chain, independent of iteration order, and matches item 11 ("shortest path … ties to the lowest index").
- **Plan:** 2,106 words (`wc -w`), under 2,500. One owner per contract still holds.

## New findings

### BLOCKER
None.

### SHOULD-FIX
None.

### NIT

**N-D1. `spikes/specgen1c/feedback.py::_held` (and `read_sentences`' docstring "never a traceback"): a sentence with an unbalanced brace raises a bare `ValueError`.**
- Scenario (`probes/p4.py`): appending `" {"` to `closing_list` gives `builtins ValueError Single '{' encountered in format string`, not a `FileRefused`.
- Fix (verified in `mut/`): in `_held`, compute `_fields(text)` inside `try/except ValueError` and raise `FileRefused(f"{what}: {key}'s sentence isn't a format string ({exc})")`. The probe then gives a `FileRefused`, and the 207 stage 1c tests pass. Add the row to the sentences parametrize list.

**N-D2. `parts.py::MAX_LIST_BYTES` and plan §3 item 17: the 1 MiB cap is a refusal stage 1b's hooks don't make, and item 17 says the extras are "all … `parts-1`'s schema refuses anyway".**
- Scenario (`probes/p3.py`): a valid stool list padded with 1.1 MB of whitespace loads under `json.loads` and passes the schema, but `read_parts` returns `parts_read/form`. It is unreachable in practice, since the token cap truncates first. The plan's claim is still inaccurate.
- Fix (unverified): name the byte cap in item 17 as the one extra refusal the schema doesn't make, and why it is harmless (truncation comes first).

**N-D3. `parts.py::insert(grammar=…)` duplicates `check_attempt(grammar=…)`.**
- Step 3's T2 loop must pass one `constrained` value to both. If it passes `grammar=False` to `insert` and `True` to `check_attempt`, a fenced reply is inserted under A0 and then refused under A3. That gives a wrong class but stays safe.
- The docstring's "where step 1 refuses one" is also loose. Step 1 refuses a repeat only when a hosted `schema` is given. Under a local grammar (no schema), a repeated-key `r1p` passed through unchanged becomes `plan_form`, where stage 1b would read it last-wins. The grammar can't emit one, so this is harmless.
- Fix (unverified): in plan step 3, say that insert's `grammar` is the call's `constrained`, from one variable. Reword the docstring to "a hosted whole-reply object".

**N-D4. The two deferrals (`PACK_4` until step 3; `Standing` from stage 1b's `Outcome` at step 4) are recorded only in the fold table and docstrings.**
- Neither appears in plan step 3's or step 4's checklist. The step 3 author edits pack 5's r1 schema, `read_formats` keeps checking pack 4, and the copies drift silently.
- Fix (unverified): one clause each in plan steps 3 and 4. That fits the word budget (about 30 words).

**N-D5. `records.py::SCHEDULE` versus `seeds.py::ROLES`: the same three roles in two tuples in different orders.**
- A role added to `ROLES` but not `SCHEDULE` makes `SCHEDULE.index(role)` raise `ValueError`, a traceback instead of a `FileRefused`.
- Fix (unverified): own the order once, for example `seeds.SCHEDULE`, with `ROLES` derived from it.
- Also: plan §2 still says the ruff ignores are "as stage 1b's", which N8 made untrue.

## What I checked and ran

- Read the fold-only patch in full. Read the round 1 reports, the fold table, brief §4–§9 and plan §1–§3, then the current code: `parts.insert`, `_whole_names`, `read_formats`, `records._check_schedule`, `_check_scored`, `_check_pipeline`, `view._levels` and `chains`, `grids._cells`, `seeds`, `rounds`, `feedback`. Stage 1b's `reply.read` and `breaks_schema`, `loop.run_sample` (`constrained`), `freeze._HEX64`, `Pack.sha256` and `outcomes.Outcome`, plus imagination's extent check.
- Probes:
  - Nesting at depths 100–5,000 in an extra key, `r1p` and `r1`, both grammar modes, through `insert` and then `checked`: all `refused`, none raised.
  - Whitespace and size cases for `read_parts`.
  - The feedback brace case.
  - Mutations: `_cells` `>=` (red), the set order planted in T2 coverage (red), and the N-D1 fix (green).
- **ruff** (in the worktree, `--no-cache`): `.venv/bin/ruff check --no-cache src tests scripts spikes/specgen1b spikes/specgen1c` gives `All checks passed!`. `ruff format --check spikes/specgen1c` gives `18 files already formatted`.
- **Tests**, in the git-backed scratch clone with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`:
  - `pytest spikes/specgen1c spikes/specgen1b tests/test_isolation.py tests/test_tooling_config.py -q` gives `772 passed in 130.66s (0:02:10)`, matching the author's count.
  - `pytest spikes/specgen1c/tests -q` gives `207 passed in 6.37s`.
  - The plain copy without `.git` showed 5 failures, all tests that need git or the frozen tree. The clone run supersedes it.
- **mypy --strict** (`-p specgen1c` plus `_support1c` and the six test modules): `Found 1 error in 1 file (checked 26 source files)`. The one error is stage 1b's existing missing `types-jsonschema` stub in `spikes/specgen1b/reply.py:23`.
- Plan word count: 2,106.
