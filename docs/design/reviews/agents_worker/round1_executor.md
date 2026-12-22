# Round 1: Executor

Branch `phase1/agents-worker` at a970b28e, read in `<export>` (a `git archive` copy without `spikes/`, `runs/` and
`labels`). The lens: does the code do what it claims, and can each test fail?

## Method note for every reader (read this before trusting a mutation)

The worker's environment is an allowlist that drops `PYTHONPATH` (correctly), so a spawned worker imports `simcore`
from whatever the interpreter has installed, not from `PYTHONPATH`. Under the brief's recipe
(`PYTHONPATH=src:. <venv>/bin/python -m pytest`) pytest's own process runs `<export>` code, but **every spawned worker
runs the code of the checkout the venv's editable install points at**. A mutation to `agent_worker.py` made that way
never reaches a spawned worker, and the seal tests stay green for the wrong reason.

To make the children run `<export>`, I built a private venv in `<export>/.xvenv` from the same base Python 3.14.6,
with one `.pth` listing `<export>/src`, `<export>` and `<venv>`'s site-packages (so its packages are importable but its
editable `.pth` is not processed). Check: `python -s -P -c "import simcore"` from `/tmp` resolves to
`<export>/src/simcore`. Every result below is from that interpreter with `HOME` inside `<export>`. This is not a defect
of the branch (each worktree has its own `.venv`), but other lenses' mutation results on the worker are suspect if they
used `PYTHONPATH`.

## What I ran

| Run | Result |
|---|---|
| `pytest tests/test_agents_worker_*.py` | 102 passed, 5.0 s |
| `pytest tests/test_isolation.py tests/test_determinism.py tests/test_input_allowlist.py tests/test_tooling_config.py` | 337 passed, 3 failed; all three fail on paths the export leaves out (`spikes/specgen1b/scorer.py`, `spikes/*/tests`), so not the branch's |
| `pytest tests/test_formats.py tests/test_validation.py tests/test_lint_standards.py` | 4200 passed, 1 skipped |
| `ruff check` and `mypy` (strict, the gate's config) on the new modules and tests | clean |
| `lint-imports` on `<export>` | 15 contracts kept, 0 broken, the three new ones among them |
| `coverage run -m pytest tests/test_agents_worker_seal.py` with coverage's `.pth` in the private venv | 33 child data files written to `<export>`, combined: `agent_worker.py` measured in the spawned workers. "Coverage follows the child" holds |
| `lint_standards.py --base origin/main` | not run: no `origin` in the export |

### Mutations (each restored after; `PYTHONDONTWRITEBYTECODE=1`; `-x` over the four agent test modules)

| Mutation | Result |
|---|---|
| delete `check_home` from `_seal_process` | RED (red-first 2, `_home_elsewhere`) |
| `~` check in `check_home` disabled | RED (units only) |
| soft limit left at hard (`(value, hard)`) | RED (limits test) |
| `RLIMIT_AS` never set | RED (units, fake `resource`) |
| stderr FIFO check disabled | RED |
| **stdin left out of the `/dev/null` check (`for fd in (1,)`)** | **GREEN, 102 passed** (EX-S2) |
| interpreter-flags check disabled | RED |
| latch not engaged / its result not checked | RED / RED |
| an early byte answered with 0 | RED |
| **`spawn_worker` without `stdin=subprocess.DEVNULL`** | **GREEN**, also with a pipe on the runner's stdin (EX-S2) |
| host keeps its copy of the worker's end | RED |
| host passes `ANTHROPIC_API_KEY` through / drops coverage's variables | RED / RED |
| **`Worker.close` without `kill()`** | **GREEN** in the batch run (EX-S3) |
| platform refusal removed | RED |
| `PYTHONHASHSEED` may be 0 | RED |
| ring keeps the oldest bytes | RED |
| any socket family adopted | RED |
| **`fd < 3` dropped from `parse_args`** | **GREEN** (EX-N2) |
| `SIGXFSZ` set to its default action | RED |
| `OneAgent` allows a second build | RED |
| streams without the agent namespace word | RED |
| `unverified()` ignores the streams file | RED |
| file-size limit at or below the home budget accepted | RED |
| `import maxim` planted at the top of `agent_worker` (Maxim before the limits) | RED, through the `MAXIM_OFFLINE` plant (Maxim reads it at import and raises the latch before the channel is adopted) |
| a test importing `maxim.agents` in pytest's process | RED: the autouse fixture errors that test (and every later one, see EX-N4) |

The author's proof-by-deletion list in the README holds for everything it names. The holes are below.

## Findings

### EX-S1 (SHOULD-FIX): the descriptor seal misses every descriptor at or above the requested open-files limit

- **Where:** `src/simcore/host/agent_worker.py::check_stdio`
- **Status:** open
- **Defect:** the scan is `range(3, open_files)`, where `open_files` is the limit the worker is *about to* set
  (`args.open_files`, 256 shipped), not the descriptors actually open. At check time the hard limit is still the
  host's, and lowering `RLIMIT_NOFILE` afterwards closes nothing. The docstring's "Checked over every descriptor the
  hard limit allows" is false.
- **Failure scenario:** a host path (part 8's loop, a future `pass_fds`, a library opening a descriptor without
  `O_CLOEXEC` in a host that ever spawns without `close_fds`) leaves descriptor 300 (a log file, a client's socket) open
  in the worker. The worker seals, starts with status 0, and holds a host descriptor for its whole life, under an ATR-S1
  seal that claims none.
- **Evidence:** a probe spawning the worker exactly as `test_a_worker_whose_stderr_is_not_the_hosts_pipe_refuses_to_start`
  does, plus one `/dev/null` descriptor `dup2`'d to a fixed number and passed in `pass_fds`:
  - descriptor 200: `(67, b'agent worker refused to start: STDIO: descriptors beyond stdio and the channel are open: [200]')`
  - descriptor 300: `(0, b'agent worker: this OS refuses RLIMIT_AS; no memory cap (a known gap)')`: sealed and served.
  The existing test (`extra_fd=True`) only opens a low descriptor, so it can't see this.
- **Fix (verified on macOS):** enumerate the open descriptors instead of a range, e.g.
  `sorted(int(n) for n in os.listdir("/dev/fd"))`, keeping `fd > 2 and fd != channel_fd and _is_open(fd)` (the
  `_is_open` filter drops `listdir`'s own transient descriptor). With it the descriptor-300 probe exits
  `STDIO: ... [300]` and `tests/test_agents_worker_seal.py` passes (38). On Linux `/dev/fd` is `/proc/self/fd`:
  unverified there. Add the descriptor-above-the-limit case to the seal test. (`os` is already on the worker's
  allowlist; `os.listdir` would need adding to `_NAMES_HOST_AGENT_WORKER`.)

### EX-S2 (SHOULD-FIX): the stdin seal is proven from neither side

- **Where:** `src/simcore/host/agent_worker.py::check_stdio` (its fd 0 check) and
  `src/simcore/host/agent_channel.py::spawn_worker` (`stdin=subprocess.DEVNULL`); the tests in
  `tests/test_agents_worker_seal.py`.
- **Status:** open
- **Defect:** no test plants a stdin that is not `/dev/null`. Only stdout is planted
  (`test_a_worker_given_the_hosts_stdout_refuses_to_start`). On the host side, deleting `stdin=subprocess.DEVNULL` can't
  be seen by inheritance either: pytest's fd capture puts `/dev/null` on descriptor 0 for every test, so a worker that
  inherits the host's stdin inherits `/dev/null`. The gate row `agent_worker.py::check_stdio` is marked `meets`, and
  branch coverage can't show the gap (the `for fd in (0, 1)` loop is covered through fd 1).
- **Failure scenario:** a refactor drops `0` from the loop or the `stdin=` argument (or part 8's host passes a pipe for
  some reason); the worker then reads the host's terminal or a parent's pipe, ATR-S1's first clause, and every test stays
  green.
- **Evidence:** mutation `for fd in (0, 1)` → `for fd in (1,)`: 102 passed. Mutation removing `stdin=subprocess.DEVNULL`:
  38 passed with the runner's stdin `/dev/null`, and 38 passed with it a pipe (`sleep 30 | pytest ...`).
- **Fix (worker side verified):** a seal test that spawns with `stdin=subprocess.PIPE` (as `_spawn` could take a
  `stdin=` plant the way it takes `stdout=`). Probe: with the check, `67, b'... STDIO: descriptor 0 is not /dev/null'`;
  with the mutation `for fd in (1,)`, the same probe exits 0 (`None`). Host side unverified: it needs a test that sees
  what `spawn_worker` hands `Popen` (the worker's own report of `os.fstat(0)` can't differ under pytest's fd capture), e.g. by
  asserting the arguments `spawn_worker` passes to `Popen`.

### EX-S3 (SHOULD-FIX): the kill-on-timeout test passes when `close` never kills

- **Where:** `tests/test_agents_worker_seal.py::test_a_worker_that_outlives_its_close_is_killed_and_reaped`, guarding
  `src/simcore/host/agent_channel.py::Worker.close`
- **Status:** open
- **Defect:** the assertion is `close(timeout_s=0.5) < 0`, "killed by a signal", any signal. With `self.process.kill()`
  deleted, `close` falls through to an unbounded `self.process.wait()` and hangs; the test has no timeout of its own. The
  moment anything else signals the worker, the status is negative and the test passes.
- **Failure scenario:** `kill()` is lost in a refactor (or replaced by `terminate()`, which a worker can ignore). The
  test hangs on a quiet machine, or goes green on one where something reaps stray processes; §11's "it never freezes the
  host" is no longer guarded by a red result.
- **Evidence:** in the batch run, the `kill()` deletion went GREEN (102 passed in 26 s, against about 5 s normally:
  something outside the test signalled the worker). Rerun alone with `kill()` replaced by a print: `close` hung 188 s
  until I sent the worker SIGTERM, then printed `status -15` and the test passed.
- **Fix (partly verified):** assert `== -signal.SIGKILL`; the observed −15 would then fail. Bounding the hang (so the
  mutation is red, not stuck) is unverified: e.g. run `close` on a thread joined with a timeout, or have the test's driver
  ignore SIGTERM so only SIGKILL can end it.

### EX-N1 (NIT): the "planted real-home read" with no `HOME` never reaches the home seal, and the `~` branch is unreachable in a worker

- **Where:** `tests/test_agents_worker_seal.py::test_red_first_2_a_worker_that_could_read_the_real_home_refuses_to_start`
  (the `_without_home` case), `src/simcore/host/agent_worker.py::check_home` (its `expanded` branch)
- **Status:** open
- **Defect:** with `HOME` deleted the allowlist refuses first (`ENVIRONMENT`), which the test accepts; the README says
  so. With `HOME` present it is required to equal the cwd, and `os.path.expanduser("~")` returns `HOME` on POSIX when
  it is set, so the last check in `check_home` can never fire in a spawned worker; only the unit test with a hand-made
  `Surroundings` reaches it. The parametrized test also spawns two workers for each of the other two plants (`_refused`
  called twice).
- **Failure scenario:** none today; a reader counting "the real-home read is refused by the home seal" from the test's
  docstring overcounts it. Trigger: if part 3 lets `HOME` differ from the cwd, the `~` check becomes live and has no
  spawned test.
- **Fix (unverified):** say in the docstring that the missing-`HOME` plant is the allowlist's refusal; call `_refused`
  once per plant.

### EX-N2 (NIT): the `fd < 3` rule in `parse_args` has no test that reaches it

- **Where:** `src/simcore/host/agent_worker.py::parse_args`
- **Status:** open
- **Defect:** dropping `fd < 3` leaves every test green: `--fd 0` is still refused as `ARGV`, but by `adopt_channel`
  (descriptor 0 is `/dev/null`, not a socket). The parse rule and its message ("the channel's descriptor follows stdio")
  are unguarded.
- **Failure scenario:** the rule goes; a worker run with stderr a socket and `--fd 2` adopts its stderr as its channel.
- **Evidence:** mutation `if fd < 3 or ...` → `if ...`: 102 passed.
- **Fix (unverified):** a units case `parse_args(["--fd", "2", "--limits", "1,2,3"])` refused with the message matched.

### EX-N3 (NIT): `OneAgent` has no caller on the shipped path

- **Where:** `src/simcore/host/agent_worker.py::OneAgent`
- **Status:** open
- **Defect:** `main` builds no agent, so "one agent per worker" is proven on a class nothing in the worker uses.
  CLAUDE.md's "A fix ships with a caller" calls this capability, not a guard. The plan asked for this item now and the
  worker has nothing to build before part 3, so this is a trigger, not a fold.
- **Failure scenario:** part 3 builds its agent directly in `serve` or `main`; the `OneAgent` test stays green and
  nothing refuses a second agent.
- **Fix (unverified):** trigger part 3: build the agent through `OneAgent` in the worker and re-point the test at the
  spawned worker.

### EX-N4 (NIT): weak names and a leak check that cascades

- **Where:** `tests/test_agents_worker_units.py::test_the_worker_module_is_importable_without_maxim_or_a_latch`,
  `tests/conftest.py::_real_maxim_stays_off_the_test_process`
- **Status:** open
- **Defect:** the first test's name says "without maxim", but it asserts only that no latch is engaged (it can't assert
  more: the SEM bridge imports `maxim` in pytest's process). The autouse fixture's docstring says a leak "names the
  test that made it", but `sys.modules` keeps the leak, so every later test errors too.
- **Evidence:** a planted `import maxim.agents` in one test, run before `test_agents_worker_streams.py`: 17 passed,
  17 errors. The first error names the planting test, so the check works, but the report is noisy.
- **Fix (unverified):** rename the first test to what it checks; optionally have the fixture compare with the leak
  set before the test so only the first leaking test errors.

## Claims checked and holding

- Red-first test 2: removing `check_home` turns `_home_elsewhere` red; `_cache_elsewhere` and `_home_elsewhere` exit
  `REAL_HOME`; `_without_home` exits `ENVIRONMENT`, as the README says.
- The latch is up in a sealed worker and the pre-opened pair survives it (connect, spawn and family-less adoption
  refused); removing `engage_latch` turns the test red.
- Hard limits are set with soft equal to hard; a write past a 64 KiB `RLIMIT_FSIZE` fails with `EFBIG` and the worker
  lives; with `SIGXFSZ` at its default the test goes red, as the README says.
- The stderr burst test fails if the ring keeps the oldest bytes; a 1 MiB burst does not stall the channel.
- The host builds the environment from scratch and passes only coverage's variables; planting a key turns the test red.
- Coverage follows the child: measured in spawned workers (above).
- Per-NPC streams are Philox under `SeedSequence(seed, spawn_key=(1, npc word, stream key))`, keyed by identity; the
  `to_verify` plant, the shared-key and the `:` refusals each go red when their mechanism is removed.
- The import contracts hold, and the leak fixture does fire on a planted `maxim.agents` import.
- The exit test's pytest line passes apart from the export's missing `spikes/`; `lint_standards --base origin/main`
  was not run (no remote in the export).
