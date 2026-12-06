# Step 6b delta round: Wire integrity lens

Diff read: `git diff 6e9d2d9 691af95` (the fold), in `<worktree>`, with the merge `fc4df8a` (origin/main into the
branch) checked for collisions. Statuses are mine, read from the tree (O25).

Counts: 0 BLOCKER, 1 SHOULD-FIX, 0 NIT new. Round-1 statuses: W1 fixed, W2 deferred, W3 open, W4 deferred, W5 fixed.

## Round-1 statuses

| Finding | Status | Read from the tree |
|---|---|---|
| W1 | fixed (the record); the notice is still a pre-push act | README's fold table records both digests. I recomputed `protocol.spike_tree()` on HEAD: `a84803eae38b…f85573`, which matches the README. The branch has no remote branch yet, so "told before the first push" can still happen. I can't verify the notice from the tree; the session that pushes owns it. |
| W2 | deferred | The trigger is named in the README: the first serializer of outcome params (6c's log, `intent_result`). The code is unchanged and nothing consumes the params today. |
| W3 | **open** | The length half is closed: `Budget.max_name_chars` is now `Whole(1, IDENTITY_KEY_CHARS)`, and `Budget(max_name_chars=65)` is refused. The joiner half is not closed: stage 1 still accepts names the record refuses. See DW1. |
| W4 | deferred | The README's open items now list both known gaps, `ip_and_licensing.md` lines 36 and 94, and `checklists.md`'s later sections. The owner is the next edit of each, or the third planning session. |
| W5 | fixed | `docs/plans/checklists.md:110` now reads "Done (6b): …". |

## Neighbours of each contract the fold touches, before and after

- **`grid._MAX_REGION_ID` → `grid.MAX_REGION_ID`.** I grepped `src/`, `tests/`, `scripts/`, `spikes/` and `client/`.
  - The readers are `grid.MaterialGrid.name_region` (lines 439–440), `imagination.judge` (lines 248–249, the new
    one), `tests/test_ownership.py::test_a_world_out_of_region_ids_refuses_another_region` (renamed in the fold) and
    `tests/test_imagination.py::test_a_full_region_table_…` (new).
  - Nothing else read the old private name, and nothing in `spikes/` reads either name.
  - Both code readers look the global up at call time through the module, so the tests' `monkeypatch` reaches both.
  - The two bounds agree. `name_region` refuses when `rid = len(regions) + 1 > MAX`, and `judge` refuses when
    `len(regions) >= MAX`, which is the same predicate.
  - `requests` yields exactly one `NameRegion` per judged object, and each record is its own Topology batch, so one
    check per record is enough.
  - The new refusal sits after the name clash and before the materials. It can't fire on a fresh grid, so `validate`'s
    corpus verdicts (the spec generator's) can't move.
- **`Budget.max_name_chars` capped at 64.**
  - Every `Budget(...)` in the tree is built at or below the cap: tests (`test_validation`, `test_imagination`,
    `test_constructors`, `test_extremes`), `spikes/specgen1b/tests/test_specgen1b_loop.py:263` (`Budget()`), and
    `spikes/specgen/{burn,score}.py` (`DEFAULT_BUDGET`).
  - No data file or loader builds a `Budget`.
  - `spikes/specgen1b`'s frozen files build none, and `check_frozen` passes inside its suite.
  - `client/tests/fixtures/wire/manifest.json`'s `max_name_chars` is the wire's `IDENTITY_KEY_CHARS`, a different
    contract, and it is unchanged.
- **`Imagine`'s exact-type check.**
  - The builders are `imagination.parse`, the tests and `test_lint_gates.py:192`.
  - `parse` builds through `scene.primitives_from_data` → `_primitive`, which constructs `Box` and `Cylinder`
    themselves, so no shipped spec trips the check.
  - No deserializer of `Imagine` exists yet (6c).
- **The applier ownership scan.**
  - `applier_outcome_writes` is used only by the two applier tests.
  - The new `Attribute` rule (`topology`/`damage`/`heat`) and `apply` in `OUTCOME_CALLS` find nothing in
    `applier.py`, which has no such attribute and no `.apply(` call. The test passes.
  - No other module is scanned by this function.
- **The merge (`fc4df8a`).**
  - origin/main brought in the lock move to pymaxim 1.3.5, with import-linter 2.17 and grimp 3.20. It deleted
    `tests/test_maxim_fixes_pending.py` and edited `CLAUDE.md`, `docs/roadmap.md` and `pyproject.toml`.
  - Of those, only `CLAUDE.md` and `docs/roadmap.md` overlap the branch's own files. The hunks are disjoint: the lock
    rule's guard line vs the imagine lines, and OD-I rows vs the 6b row. Both of the branch's edits survive (the 6b
    row's "Open:" sentence is present once).
  - The worktree's `.venv` matches the new lock: `check_lock: PASS (py3.12.txt, 0 difference(s))`.

## Runs (HEAD `fc4df8a`, `<worktree>/.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`)

- `pytest spikes/specgen1b/tests`: **452 passed** (180 s).
- `pytest` on `test_imagination`, `test_ownership`, `test_constructors`, `test_validation`, `test_lint_gates`,
  `test_extremes`, `test_act_validation`, `test_simulation` and `spikes/slice/tests`, in one run: **952 passed,
  1 skipped, 5 xfailed** (177 s). The slice suite is inside that run. I didn't count it separately, but nothing
  failed.
- `pytest` on `test_tooling_config`, `test_check_lock`, `test_input_allowlist`, `test_tick_digest`, `test_sem_compat`
  and `test_laws`: **229 passed**.
- `scripts/lint_standards.py`: PASS (0 findings). `ruff check src tests scripts`: clean. `mypy` on the four touched
  modules: clean.
- I did not run the full gate or the 0.05 m tier.
- The probe for DW1 is below. `git status` was clean after every run.

## Findings

### BLOCKER

None.

### SHOULD-FIX

**DW1. `imagination.py::parse` (stage 1, `REGION_NAME`) vs `intents.py::LogRecord.__post_init__`
(`checks.identity_key`): W3's mismatch survives for names holding a joiner, and the fold's corrected README claim and
its new `validate` docstring are both false.**

- The two rules differ.
  - `schema.Text.convert` (`REGION_NAME`) checks `value.translate(NAME_JOINERS).isprintable()`, so it admits U+200C
    (ZWNJ) and U+200D (ZWJ) wherever IDNA's CONTEXTJ allows them.
  - `checks.identity_key` checks the raw `value.isprintable()`, and Python counts both joiners as non-printable.
- So a correctly written Persian, Devanagari or Sinhala name passes stage 1 and is refused at the record. Probe on HEAD
  (`parse(..., Budget())`, then `LogRecord(kind="imagine", target=a.name, params=a)`):
  - `'می‌خواهم'`: parse ok, record `Refused(bad_identity_key)`.
  - `'क्‍ष'`: parse ok, record `Refused(bad_identity_key)`.
  - `'ක්‍ර'`: parse ok, record `Refused(bad_identity_key)`.
- Failure scenario 1, the same as W3's but at the default budget, with no host misconfiguration needed:
  - An LLM names its object with a ZWNJ.
  - Stage 1 returns an `Imagine`, and building the record raises `Refused` (not `SpecRejected`) outside any outcome.
  - A host that wraps stage 1 in `except SpecRejected` crashes or drops the intent instead of replying with a refusal.
  - `SpecRejected` subclasses `Refused`, so only a host that catches `Refused` is safe.
- Failure scenario 2, the spec generator:
  - The fold's new `validate` docstring says that "at the default budget … the verdict is the one a record gets".
  - For these names `validate` returns a mass, and the record is refused. A stage 1b or later scorer reading `validate`
    counts the object accepted when the world can't log it.
- The README is also wrong. Its corrected narrowing note (line 45–47: "the real narrowing was names of 65 to 128
  characters") misses this second narrowing, and the fold table marks W3 as closed by the cap alone.
- Fix (unverified): make stage 1 hold the name to the record's rule, so it refuses with `SpecRejected` and its code.
  - One way: `parse` also runs `checks.identity_key(name, "name")` and re-raises as `SpecRejected`. `judge` should do
    the same, for a hand-built `Imagine`.
  - The other way: `identity_key` admits the joiners as `Text` does. That changes a contract other keys (NPC,
    stream) depend on, so it is the owner's call.
  - Either way, add a test with one joiner name through `imagine`/`act`, and correct the README's note.
- Severity: SHOULD-FIX, not BLOCKER. No shipped path builds an imagine record yet (only `tests/_sim`), and the
  outcome is a raised refusal, not a corrupted world.

### NIT

None new.

## Notes (not findings)

- The branch's upstream is `origin/main`, and `push.default` is unset, so it is `simple`. A bare `git push` therefore
  refuses, because the branch names differ, and it can't reach `main`. When it pushes, set the upstream to
  `origin/phase1/imagine-intent`.
- A bare `ruff check .` in the worktree reports findings in `docs/design/research/states_of_matter/probes/` and
  `spikes/physics/`. Neither is touched by this branch or the merge, and the gate's `ruff check src tests scripts` is
  clean.
