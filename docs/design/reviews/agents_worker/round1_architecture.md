# Round 1: Architecture

Branch `phase1/agents-worker` at a970b28e, read in `<export>` (a `git archive` export). Lens: layering and the import
contracts, one job per module, root causes, invariants in types, one owner per contract, size tripwires, whether the
new sealed set and the clock seam are held by checks that can fail, the accuracy of the `CLAUDE.md` and `boundaries.md`
edits, and the soundness of `gate_rows_agents.py` and the `lint_gates.py` merge. The worker's location in
`simcore.host` is O253's ruling and is not a finding; `--limits` is O254's.

## What I ran

- `PYTHONPATH=src:. <venv>/bin/python -c "import simcore"` resolves to `<export>/src/simcore`.
- `lint-imports` from `<export>`: 15 contracts kept, 0 broken. `ruff check src scripts tests`: clean. `mypy` on the
  seven new source modules: clean. `lint_sizes.check_sizes` on the new and changed modules: no problems.
- `pytest` over `test_input_allowlist`, `test_tooling_config`, `test_ownership`, `test_agents_worker_seal`,
  `test_agents_worker_units`, `test_lint_gates`, `test_lint_standards`: all pass except
  `test_the_gate_runs_every_tests_directory_in_the_tree` and the full hidden-sources scan, which fail in the export
  only because it leaves out `spikes/` (an artefact of the export, not of the branch).
- Plants (each restored with `git checkout .`, `PYTHONDONTWRITEBYTECODE=1`), listed under the findings they support.

## Findings

### AR-S1 SHOULD-FIX: the merged registry's overlap guard is never run, so the coverage gate goes red

- **Where:** `scripts/lint_gates.py` (module level, lines 32–37: `if _both := sorted(set(_ROWS) & set(AGENT_GATES)):
  raise TypeError(...)`).
- **Defect:** the branch adds a guard that runs at import time and no test reaches its `raise`. Nothing in `tests/`
  names `AGENT_GATES`, `gate_rows_agents` (beyond `_load`) or "defined in both tables". `[tool.coverage.report]`
  has `fail_under = 100` with no exclusion for it.
- **Failure scenario:** `scripts/prepush.sh` measures `scripts/`. Line 35 is a missed statement and line 34 a partial
  branch, so the total falls below 100 and coverage fails (coverage.py treats `fail_under = 100` as exact). Separately,
  the guard has never been shown to fail. If a later part refactors the merge (say, `{**_ROWS, **AGENT_GATES}` before
  the check), a row defined in both tables silently takes the agent table's status, and nothing goes red.
- **Evidence:** I ran `coverage run --source=scripts -m pytest tests/test_lint_gates.py tests/test_lint_standards.py`
  and then `coverage report --include=scripts/lint_gates.py`. Result: `96 1 34 1 98%`, missing `35`. Grepping
  `tests/` finds no other test that could reach the line.
- **Fix (unverified):** move the merge into a function (`merged(rows, agent_rows)`) and give it a test that passes two
  overlapping tables and expects the refusal. Prove the test by deleting the check.
- **Status:** open

### AR-S2 SHOULD-FIX: the clock's exemption lets every host and protocol module read the wall clock past the scan

- **Where:** `src/simcore/adapters/agents/clock.py::HOST_CLOCK`, `tests/test_determinism.py::NOT_SIMULATION`,
  `pyproject.toml` (`agents-step-path-has-no-clock`).
- **Defect:** `clock.py` is exempt from the hidden-sources scan, which is correct for the one module that calls
  `time.monotonic`. But the only contract on its importers is `agents-step-path-has-no-clock`, which bars the step
  path's own modules alone. Any module the layers let import `simcore.adapters` (all of `simcore.host` and
  `simcore.protocol`) can import `HOST_CLOCK` and call `monotonic_s()`. The scan never sees `time` in that module,
  and nothing else names the clock. The module's docstring claims "Nothing it reads reaches the world or an agent".
  No check holds that claim. Before this branch, a wall-clock read anywhere in `simcore.host` outside `tokens.py` was
  a scan hit. The `NOT_SIMULATION` comment says why the host stays scanned: "its pacing loop will feed the world".
- **Failure scenario:** part 8's host loop (or any protocol encoder) does `from simcore.adapters.agents.clock import
  HOST_CLOCK` and decides something the world sees from `HOST_CLOCK.monotonic_s()`, for example how many ticks to run
  or whether to drop a frame. Replays diverge, and `test_the_simulation_and_tests_have_no_hidden_sources_of_
  nondeterminism`, `lint-imports` and `test_input_allowlist` all stay green.
- **Evidence:** I called `src_findings` on `src/simcore/host/server.py` and `src/simcore/protocol/encoding.py` with
  `from simcore.adapters.agents.clock import HOST_CLOCK` and `HOST_CLOCK.monotonic_s()`. It returned `[]` for both,
  against 2 hits each for `time.monotonic()`. With that import planted in both modules, `lint-imports` kept all 15
  contracts and `tests/test_input_allowlist.py` passed (85 tests).
- **Fix (verified mechanism):** add a `protected` contract on `simcore.adapters.agents.clock` whose
  `allowed_importers` are the named timers (today none, or `simcore.host.agent_channel`; part 6 adds the gateway by
  name), with a test that each allowed importer exists, as `body-protected` does. I checked that the contract shape
  catches the leak: added to `<export>/pyproject.toml` with `allowed_importers = ["simcore.host.agent_channel"]`, it
  is KEPT on the tree and BROKEN once `server.py` imports `HOST_CLOCK`.
- **Status:** open

### AR-S3 SHOULD-FIX: a subpackage of the step path escapes "no step-path module imports the clock"

- **Where:** `pyproject.toml` (`agents-step-path-has-no-clock`, `as_packages = false`),
  `tests/test_tooling_config.py::test_every_agent_step_path_module_but_the_clock_is_held_off_the_clock`.
- **Defect:** the contract lists its sources module by module. The test that holds the list to the tree builds the
  expected set with `package.glob("*.py")`, which is not recursive. Any module in a subpackage of
  `simcore.adapters.agents` is in neither the contract's sources nor the test's expected set. The sealed contract
  can't catch it either: its `ignore_imports = ["simcore.adapters.agents.clock -> time"]` breaks the indirect chain
  `sub -> clock -> time`. The AST scan doesn't catch it, because `core_findings` bans only the module names on the
  banned list, and `clock` isn't one of them. `step_path_files()` uses `rglob`, so the scan does reach the
  subpackage, but it has nothing to flag there.
- **Failure scenario:** the step scheduling that `boundaries.md` §3 gives this package arrives as
  `simcore/adapters/agents/sched/step.py`. It reads `HOST_CLOCK.monotonic_s()` to decide which agent steps. §3 says
  this decides tier-2 reruns and "must go red". Nothing goes red.
- **Evidence:** I planted `simcore/adapters/agents/sched/{__init__,step}.py`, with `step.py` importing `HOST_CLOCK`
  from the clock. `lint-imports` kept all 15 contracts. The tooling and allowlist tests passed. Calling
  `core_findings` and `src_findings` on the planted source returned `[]`.
- **Fix (unverified):** make the test recursive (`rglob`, naming a subpackage by its dotted path) so that a new module
  anywhere under the package forces an entry in the contract. Or take AR-S2's protected contract, which bars every
  importer it doesn't name, subpackages included, and so retires this enumeration.
- **Status:** open

### AR-S4 SHOULD-FIX: nothing holds that the host process never imports the worker's entry, the new door to `maxim`

- **Where:** `pyproject.toml` (`maxim-through-adapters`), `src/simcore/host/agent_worker.py` (module docstring:
  "never imported by the host process"), `agent_channel.md` §12 (TBR-4: "The host never latches itself").
- **Defect:** this branch makes `simcore.host.agent_worker` an allowed importer of `maxim`. A `protected` contract
  checks direct imports only (the branch's own `pyproject.toml` comment on `body-protected` says so). So any other
  host module can reach `maxim` through `agent_worker`. It can even call `engage_latch()` and latch the host process.
  No contract or test bars a non-worker module from importing `agent_worker`. The `conftest.py` leak check covers
  `maxim.runtime` and `maxim.agents` only. Before this branch, the only door to `maxim` was the SEM membrane.
- **Failure scenario:** part 8's host loop imports a helper from `agent_worker`, for example `parse_args` or
  `WorkerRefusal` re-exported from it, and later code calls through to `engage_latch`. The host process goes offline
  and every gateway call fails, which breaks the §12 rule that the host never latches itself. Every check stays green.
- **Evidence:** with `from simcore.host.agent_worker import engage_latch` planted in `src/simcore/host/server.py`,
  `lint-imports` kept all 15 contracts, and `test_input_allowlist`, `test_tooling_config`, `test_ownership` and both
  worker suites passed (306 tests; the one failure was the export artefact above).
- **Fix (verified mechanism):** a `forbidden` contract from every `simcore` module but the entry to
  `simcore.host.agent_worker`, with a test that holds its sources to the tree. I added one listing `simcore.core`,
  `simcore.adapters`, `simcore.protocol`, `simcore.verify` and the host's other modules. It is KEPT on the tree and
  BROKEN with the plant. The tests that import the entry in-process are outside `simcore`, so they are unaffected.
- **Status:** open

### AR-N1 NIT: the worker's entry depends on the host's spawn module, pulling its machinery and numpy into the worker before its seals

- **Where:** `src/simcore/host/agent_worker.py` (`from simcore.host.agent_channel import ALLOWED_VARIABLES,
  HOME_VARIABLES, REQUIRED_VARIABLES, WorkerRefusal`).
- **Defect:** the worker needs four names: the allowlist and the exit vocabulary. To get them it imports the whole
  host side, which brings `subprocess`, `threading`, `simcore.core.agent_data`, `fuel_fields`, `fields` and through
  them numpy. All of it is loaded before `check_environment`, `check_stdio` and the hard limits run.
- **Failure scenario:** part 3 or part 8 adds something to `agent_channel` that does work at import: a lane, a module
  `Lock`, or a reader of the host's config. Every worker then runs that work unsealed, before its allowlist check,
  and nothing in the worker's code shows it.
- **Evidence:** `python -s -P -c "import simcore.host.agent_worker"` loads 101 new modules under `simcore`, `numpy`,
  `subprocess` and `threading`, among them `simcore.host.agent_channel`, `simcore.core.fuel_fields` and `numpy._core`.
- **Fix (unverified):** move the shared vocabulary (the variable names and `WorkerRefusal`) into a leaf module that
  both sides import.
- **Trigger:** part 3, when the codec joins `agent_channel`.
- **Status:** open

### AR-N2 NIT: two statements that the SEM membrane is the only `maxim` importer are left stale

- **Where:** `src/simcore/__init__.py` (docstring: "the Maxim SEM membrane (``sem``), the only engine code that imports
  ``maxim``") and `tests/_imports.py` (`ALLOWED["simcore.adapters.sem"]["maxim"]`: "the SEM membrane, the only engine
  code that imports maxim").
- **Defect:** the branch corrected `CLAUDE.md`'s line and the contract, but not these two copies.
- **Failure scenario:** a reader takes the package docstring as the rule and treats `agent_worker`'s import as a
  violation, or "fixes" it.
- **Fix (unverified):** point both at `boundaries.md` §8.1 instead of restating the rule.
- **Status:** open

### AR-N3 NIT: `boundaries.md` §8.1's row still gives "the per-agent home" to `simcore.adapters.agents`

- **Where:** `docs/design/boundaries.md` §8.1, the "Agent stepping" row, which this branch rewrote.
- **Defect:** the row lists "the per-agent home" as `simcore.adapters.agents`' surface. The branch builds the home in
  `simcore.host.agent_channel` (`HOME_VARIABLES`, `prepare_home`, `cwd=`), as `agent_channel.md` §2 and §3 (the owner)
  say. Two documents now assign one thing to two modules.
- **Failure scenario:** part 8 or a reviewer follows §8.1 and builds a second home preparation inside the sealed set,
  which can't hold `pathlib` and so needs an exemption.
- **Fix (unverified):** drop "the per-agent home" from the row, or replace it with a link to `agent_channel.md` §3.
- **Status:** open

### AR-N4 NIT: `boundaries.md` §3's renamed exclusion list is nested and doesn't match "today's scan"

- **Where:** `docs/design/boundaries.md` §3, the first bullet.
- **Defect:** the `engine.*` to `simcore.*` rename lists `simcore.adapters.loaders` beside `simcore.adapters`, and
  `simcore.protocol.encoding` and `simcore.protocol.tiers` beside `simcore.protocol`. The scan it says it matches
  (`tests/test_determinism.py::CORE`, now with `step_path_files()`) works by inclusion: `simcore/core`, plus the step
  path.
- **Failure scenario:** a reader takes the redundant entries to mean that the parent packages are otherwise
  simulation code.
- **Fix (unverified):** "every `simcore.core` module" (and §3's second bullet for the step path).
- **Status:** open

### AR-N5 NIT: `simcore.core.agent_data` takes its citation type from the fire-fuel module and defines a second `PROVENANCE`

- **Where:** `src/simcore/core/agent_data.py` (`from simcore.core.fuel_fields import Citation`; `PROVENANCE`, `TAGS`).
- **Defect:** the agent line's formats now depend on a physics data module. The host and adapters are barred from
  reaching `fuel_fields` directly by `skip-layer`, and this import reaches it indirectly. The module also defines a
  `PROVENANCE` schema whose tags (`verified`, `to_verify`, `engineering`) differ from `fuel_fields.PROVENANCE`'s,
  under the same name.
- **Failure scenario:** a change to the fire chemistry's `Citation` (its length, say) changes the agent data formats
  without a version bump in `agent_data`, and the format fixture `tests/fixtures/formats/schemas.txt` moves in a fire
  branch.
- **Fix (unverified):** move `Citation` to a shared core module (`converters` or `schema`), and give the agent
  provenance its own name.
- **Status:** open

### AR-N6 NIT: the seal tests copy `worker.yaml`'s values by hand rather than read the shipped file

- **Where:** `tests/test_agents_worker_seal.py::LIMITS` (`WorkerLimits(open_files=256, file_size_bytes=2**30 + 2**27,
  address_space_bytes=8 * 2**30)`).
- **Defect:** O254 says "the host fills it from `data/agents/worker.yaml`". No code composes the data gate with
  `spawn_worker`. The seal tests spawn with a constant that duplicates the file.
- **Failure scenario:** someone tunes `worker.yaml`, for example lowering `open_files` below what Maxim's stores need.
  Every seal test still runs the old numbers and stays green.
- **Fix (unverified):** build `LIMITS` with `load_worker_limits` on the shipped file. The Wire integrity lens owns
  the wider no-caller question.
- **Status:** open

### AR-N7 NIT: the OS seams are typed `object` and silenced with `type: ignore`

- **Where:** `agent_worker.py::set_limits` and `::_set` (`resource: object`, three ignores), `::check_environment`
  and `Surroundings.flags` (`flags: object`, read by `getattr` on strings), `agent_channel.py::StderrRing` (`stream:
  object`, two ignores).
- **Defect:** strict mypy can't see a misspelt attribute here, for example `RLIMIT_FSZE`, `no_user_sites` or a
  renamed `read1`. Each becomes a runtime `AttributeError`, inside the seal or the drain thread.
- **Fix (unverified):** small `Protocol`s, or `types.ModuleType` with `resource`'s own stubs, and `sys.flags`' type.
- **Status:** open

### AR-N8 NIT: `CLAUDE.md`'s Layout omits the five new modules

- **Where:** `CLAUDE.md`, the Layout section. `core/agent_data.py`, `adapters/agent_files.py`, `adapters/agents/`,
  `host/agent_channel.py` and `host/agent_worker.py` are not listed. Only `agent_worker` is named, inside the SEM line.
- **Defect:** the plan limited this part's `CLAUDE.md` edits to two lines, so this follows the brief. But the map that
  sessions read first now misses a sealed set.
- **Trigger:** the next part allowed to edit `CLAUDE.md` (part 3 or the coordinator).
- **Status:** open

### AR-N9 NIT: two different merge sites for split gate tables

- **Where:** `scripts/gate_rows.py` merges `gate_rows_bodies` (`**BODY_GATES`, where a duplicated key silently takes
  the later value). `scripts/lint_gates.py` merges `gate_rows_agents` with a collision check (AR-S1).
- **Defect:** the registry is now assembled in two modules, with two collision rules. A third table has no single
  pattern to follow.
- **Trigger:** the next split table. Fold the merges into one tested function.
- **Status:** open

## What holds

- The layers: `agent_worker` and `agent_channel` sit in host, `adapters.agents` imports only core, and the core
  imports nothing new from above. `lint-imports` is clean, and `skip-layer` and `membrane-reads-frames` were updated
  for `agent_data`.
- The second sealed set's banned list is held equal to `sealed-core`'s by a test. Planted `time`, `socket` and `os`
  imports turn it red (the existing `PLANTED` harness). The AST scan covers the step path through `rglob`.
- `maxim-through-adapters` names `agent_worker` exactly, and the test checks that each allowed importer exists. The
  external-name lint (`_NAMES_HOST_AGENT_WORKER`) holds the worker's entry to `maxim._offline` alone.
- `PHILOX_SITES` limits Philox to the streams module (and its test) inside the main scan, which `CLAUDE.md`'s
  Determinism guard already cites.
- Collaborators are keyword-only where they cross modules (`spawn_worker`, `worker_environment`, `npc_stream`). The
  values that cross are frozen dataclasses. Every new function is within the 40-line body limit, and every new module
  within 500 lines.
