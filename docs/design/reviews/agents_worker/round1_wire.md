# Round 1: Wire integrity

Branch `phase1/agents-worker` at a970b28e, read in `<export>` (a `git archive` export). Interpreter: `<venv>/bin/python`,
run as `PYTHONPATH=src:. <venv>/bin/python -m pytest -p no:cacheprovider ...`; `import simcore` in the test process
resolves to `<export>/src/simcore` (checked).

**Summary: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT.**

## What I ran

- `tests/test_agents_worker_seal.py`, `_data.py`, `_units.py`, `_streams.py`: 102 passed (4.9 s).
- A probe that assembles the shipped wire by hand: `load_agent_data(maxim_overdrive.data.data_dir() / "agents")`, then
  `spawn_worker(..., limits=data.limits, inherited={})`, then `Worker.close(timeout_s=60)`. It exits 0; its stderr ring
  holds the macOS `RLIMIT_AS` line only. So the pieces fit when someone joins them. No test or shipped code joins them
  (WI-S1).
- `<venv>/bin/python -s -P -c "import simcore; print(simcore.__file__)"` prints the path of the checkout the venv's
  editable install names, not `<export>`. A plant (the call to `check_stdio` in `_seal_process` replaced with `pass`,
  in `<export>` only, `PYTHONDONTWRITEBYTECODE=1`) left all three stdio seal tests green (WI-S2). Restored with
  `git checkout .`.

## What is wired end to end

These are consistent across `agent_channel.py` (host), `agent_worker.py` (worker) and `agent_channel.md` §2–§3:
- argv: `worker_argv` builds `-s -P -m simcore.host.agent_worker --fd <n> --limits <a>,<b>,<c>`. `parse_args` takes
  exactly that shape: four words, ASCII digits, at most 18 characters each, fd ≥ 3, every limit positive. Every value
  `WORKER_LIMITS` accepts (at most 1 TiB, 13 digits) gets past `parse_args`.
- Popen: `stdin`/`stdout` DEVNULL, `stderr` PIPE, `close_fds`, `pass_fds`, `cwd` the agent home, matching §2. The
  worker checks each one: stdio is `/dev/null`, stderr is a FIFO, and no other descriptor is open.
- Environment: the worker imports `ALLOWED_VARIABLES`, `REQUIRED_VARIABLES` and `HOME_VARIABLES` from the host
  module, so the two sides have one source and can't drift apart. Their drift from the contract's text is WI-N2.
- Exit statuses: the worker returns `WorkerRefusal` members through `sys.exit`, and the host reads them back with
  `exit_refusal`. Both sides use one enum. Python's own 1 and 2 and signals (negative) read as `None`.
- Formats: `agent worker limits`, `agent thought budget` and `agent streams` are each at version 1. Each is registered
  in `tests/test_formats.py` against its shipped file, has its block in `tests/fixtures/formats/schemas.txt`, and is
  listed in `tests/test_validation.py`'s every-shipped-file-is-current check. `agent_files.py` is in
  `lint_inputs.INPUT_GATES` and reads through `loaders.read_yaml`.

## Findings

### WI-S1. The `--limits` wire from `data/agents/worker.yaml` is never assembled, on a shipped path or in a test

- **Severity:** SHOULD-FIX
- **Where:** `src/simcore/host/agent_channel.py::spawn_worker`, `tests/test_agents_worker_seal.py::LIMITS`,
  `src/maxim_overdrive/data.py` (no `agent_data()`)
- **Defect:** O254 says "the host fills it from `data/agents/worker.yaml`", and `agent_channel.md` §2 says `--limits`
  "carries `data/agents/worker.yaml`'s rlimits". No code does this. Nothing calls `load_agent_data` except
  `tests/test_agents_worker_data.py`. `maxim_overdrive.data` has no locator for `data/agents/`. Every spawn test passes
  `LIMITS = WorkerLimits(256, 2**30 + 2**27, 8 * 2**30)`, a literal that happens to equal today's YAML values. Two
  halves are tested: the loader reads the file, and the worker honours a literal. The join between them is not tested.
  The checklist's state paragraph ("hard limits ... tested") reads as if the shipped limits are the ones tested.
- **Failure scenario:** someone tunes `worker.yaml` (say `open_files: 64`, or `address_space_bytes` down to the
  format's 256 MiB floor, which may not leave room to import numpy and Maxim on Linux). The format accepts it and
  every test stays green, because no test spawns a worker with the file's values. `test_the_limits_are_hard_soft_equal_to_hard`
  keeps asserting the literal. The first process to spawn a worker from the shipped file is part 8's host, and the
  regression shows up there, two parts later.
- **Scope note:** the plan makes tests the only callers until part 8 (O19, audit §3), so the missing host loop is not
  the defect. The defect is a contract sentence (O254, §2) that states a wire which doesn't exist, plus a test literal
  that duplicates the data file. Part 8's row in `agents_audit/audit.md` §3 doesn't list "pass `data/agents/`'s limits
  to the spawn", so no part is named to build this wire.
- **Fix (verified as a probe; the test itself is unwritten):** add a locator to `maxim_overdrive.data` (for example
  `agent_data() -> AgentData`, reading `data_dir() / "agents"`). Have the seal tests take `LIMITS` from it, or add one
  test that spawns through `spawn_worker` with the loaded limits and asserts exit 0 plus the reported rlimits. The
  probe above ran that join and got status 0. Alternatively, name the join as part 8's item and reword O254/§2's
  "fills" as part 8's.
- **Status:** open

### WI-S2. Spawned workers import the venv's installed `simcore`, not the tree under test

- **Severity:** SHOULD-FIX
- **Where:** `src/simcore/host/agent_channel.py::spawn_worker` / `worker_argv`,
  `tests/test_agents_worker_seal.py::_spawn`
- **Defect:** the worker runs `-s -P` with an allowlist that refuses `PYTHONPATH`, so it finds `simcore` through
  site-packages: the editable install's finder. The test process gets `src/` from `pyproject.toml`'s
  `pythonpath = ["src"]`, but its children don't. When the venv's editable install points at another checkout, every
  subprocess test exercises that checkout's `agent_worker.py`. The host side is the tree under test, the worker side
  is not. The gate already guards this hazard for import-linter (`prepush.sh`: "PYTHONPATH names this worktree's src/,
  so a venv whose editable install points at another checkout can't make the contracts read that checkout's code").
  The new subprocess tests have no such guard.
- **Failure scenario:** CLAUDE.md documents `PYTHON=<venv>/bin/python scripts/prepush.sh` "in a worktree without its
  own `.venv`". A session that runs it to check a change to the worker's seals measures someone else's worker. I
  reproduced this: with `check_stdio` deleted from `<export>`'s worker,
  `test_a_worker_given_the_hosts_stdout_refuses_to_start`, `test_a_worker_whose_stderr_is_not_the_hosts_pipe_refuses_to_start`
  and `test_a_worker_holding_a_descriptor_beyond_stdio_and_its_channel_refuses_to_start` all passed. This also
  undercuts the branch's "proof by deletion" evidence wherever it was run that way. (I didn't check whether the gate's
  coverage or diff-cover step would catch the mismatch through child paths.) A second, shipped-path consequence: a host
  started from an uninstalled checkout (with `PYTHONPATH=src`) spawns workers that die with `ModuleNotFoundError`,
  status 1. The host reads that as a crash, not a refusal.
- **Fix (unverified):** a seal test whose driver sends back `simcore.host.agent_worker.__file__`, asserting it is
  under this test's `ROOT/src`. A mismatch then fails loudly, naming both paths. Whether the shipped host should
  refuse to spawn when its own `simcore` and the child's differ is the author's call; the test is the minimum.
- **Status:** open

### WI-S3. The thought budget has no consumer, and two texts claim a home cap that doesn't exist

- **Severity:** SHOULD-FIX
- **Where:** `src/simcore/core/agent_data.py::ThoughtBudget`, `::AgentData` (docstring), `data/agents/worker.yaml`
  (the `file_size_bytes` comment and source), `docs/plans/checklists.md` (part 2's state paragraph)
- **Defect:** the plan's item 2 is "rlimits and budgets for body and home (ATR-S10)". This branch ships
  `agent_home_bytes` and `continuation_body_bytes` as data, loaded and cross-checked against `file_size_bytes`. Nothing
  measures a home or a body against them. Yet `AgentData`'s docstring ("so the home cap, not the limit, refuses an
  over-budget write") and `worker.yaml` ("so the home cap refuses first") describe a home cap in the present tense.
  The state paragraph moves D-N4's value refusals to part 3 but never says where the home budget is enforced.
  `npcs_and_sem.md` §4.7 has it "checked before the host stores them and at save", which is host work (part 8) and
  save (part 11).
- **Failure scenario:** ATR-S10 reads as closed at part 2 and no later part takes the home budget as its item. An NPC
  then fills its home with many files, each under `RLIMIT_FSIZE`, which is a per-file cap and never a total.
  Nothing stops it, and the ordering rule `AgentData.__post_init__` enforces protects nothing.
- **Fix (unverified, documents only):** in the state paragraph, name each budget's enforcer: body bytes go to part 3
  (codec value refusals), home bytes to the host's store and save (part 8 / part 11, whichever the coordinator
  assigns). Put the two texts in the future tense, or drop their claim until the cap exists.
- **Status:** open

### WI-N1. `agent_channel.md` §1 still names `--fd` alone as the worker gate's argv row

- **Severity:** NIT
- **Where:** `docs/design/agent_channel.md` §1; `scripts/gate_rows_agents.py`
- **Defect:** §1 says the worker's rows are "its `--fd` argument and every frame it receives". O254 added `--limits`,
  which `parse_args` gates (its row in `gate_rows_agents.py` covers both). §2 was updated in place; §1 wasn't.
- **Failure scenario:** a reader of §1, the gate's owner section, misses that `--limits` is untrusted-input-shaped and
  gated. Part 3's codec author re-points the seal tests without its rejection rows.
- **Fix (unverified):** "its `--fd` and `--limits` arguments" in §1, a word-neutral edit.
- **Status:** open

### WI-N2. The allowlist in code admits names `agent_channel.md` §3 doesn't list, and the checklist contradicts §3

- **Severity:** NIT
- **Where:** `src/simcore/host/agent_channel.py::COVERAGE_VARIABLES`, `src/simcore/host/agent_worker.py::OS_ADDED`;
  `docs/plans/checklists.md` ("Real Maxim stays off the test process", first bullet)
- **Defect:** §3, the allowlist's owner, lists the closed set of variables. The code also admits
  `COVERAGE_PROCESS_CONFIG` and `COVERAGE_PROCESS_START`, taken from the host's environment by name (ST-S2), and the
  worker also tolerates macOS's `__CF_USER_TEXT_ENCODING`. Neither appears in §3, which says the worker's environment
  holds "no keys, no `MAXIM_*`". Separately, the checklist line "builds its agent only inside a spawned worker, with
  the allowlist and `MAXIM_OFFLINE`" contradicts §3's "no `MAXIM_*`" and the branch's own test, which refuses
  `MAXIM_OFFLINE`. The latch is engaged in process by `engage_latch` instead.
- **Failure scenario:** part 3 or part 8 builds from §3 and refuses `COVERAGE_PROCESS_START`, and child coverage
  silently stops. Or someone follows the checklist and sets `MAXIM_OFFLINE` in the worker's environment, and every
  worker exits `ENVIRONMENT`.
- **Fix (unverified):** one clause in §3 naming coverage's two variables (admitted by name from the host) and the
  OS-added name. Reword the checklist bullet to "with the allowlist and Maxim's offline latch engaged".
- **Status:** open

### WI-N3. The worker's exit-status vocabulary is stated in no design document

- **Severity:** NIT
- **Where:** `src/simcore/host/agent_channel.py::WorkerRefusal`, `::exit_refusal`
- **Defect:** `WorkerRefusal` (64–70) is closed and append-only. The worker writes it, the host reads it, part 3
  re-points the seal tests through it, and part 8 has to map it onto `agent_failed`'s reasons (§11: `hung`, `crashed`,
  `protocol`, `build`). It lives only in the code docstring. No contract says whether a seal refusal is `crashed`,
  `build`, or a new reason.
- **Failure scenario:** part 8 logs a `LATCH` refusal as `crashed`, while a replay reader that follows §11 expects
  `build` for a refused start. Two readings of one exit, and no owner section to settle them.
- **Fix (unverified):** a line in `agent_channel.md` §2 or §11 naming the statuses as a closed vocabulary and the
  `agent_failed` reason each maps to, or a recorded deferral to part 8.
- **Status:** open

### WI-N4. Capability with no caller, and which part is to call it

- **Severity:** NIT (inventory; O19 makes tests the only callers until part 8, so none of these is a defect except where
  no part is named)
- **Where and named caller:**
  - `agent_channel.py::spawn_worker`, `Worker.close`, `exit_refusal`: part 8 (`agents-host`).
  - `agent_channel.py::StderrRing.purge`: §2's purge. ATR-S6's `purge` kind is part 3's codec and its behaviour is
    part 11's. Neither row says that `purge` clears the ring.
  - `agent_worker.py::OneAgent`: part 3 (the worker's loop builds the agent).
  - `adapters/agents/clock.py::HOST_CLOCK`: part 6 (stated in the plan). `Worker.close(timeout_s=...)` doesn't use it
    (`Popen.wait` reads `time.monotonic` itself). That's acceptable for a reap timeout, but §11's per-park ceiling
    has to go through the clock (part 8).
  - `adapters/agents/streams.py::npc_stream` and `data/agents/streams.yaml`: **no part's row in
    `agents_audit/audit.md` §3 names the caller** (percept noise, the speed trait). Its tests use a hand-built
    `StreamKeys`, not the shipped file.
  - `agent_files.py::load_agent_data`: no game locator (WI-S1).
- **Fix (unverified):** name `npc_stream`'s caller part, and `purge`'s ring clear, in the checklist state paragraph.
- **Status:** open
