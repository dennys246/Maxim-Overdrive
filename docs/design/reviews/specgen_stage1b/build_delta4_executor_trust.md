# Stage 1b build, delta round 4: Executor and Trust boundary

**Diff reviewed:** 59d2dae..70c8143 (the fold of delta round 3). I read the charter and CLAUDE.md first. The worktree was never written to (`git status` is clean), nothing under `_durable` was opened, and nothing used the network.

**Correction to the brief, first: I did not run the whole package suite.** I queued it through `box_quiet.py wait --kind suite`. After 31 minutes it had still not started. The waiter reported "0/2 running, a suite fits now: True", but the queue head had been waiting 10,216 s, so the waiter looks stalled. I cancelled only my own queued waiter (pids 18897 and 18898) and ran the three test files this fold touches instead (runs, scorer, labelpage) on a clean copy of 70c8143: **174 passed** (168 s). The other eight test modules (checks, fuzz, loop, probe, solids, …) were not run at 70c8143, but the fold changed none of the code they test. Someone should look at the stalled box waiter.

## Statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| TF1 | fixed | `prompts.read_test_prompts` turns an `OSError` from `read_bytes` into a `FileRefused` naming the file. The test covers a missing path and a directory. Both mutations are red: removing the `try`, and narrowing it to `FileNotFoundError` (the directory row catches that). `scorer.main` and `run.main` both catch `FileRefused`. |
| TF2 | fixed | `prompts.tuning_pool()` is now outside the `try`. Only `run_ids`/`slice_ids` sit inside it, and the `ValueError`s they raise really are the header's fault (its `what` or `iteration`). Moving the pool back inside the `try` stays **green** (141 passed). That is an equivalent mutation for every existing test, as the author's account says: the change is structural and has no guard. Not a defect. |
| TF3 / N1 | fixed (one test gap, NIT D4-1) | `read_jsonl` uses `parse_int=_integer` (magnitude below 2**53) and `parse_float=_real` (finite). This matches the wire's `JSON_INT_MAX = 2**53 - 1` and its `_real`. The docstring now says what it does and doesn't do. The 401-digit `wall_s` that crashed `_check_attempt` is refused at the reader. Red when deleted: dropping `parse_int`, `>=` relaxed to `>`, dropping `parse_float`, dropping `_real`'s `isfinite`, and widening the reader's bound to 10**500 (the scorer's key-weight row catches that). Green: dropping `abs()` (D4-1). Boundary probe: ±(2**53−1) accepted, ±2**53 refused, nested 2**53 refused, 1e-400 read as 0.0, 1.797e308 accepted, ±1e999 refused, a 4,301-digit integer refused by Python's digit limit. The refusals are `FileRefused` naming the line, with no traceback. |
| N2 | fixed | The row `{**BOX, "min": [-(2**53), 0, 0]}` now decides the outcome on its own. Mutating `_number`'s `abs(v) < 2**53` to `<=` is red. The test calls `_prims_ok` directly, so it really exercises `_number` and not the reader. |
| TF4 | fixed | `freeze.read_manifest` turns `OSError` and `UnicodeDecodeError` into `FreezeRefused`. Removing the `try` is red, and so is narrowing it to `OSError` alone. A manifest that is a directory now gets the same refusal; it is untested, but it is the same `except`. |

## Can the new number limits refuse anything a shipped writer produces?

**No.** I traced every writer whose output goes back through `read_jsonl`:
- **Run files** (`runcell.run_cell` → `records.sample_record`).
  - The model's output is only ever stored as a string (`raw`), never as parsed numbers. So a model that emits `1e999` or a 30-digit integer can't make its own run file unreadable.
  - Seeds come from `protocol.retry_seed`: 100·k + seed, at most 3xx.
  - Token counts come from llama.cpp `usage`. `wall_s` is a rounded monotonic difference.
  - `mass_kg` is `place`'s mass, and is finite and bounded by the scene domain. `faults[].indices` are part and primitive indices. `diagnostics` holds an int and a flag.
  - The header's `decoding`, `scene`, `offsets_m` and `provenance` values are small constants or strings. The only large number in `instrument.yaml` is `coordinate_limit_um` (1e8), and it isn't written to a header.
- **Key files** (`labelsets.write_set`): `weight` is `len(pool)/len(picked)` or `1/p` (4.0), a small float. `seed` is the instrument's 0.
- **Item files** (`labelsets.page_prims`): metre coordinates from an M1-passing spec, bounded by the scene.
- **Labels files** (the page's JS) hold no numbers.
- **The probe** writes `evidence/probe_grammar_S.json`, which `read_jsonl` never reads. No committed `.jsonl` holds a 16+ digit integer, `Infinity` or a 3-digit exponent.
- Underflow (`1e-400` → 0.0) is accepted, which is correct.

## New findings

No BLOCKER. No SHOULD-FIX.

**NIT D4-1. `spikes/specgen1b/strict.py::_integer`: the negative half of the bound is untested.**
- Mutating `abs(value) >= 2**53` to `value >= 2**53` stays **green**: all 174 tests in runs, scorer and labelpage pass. Every new reader row is a positive literal.
- Failure scenario: a refactor drops the `abs`. A run file with `"wall_s": -999…9` (401 digits) then gets past the reader, and `records._check_attempt`'s `math.isfinite(wall)` raises `OverflowError`. I confirmed that this call raises for -10**400. So the N1 crash comes back for negative literals and no test notices.
- Fix (unverified): add a reader row with a negative literal, for example `b'{"a": -9007199254740992}\n'` matching "past 2", next to the positive one in `test_specgen1b_runs.py`.

**NIT D4-2. `spikes/specgen1b/strict.py::_integer` message: "an integer of N digits" counts the minus sign.**
- Measured: `-9007199254740992` is reported as "17 digits", although it has 16.
- Failure scenario: the operator gets a misleading count on stderr. Nothing more.
- The wire says "characters" here. Cosmetic only; it changes no verdict.

**Observation, not counted as a finding.** The fold removed `labels._key_row`'s own 2**53 bound and leaves the reader as "its one owner". `labelpage._number` keeps the same bound, which files can no longer reach. It is still the only guard for direct callers, and the N2 and TE3 rows test it that way. That is defensible, but the two readers now treat the same redundant guard differently. `_key_row` without its bound depends entirely on `read_jsonl`: if the reader were ever relaxed, a weight of 10**400 would be accepted silently rather than crash. I've raised it only so the owner knows; I am not proposing a change.

## Mutation tally and counts

- **Mutations:** 12, of which 10 red and 2 green.
  - Red: TF1-try, TF1-notfound-only, TF4-try, TF4-oserror-only, N1-no-parse_int, N1-int-bound-gt, N1-no-parse_float, N1-real-no-isfinite, N2-page-bound-le, TE3-key-weight-unbounded-reader.
  - Green: N1-int-no-abs (reported as D4-1) and TF2-pool-in-try (equivalent and structural, as the author says).
  - The `mut/` copy's `git status` was clean after the run.
- **Probes:** 11 `read_jsonl` boundary cases. All refusals were `FileRefused` and none crashed.
- **Tests:** 174 passed in the three touched files at 70c8143. The whole package suite was not run (the box waiter stalled; see the top of this report).
- **Findings:** 0 BLOCKER, 0 SHOULD-FIX, 2 NIT (D4-1, D4-2).
- **Statuses:** TF1, TF2, TF3/N1, N2 and TF4 are all fixed. None are open, deferred or rejected.

Evidence is under `<scratchpad>/review/delta4/`: `tools/mutate.py`, `mut.log`, `tools/probe.py`, `full.log` (the waiter never started the suite), and the copies `full/` and `mut/`. This is the scratchpad, so move anything worth keeping into the branch.
