# Merge resolution review: Determinism and replay lens

Scope: how phase1/agents-log resolved its merge of origin/main ce45044b. Export:
`<scratchpad>/merge_review/det`. Import proof: `simcore.__file__` resolved to `det/src/simcore/__init__.py`.

**Verdict: one BLOCKER, and it is a lint and type failure, not a determinism defect.** It turns the gate red. The
resolution keeps validate-before-mutate. A restored run with fuel and a bound body steps bit for bit like the live
run. Replay refuses what it should.

## Findings

### MD-1 BLOCKER: `src/simcore/core/simulation.py::_edits_cells`, `::_lifecycle` (dead duplicates that break the gate)

The branch moved both helpers to `simcore.core.batch` (`edits_cells`, `lifecycle`) and dropped the
`simcore.core.lines` import. The resolution kept main's copies anyway, at the ends of `simulation.py:461-467`.
Nothing calls them. `_lifecycle` names `AgentReady | AgentFailed`, which are no longer imported:

- `ruff check`: `F821 Undefined name AgentReady` / `AgentFailed` at `simulation.py:467`
- `mypy`: `simulation.py:467: error: Name "AgentReady" is not defined [name-defined]` (x2)

**Failure scenario.** `scripts/prepush.sh` fails at lint and at types, so the merge can't get its PASS line. There is a
second, quieter cost. `tests/test_bodies_guards.py::test_a_lifecycle_line_s_actor_and_reason_reach_its_tick_s_digest`
says its plant is "`simulation._lifecycle` returns None". That docstring was already stale on the branch before the
merge. Planting there now hits a dead function, so the test stays green and a reviewer would wrongly conclude member 5
is unguarded.

**Fix (verified).** Delete `_edits_cells` and `_lifecycle` from `simulation.py`, and narrow the import to
`from simcore.core.intents import Record`, since `LogRecord` is then unused. After the fix:

- ruff check: all checks passed
- ruff format --check: already formatted
- mypy: no issues
- `test_bodies_guards.py`, `test_checkpoint.py`, `test_tick_digest.py` and my probes: 114 passed

I then restored the export. Optional NIT in the same fold: re-point that docstring to `batch.lifecycle`. That is the
live site. Planting `return None` there turns both parametrised cases red (verified).

No other findings reach SHOULD-FIX.

### MD-2 NIT: `tests/fixtures/replay/v2/alley.log` (exact replay is checked on Linux only)

The merge took main's `v2/alley.log`, which is raw-4 with scene v3. The branch's
`test_v2s_golden_replays_through_its_joins_where_its_bits_match` now replays main's recording under the branch's code.
On this Mac it passed, but its `exact` assertion runs only where `BIT_ENTRIES` match, which means Linux.

**Failure scenario.** If the branch moved any digest bits, this golden would split on CI. A local run can't show that.

**Fix (unverified, by design).** When the owner-approved Docker re-record of `v3/alley.log` runs, also run
`tests/test_replay.py` whole in that image. That confirms the v2 golden is still exact under the merged code.

## Answers to the lens questions

### 1. Restore order

- Nothing is mutated before `_adopt`. In order, `restore` runs:
  - `checkpoint.check()`
  - `world_of_inputs.check_documents`
  - the BodySnapshot type check
  - main's FuelSnapshot/Tables type checks
  - `BodyState.restored` (builds a new state and mutates nothing shared)
  - `_check_tables`
  - construction of `joined`
  - `cls.__new__` + `_adopt`, where the digest recompute can still refuse
- A refusal leaves the checkpoint usable. Probe 3: after a refused restore, the same checkpoint restores and steps to
  the live digest.
- The fuel check comes before the table check. Probe 4: with `fuel=None` and a bad table, the TypeError "a
  FuelSnapshot" is raised, not the table error.
- Bit identity holds, including member 10 and the lane chains. Probe 1 used a world with six fuel sticks
  (`objects_count == 6`) and one body joined with `TABLE` under the `Stub` producer. The restored checkpoint's members
  equal the live ones. Over 6 further ticks, each tick's `digest` and its non-empty `lanes` were equal, and the final
  members were equal.
- Probe 2 recorded segment 1 from that restore. Its header reads `tick_digest: sha256/raw-4` with a non-null
  `producer`, standing `("runner_a:bound", "runner_a:events")`, and replays `exact`.

### 2. Constructors

- Both `from_scene` and `from_documents` build through `world_of_inputs.constructed`, so every world holds its fuel
  store, and both pass `producer=`.
- No code in `src/` builds a `Simulation` directly (grep: only docstring mentions). `__init__` takes a `World`, which
  carries `fuel`, and `__init__` refuses non-authored cells.
- `producer` is in `WORLD_KEYS`. Probe 5: replaying a producer-built log into a world without a producer is refused,
  naming `producer`.
- I found no path where recording and replay would differ silently.

### 3. `log_header.SCHEMES`

- The committed `v3/alley.log` (raw-3) reads, and replay refuses it with "registry, scene, tick_digest". That is the
  expected failing test, and it is itself the v3 raw-3 probe.
- A raw-5 header is refused as `BAD_VERSION` (`test_intent_log.py:467`, passing).
- Guard proof: I removed raw-3 from `SCHEMES`, and 4 tests in `test_replay.py` went red with
  "tick_digest sha256/raw-3; this reader knows …" (3a, last-raw-3, committed golden, recorded-on-linux). I then
  restored the file.
- Once the v3 golden is re-recorded, only v2 logs exercise raw-3. That is fine: a v3 raw-3 log never shipped on main.

### 4. The 11 `tables={}` sites

All are the meaning main intended. None of `test_inputs.py` or `test_tick_digest.py` contains a join, a `Join` or a
producer (grep), so their worlds have no bodies. For them, `tables={}` is the only value `_check_tables` accepts and is
a no-op, and `joined` is empty.

Each refusal test still refuses on its own reason. All of them passed with their `match=`:

- "fuel store" (x3, CONTENT_MISMATCH code asserted)
- "does not match its digests"
- "a FuelSnapshot"
- "members are a tuple of digests"
- "a FuelSnapshot of Tables, got …"
- the parametrised surface refusals

None can be refused by a tables error instead: an empty mapping passes every check in `_check_tables`, and the fuel
checks run first anyway.

### 5. Other determinism risks

- `_check_tables` iterates `sorted(tables.items())` and `joined` is built from `sorted(body.bodies.rows.items())`, so the
  order is independent of the caller's insertion order.
- `tests/test_determinism.py` passed, including the different-hash-seed processes.
- The v3 header fixtures differ from the branch's only in `registry`, `scene.digest`, `scene.version` and
  `tick_digest`. I checked this by flattening the JSON; it matches the author's claim.
- The import-linter contracts hold: 18 kept, 0 broken.

## Probes run

1. Targeted suite: `test_inputs`, `test_tick_digest`, `test_intent_log`, `test_replay`, `test_checkpoint`,
   `test_agents_log`, `test_sem_lanes`, `test_formats`, `test_fuel_objects`. Result: 5020 passed, 1 failed. The failure
   is the expected `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match`, with exactly "registry,
   scene, tick_digest" (the stale raw-3 v3 golden).
2. `det/probes/test_probe_det.py`: 5 passed. It holds Q1 bit identity with fuel and a bound body, Q1 exact replay of
   the restored segment, Q1 refuse-then-restore, Q1 fuel-before-tables order, and Q2 producer refusal.
3. Plant, `SCHEMES` without raw-3: 4 red, as above; restored.
4. `ruff` and `mypy` on `simulation.py`: F821 x2 and name-defined x2 (MD-1).
5. MD-1 fix applied and checked (ruff, format, mypy clean; 114 passed); restored.
6. Plant, `batch.lifecycle` returns None: `test_bodies_guards` lifecycle cases red (2); restored (cmp equal).
7. `tests/test_determinism.py` + `tests/test_bodies_guards.py`: 189 passed. `lint-imports`: 18 kept.

The export's source files are restored. I left my probe files in `det/probes/`.

## Decisions I interpreted

- I treated MD-1 as a BLOCKER because it fails the gate, even though it is outside determinism. It comes from the
  resolution.
- I treated the stale `test_bodies_guards` docstring as predating the merge and outside this review's scope. I list its
  fix only as an optional NIT, because MD-1 makes the docstring actively misleading.
- I did not judge whether the branch's own design is right, such as requiring `tables=` or the producer being in
  `WORLD_KEYS`. I only checked how the merge combined it with main.

## Delta (fold against 406d7faf, export `det2`)

The import resolves to `det2/src/simcore/__init__.py`. `fold.diff` touches only four files:
- `boundaries.md`
- `simulation.py`
- `v3/alley.log`
- `test_bodies_guards.py`

Statuses, read from the tree:

- **MD-1 fixed.** Both dead functions are gone, and the import is `from simcore.core.intents import Record`.
  - `ruff check` passes on `simulation.py` and `test_bodies_guards.py`.
  - `ruff format --check` passes on both.
  - `mypy simulation.py` passes.
- **Docstring NIT fixed.** `test_bodies_guards.py:298` now names `batch.lifecycle`. I reran the plant (`batch.lifecycle` returns None): both lifecycle cases went red (2 failed). I restored the file (cmp equal).
- **MD-2 open, waiting on the Docker run of `tests/test_replay.py`.** On macOS it cannot be set to fixed: the exact check in both golden tests runs only where the bit-entries match.

### The new golden

- Its header reads: log v3, `sha256/raw-4`, scene v3, Linux x86_64, py3.14.4. Its sha256 is `8d84943a…`, which matches the coordinator's figure.
- Against the old golden, exactly 1 header line and 74 `tick_digest` lines changed. No record, join or lifecycle line moved.

### What ran here

`test_replay`, `test_bodies_guards`, `test_tick_digest` and `test_checkpoint`: 155 passed, 0 skipped.

- `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` now passes. The world check passes, so there is no registry, scene or tick_digest difference. On this Mac, `bits` is non-empty, so the test compares no digest and does not assert `exact`. Exactness is still unverified here.

### What the fold introduces

Nothing new.
- The §6.3 label change is text only.
- The golden changes only digests and the header.
- The code change deletes dead code and does not change behaviour.

**MD-2: fixed, based on the author's reported Docker run.** `tests/test_replay.py` gave 46 passed in ubuntu:26.04 amd64 with py3.14.4, glibc 2.43 and numpy 2.5.5, the recording's stack.

I verified in det2:
- The v2 and v3 golden sha256 values match the run's (`2b59956b…` and `8d84943a…`).
- The module collects 46 tests, so the count covers the whole module.

I can't verify:
- That the run happened as reported.
- That all bit entries matched in that environment. `exact` is asserted only when they do. The run's pinned stack makes a match likely, but it isn't shown.

The one added §6.3 clause is docs only, and I didn't read it.
