# Round 1: Trust boundary

Branch `phase1/agents-worker` at a970b28e, read in `<export>` (a `git archive` of the branch). Runs used
`<venv>/bin/python` (Python 3.14.6, pymaxim 1.3.5, macOS 26.5). `import simcore` resolved to `<export>/src` in the
test process. Every spawned worker had its HOME under a tmp directory in the review scratch area; no probe built a
router or made a network request.

**A note on method that matters to every reader who mutates an export.** A worker's environment is the allowlist, so
it carries no `PYTHONPATH`, and a worker started with `-m simcore.host.agent_worker` imports `simcore` through the
venv's editable-install `.pth`, which points at the branch's own worktree, not at the export. A mutation in the export
reaches the in-process tests but not the spawned workers. My probes therefore ran a `-c` driver that put
`<export>/src` first on `sys.path` and then called the worker's own `seal`, as the branch's tests do.

Baseline: `tests/test_agents_worker_seal.py`, `tests/test_agents_worker_units.py` and `tests/test_agents_worker_data.py`
pass (86 passed). Branch coverage of the four gate modules: the in-process run leaves `agent_worker.py` lines 86, 88,
99, 112-115 and 125 to the workers, and the workers' measurement leaves 74-75, 101, 141, 158, 193-198 and 225-231 to the
in-process run. Together they cover every line and branch. The other three modules are at 100% in process. Every public
symbol of the four modules has a row in `scripts/gate_rows_agents.py`.

## Findings

### TB-S1 (SHOULD-FIX): the stdio seal misses an inherited descriptor numbered at or above `open_files`

- **Where:** `src/simcore/host/agent_worker.py::check_stdio`
- **Defect:** the scan is `range(3, open_files)`, where `open_files` is the limit the worker is *about to* set, not
  the limit the descriptors were inherited under. A descriptor numbered at or above it isn't looked at, and lowering
  `RLIMIT_NOFILE` afterwards doesn't close it. The docstring says the check covers "every descriptor the hard limit
  allows", but the hard limit at check time is the inherited one (unlimited on macOS by default), not `open_files`.
- **Failure scenario:** a host with more than 256 descriptors open (a server holding client sockets, log files and the
  stderr pipes of other workers) spawns a worker through a path that doesn't close them. A later caller could pass
  `close_fds=False` or extend `pass_fds`. The worker seals, and keeps a host descriptor open through Maxim's whole
  life. The seal exists to catch exactly that (ATR-S1, "nothing of the host's reaches the worker").
- **Evidence:** I spawned the worker with one extra `/dev/null` descriptor `dup2`'d to 400 (with `open_files` 256).
  It sealed with status 0, and after the seal it reported `[400]` still open. The same plant at 200 is refused
  `STDIO` (67). The branch's test (`test_a_worker_holding_a_descriptor_beyond_stdio_and_its_channel_refuses_to_start`)
  opens its extra descriptor with `os.open`, which takes the lowest free number, so the test never reaches the hole.
- **Fix (verified on macOS only):** list the open descriptors rather than scan a range, for example
  `sorted(int(n) for n in os.listdir("/dev/fd"))`, filtered through `_is_open`, which drops the descriptor the listing
  itself used. With that change the 400 and 200 plants are both refused `STDIO`, a clean worker still seals, and
  `tests/test_agents_worker_units.py` passes (30). Not run on Linux, where `/dev/fd` is `/proc/self/fd`. The planted
  test should use a high descriptor number (`dup2` above `open_files`).
- **Status:** open

### TB-S2 (SHOULD-FIX): the home seal accepts empty and relative values, and an empty `TMPDIR` sends temporary files to `/tmp`

- **Where:** `src/simcore/host/agent_worker.py::check_home`
- **Defect:** each value is judged as `Path(value).resolve()`, which reads an empty or relative string against the
  current directory, and the current directory *is* the agent home. So `""`, `"."` and `"tmp"` all pass. But the
  libraries that read these variables don't treat them that way:
  - `tempfile` skips an empty `TMPDIR` and falls back to `/tmp`.
  - A relative value means a different place once anything changes the directory.
- **Failure scenario:** a host regression builds `TMPDIR=""`, perhaps from a missing setting or an f-string with an
  empty part. The worker seals, and every `tempfile` user in Maxim or numpy writes to the machine-wide `/tmp`,
  outside the agent home and its byte budget. With relative values, one `os.chdir` anywhere in Maxim moves `HOME`
  and `XDG_*` out of the home after the seal has passed.
- **Evidence:** a planted `TMPDIR=""` sealed (status 0), and `tempfile.gettempdir()` in the sealed worker returned
  `/tmp`. With all six home variables relative (`HOME="."` and so on) the worker sealed, and after `os.chdir("/")`,
  `~` led to `/`. A `HOME` that is a symlink to the agent home sealed, which is correct. A symlink out of the home is
  refused (`resolve` follows it).
- **Fix (unverified):** refuse any home variable that isn't an absolute path (`Path(v).is_absolute()`, which is false
  for `""`) before resolving it, with `REAL_HOME`. Add a test per plant.
- **Status:** open

### TB-S3 (SHOULD-FIX): the environment seal checks names only, so a `PATH` into the agent home and `PYTHONHASHSEED=0` both pass

- **Where:** `src/simcore/host/agent_worker.py::check_environment`
- **Defect:** §3 fixes values as well as names: the thread pins `=1`, `LANG=C.UTF-8`, a minimal `PATH`, and
  `PYTHONHASHSEED` per `boundaries.md` §6.3, which is never 0. The worker compares names alone, so the seal described
  as "checks its environment is §3's allowlist" holds only half of §3. `PATH` matters most. §2 runs the worker `-P`
  precisely because the model can write the agent home, and the same reasoning applies to a `PATH` entry there.
  Anything that runs a program by name (a library that runs `git`, `ctypes.util.find_library`'s helpers on Linux)
  would run a binary the model wrote.
- **Failure scenario:** a later change, perhaps to "fix" a tool missing on some machine, makes the host pass the
  host's `PATH` or adds the agent home's `bin/` to it. The worker, which is the second line and exists to catch the
  host getting §3 wrong, seals anyway. Separately, `PYTHONHASHSEED=0` or `random` seals too and turns off the seeded
  hashing the replay tiers depend on (Determinism lens's to weigh).
- **Evidence:** a planted `PATH=<agent home>:/usr/bin` sealed (status 0, and the worker reported that `PATH`).
  `OMP_NUM_THREADS=64` with `PYTHONHASHSEED=0` sealed, and `sys.flags.hash_randomization` reported 0. The host side
  is right (`test_the_host_builds_the_allowlist_and_takes_only_coverages_variables_by_name`), but no test pins any
  value the *worker* accepts.
- **Fix (unverified):** compare `FIXED_VARIABLES` exactly, and hold `PYTHONHASHSEED` to a whole number from 1 to
  `HASH_SEED_MODULUS`, refusing with `ENVIRONMENT`. Add a test per plant.
- **Status:** open

### TB-S4 (SHOULD-FIX): `--limits` accepts values the format refuses, and a tiny `nofile` crashes untyped

- **Where:** `src/simcore/host/agent_worker.py::parse_args`
- **Defect:** the argv gate's rule for the limits is "each is at least 1". The format's rule
  (`simcore.core.agent_data.WORKER_LIMITS`, which `WorkerLimits` applies) is 64 to 65536 descriptors, 1 MiB to 1 TiB
  of file size, and 256 MiB to 1 TiB of address space. Two spellings of one rule, and the gate's is the looser.
- **Failure scenario:** `--limits 3,1,1` passes the gate, sets `RLIMIT_NOFILE=3`, and the worker then dies inside
  `import maxim` with `OSError: [Errno 24] Too many open files`. That is exit status 1, which the host reads as a crash,
  not a refusal. `--limits 4,4096,1` seals, status 0, leaving a worker with four descriptors and a 4 KiB file-size
  cap. The gate row says `parse_args` "meets"; it meets the shape rule but not the range.
- **Evidence:** both runs above, through the sealed driver.
- **Fix (verified):** build `WorkerLimits(nofile, fsize, as)` inside `parse_args` and map its `Refused` to `ARGV`.
  With that change both plants exit `ARGV` (64) with the format's message, and `tests/test_agents_worker_units.py`
  passes. The existing argv test cases `1,2,3` and `1,1,1` would then be refused for range rather than for the fd.
  Each needs its own case.
- **Status:** open

### TB-N1 (NIT): coverage's variables are admitted with any value, and coverage runs before the seal

- **Where:** `src/simcore/host/agent_channel.py::worker_environment`, `src/simcore/host/agent_worker.py::check_environment`
- **Defect:** `COVERAGE_PROCESS_START` and `COVERAGE_PROCESS_CONFIG` pass from the host's environment to the worker by
  name, with no check on their values. The venv's `a1_coverage.pth` acts on either one at interpreter start, before
  `seal` runs:
  - it reads the config file the value names, which may be under the real home;
  - it honours that config's `data_file`, which is outside the agent home in the gate;
  - it honours that config's `plugins`, which are imports of named modules.

  The seal can't see any of this. In tests that's the purpose (ST-S2). On the shipped path, `spawn_worker` forwards
  the variables from whatever `inherited` its caller passes, and the test helper passes `os.environ`.
- **Failure scenario:** a developer who has `COVERAGE_PROCESS_START` exported plays the game from the dev venv.
  Every NPC worker runs coverage before its seal, reads a host-chosen config and writes data files outside its home.
  The attacker here would be whoever controls the host's environment, so this is a seal-claim gap rather than an
  escalation.
- **Evidence:** a planted `COVERAGE_PROCESS_START=/nonexistent/whatever.toml` printed coverage's `ConfigError`
  traceback from the `.pth`, before the seal, and the worker then sealed with status 0.
- **Fix (unverified):** none designed here. Trigger: part 8's production caller of `spawn_worker`, which decides what
  `inherited` holds.
- **Status:** open

### TB-N2 (NIT): the stderr check can't tell the host's own stderr from the host's pipe

- **Where:** `src/simcore/host/agent_worker.py::check_stdio`
- **Defect:** the check is `S_ISFIFO(fstat(2))`, but its message and the test name say "stderr is not the host's
  pipe". A worker that *inherits* the host's stderr, when that stderr is itself a pipe (`game | tee log`, CI, an IDE
  runner), passes. ATR-S1 is then kept by `spawn_worker`'s `stderr=PIPE` alone. A test does cover that: the
  `StderrRing` thread would fail on `None`, and the thread-exception warning is an error.
- **Evidence:** a worker spawned with `stderr=None` under a host whose stderr was a pipe sealed and reported
  `sealed with host stderr`.
- **Fix (unverified):** either say in the docstring and message that the check is "stderr is a pipe", or find a way
  to tell the two apart. Reviewer's trigger: part 3, when the worker first writes to stderr on purpose.
- **Status:** open

### TB-N3 (NIT): adoption accepts any `AF_UNIX` stream socket, not only a socketpair end

- **Where:** `src/simcore/host/agent_worker.py::adopt_channel`
- **Defect:** the error message says "one end of a stream socketpair", but the check is family and type alone. A
  socket connected to a named listener (an agent socket, a display server) would be adopted as the channel. A
  socketpair end has an unnamed peer, so `getpeername()` would tell them apart (unverified).
- **Failure scenario:** a wrong `--fd` that lands on an inherited named `AF_UNIX` connection. Today `close_fds=True`
  and the host's own argv prevent this.
- **Status:** open

## Checked and found holding

- **Secrets.** `ANTHROPIC_API_KEY` is dropped by the host (`worker_environment` takes nothing from `inherited` but
  coverage's two names) and refused `ENVIRONMENT` by the worker when planted; I reran the plant and it was refused.
  `MAXIM_OFFLINE`, `TZ`, `PYTHONPATH`, `LD_PRELOAD` and `PYTHONSTARTUP` are refused too. Note that
  `PYTHONPATH`, `LD_PRELOAD` and `PYTHONSTARTUP` act at interpreter start, before the check runs. For variables the
  interpreter reads itself, the worker's check is a detector; the host's allowlist is what prevents them.
- **`__CF_USER_TEXT_ENCODING`.** It is admitted on `darwin` alone, by name, with any value. CoreFoundation's
  encoding and the uid are no secret, and nothing in the worker reads the variable. No hole.
- **Interpreter-added variables fail closed.** With an invalid `LANG` on macOS, Python's locale coercion (PEP 538)
  adds `LC_CTYPE`, and the worker refuses `ENVIRONMENT`. That is refused, not admitted.
- **The real home.** A missing `HOME` is refused by the allowlist. A `HOME` or `XDG_CACHE_HOME` outside the home, or
  a symlink out of it, is refused `REAL_HOME`. (Empty and relative values are TB-S2.)
- **Flags.** `-s` alone, `-P` alone, `-E` and `-I` are refused.
- **Limits.** In the sealed worker, soft equals hard for `RLIMIT_NOFILE` and `RLIMIT_FSIZE`. `RLIMIT_AS` on macOS is
  the recorded known gap (`known_gaps/real-npcs-run-on-macos-and-linux-only.md`).
- **The latch.** Nothing of Maxim's is in `sys.modules` before the seal: importing the worker brings in `numpy`
  (through `simcore.core`) and no `maxim`. The latch refuses connect, spawn and family-less adoption, and the
  pre-opened pair survives it (the branch's test, rerun green). A `ModuleNotFoundError` for `maxim` would exit 1, read
  as a crash rather than `LATCH`; that is acceptable under "anything else is a crash".
- **`data/agents/` gates.** Twenty-four plants, every one refused with a typed code:
  - a bool, a float or a string limit: `not_int`;
  - a repeated YAML key, or a repeated stream name: `duplicate_key`;
  - an extra field, an extra provenance entry, or an extra key inside a provenance record: `unknown_field`;
  - an empty `source`: `bad_text`;
  - an unknown tag: `unknown_kind`;
  - no version, or version 2: `bad_version`;
  - a limit over its range, or a stream key that is negative or 2^63: `out_of_range`;
  - a stream name with `:`, outer spaces, a tab, or an integer: `bad_identity_key`;
  - two streams sharing a key: `duplicate_id`;
  - an extra field in a stream, or a YAML anchor reused as an unknown key: `unknown_field`.

  `StreamKeys.key` refuses `"a:b"`, `3` and `None` as `bad_identity_key`. A hand-built `WorkerLimits(True, …)` is
  refused. A continuation body equal to the home budget is accepted, which matches the `>` rule as written.
