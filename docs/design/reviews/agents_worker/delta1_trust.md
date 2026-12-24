# Delta 1: Trust boundary

Read: the fold diff a970b28e..e5ebdce1, in `<export>` (a one-commit export of e5ebdce1). Runs used `<venv>/bin/python`
(Python 3.14, macOS). Every spawned worker had its HOME under a tmp directory in the review scratch area. No probe built
a router or made a network request.

**Method.** A spawned worker imports `simcore` from the venv's install, not from the export. My probes ran a `-c`
driver that put `<export>/src` first on `sys.path` by **absolute** path, then called the worker's own `seal`. Each probe
also had the worker send back `simcore.__file__`, which named `<export>/src`.

My first probe batch passed the export path as a relative path. The worker's cwd is the agent home, so that path did
not resolve and those workers imported the venv's checkout. That checkout is at the same commit, so the results
matched, but I reran every probe below with the absolute path, and every result in this report comes from that rerun.
In the export, `tests/test_agents_worker_seal.py::test_a_worker_runs_the_code_under_test` fails, as it should when the
venv belongs to another checkout. That is WI-S2's new guard working. The other 94 tests in the two worker test files
pass.

## Round 1 findings: status

| Finding | Status | Read from the tree |
|---|---|---|
| TB-S1 | **fixed** | `check_stdio` now judges `open_descriptors()`, the `/dev/fd` listing. I reran my plant: a `/dev/null` `dup2`'d to 400, above the 256 limit, is refused `STDIO` (67) with `[400]` named. The plant at 200 is refused too. The branch's test is parametrized `[3, 400]` and places the descriptor at or above `lowest` (`_descriptor_at_least`), so it reaches the hole. An unreadable listing is a refusal (`test_descriptors_that_cannot_be_listed_are_a_refusal`). Linux's `/proc/self/fd` path was not run here (macOS only). |
| TB-S2 | **fixed** as filed. The fold introduced a regression, **TB-D1** below. | I reran my plants. `TMPDIR=""` is refused `REAL_HOME` (66). All six variables relative, `HOME="."`, and `TMPDIR` set to the home rather than `tmp` are each refused 66. A `HOME` that is a symlink to the agent home still seals, which is correct. |
| TB-S3 | **fixed** | I reran my plants. `PATH=<home>:/usr/bin` is refused `ENVIRONMENT` (65) as "not at their fixed values: ['PATH']". `OMP_NUM_THREADS=64` is refused 65. `PYTHONHASHSEED=0` with every other variable right is refused 65. `PATH="/usr/bin:/bin:"` (a trailing colon) is refused 65. |
| TB-S4 | **fixed** | `parse_args` builds `WorkerLimits` and maps `Refused` to `ARGV`. I reran my plants: `3,1,1` and `4,4096,1` are refused 64 with the format's message. I added eight more cases. `63`, `65537`, `0,0,0`, an address space of 2^40+1 and an address space of `999999999999999999` are each refused 64. `64,1048576,268435456`, the format's floor, seals. No value crashed. |
| TB-N1 | **deferred** (reviewer's) | Unchanged: coverage's variables are still admitted with any value, and coverage still runs before the seal. My plant (`COVERAGE_PROCESS_START=/nonexistent/...`) still sealed, status 0. Reason: only the production caller decides what `inherited` holds. Trigger: part 8's production caller of `spawn_worker`, or any change to `worker_environment`'s inherited names. |
| TB-N2 | **fixed** (the first of my two proposed fixes) | The message is now "stderr is not a pipe", and the docstring says a pipe is all the worker can see. My plant (a worker inheriting a host stderr that is a pipe) still seals, which now matches what the check claims. |
| TB-N3 | **deferred** (reviewer's) | `adopt_channel` is unchanged and still accepts any `AF_UNIX` stream socket. Reason: `close_fds=True` and the host's own argv prevent a wrong `--fd` today, and the new `open_descriptors` refuses any extra inherited descriptor anyway, so a named `AF_UNIX` connection can't sit beside the channel. Trigger: part 3, when the channel's adoption is first exercised by the codec, or any change to `spawn_worker`'s `close_fds` or `pass_fds`. |

## New findings in the fold

### TB-D1 (SHOULD-FIX): `check_home` now seals a home variable whose place in the home is a symlink out of the home. Round 1's code refused it.

- **Where:** `src/simcore/host/agent_worker.py::check_home`
- **Defect:** the fold replaced "the resolved value lies inside the home" (`Path(v).resolve().is_relative_to(home)`)
  with "the value resolves to the same place as `home / rel`" (`value.resolve() == (home / rel).resolve()`). Both
  sides follow symlinks. If `<home>/tmp` or `<home>/.cache` is itself a symlink to a directory outside the home, then
  the host's correct value `TMPDIR=<home>/tmp` resolves to the outside directory, and so does the expected place. The
  two are equal and the check passes. The new rule no longer says anything about where the variable leads, only that
  the host spelled it as §3 does. That is the host's half, already tested on the host side. The worker's half, ATR-B2
  ("no default path of Maxim's or a library's reaches the account's real home"), was what round 1's
  `is_relative_to` held, and the fold dropped it. `prepare_home` doesn't catch it either: `mkdir(exist_ok=True)` on a
  symlink to an existing directory succeeds silently.
- **Failure scenario:** agent homes persist and are loaded again (§12 speaks of "a home a later load trusts"), and
  the model can write its home (§2). A home that carries `.cache -> <real home>/.cache` comes from:
  - a previous run's worker;
  - a save restored from elsewhere;
  - a future home import.

  Its next worker then seals with status 0, and `XDG_CACHE_HOME` and `HF_HOME` (`.cache/huggingface`) write into the
  account's real cache. A `tmp` symlinked out sends every `tempfile` user outside the agent home and its byte budget,
  which is the same outcome TB-S2 was filed for, reached another way. §12 concedes that a *running* hostile worker
  can do anything the user can. But this seal runs at start to catch persisted state, and round 1's code caught this
  case.
- **Evidence:**
  - At e5ebdce1, with `<home>/tmp` and `<home>/.cache` replaced by symlinks to a directory outside the home and the
    environment the host builds, the worker seals (status 0). The sealed worker reports that `tempfile.gettempdir()`
    is `<home>/tmp` and that `realpath($XDG_CACHE_HOME)` is the outside directory.
  - The same plant against round 1's export (a970b28e) is refused `REAL_HOME` (66): "XDG_CACHE_HOME is outside the
    agent home".
  - My round 1 report listed "a symlink out of it, is refused `REAL_HOME`" under "Checked and found holding". No test
    held that property, so the fold's deletion-proof pass couldn't see it go.
- **Fix (verified):** keep both conditions. The variable is absolute, it resolves to `(home / rel).resolve()`, and that
  resolution lies inside the home:
  `if not value.is_absolute() or value.resolve() != (home / rel).resolve() or not value.resolve().is_relative_to(home)`.
  With that change in `<export>`:
  - the symlink-out plant is refused 66;
  - a `HOME` symlinked to the agent home still seals;
  - every TB-S2 plant is still refused;
  - `tests/test_agents_worker_units.py` passes (37).

  Add a seal test that replaces `<home>/tmp` with a symlink to `tmp_path / "out"` and expects `REAL_HOME`. That test
  goes red without the `is_relative_to` clause; I watched the plant go from refused to sealed. The patch was reverted
  in `<export>`.

### TB-D2 (NIT): one run-seed rule, two exception types

- **Where:** `src/simcore/host/agent_channel.py::hash_seed` and `src/simcore/adapters/agents/streams.py::npc_stream`
- **Defect:** both enforce the same rule, a whole number below `RUN_SEED_LIMIT`, now shared as one constant. But
  `hash_seed` raises `TypeError` for every miss, including `-1` and `2**53`, which are range errors. `npc_stream`
  raises `Refused(OUT_OF_RANGE)` for the same values.
- **Failure scenario:** a future host path that validates a run seed from a save or a log header, and catches
  `Refused` as the streams do, lets an out-of-range seed escape as `TypeError` from `spawn_worker`. Today nothing
  crashes: `spawn_worker` builds the environment inside its `try`, so the socketpair is closed, and every caller passes
  the host's own value. The docstring's "a programming error" is a defensible reading.
- **Fix (unverified):** either raise `ValueError` for the range half, or have both sites share one checker. The author
  chooses.

## Checked in the fold and found holding

- **`open_descriptors`:**
  - Names are filtered by `str.isdigit` before `int`, so a non-numeric entry is skipped, and the kernel's listing
    names only descriptors.
  - The listing's own descriptor is closed by the time each one is checked, so `_is_open` drops it.
  - A listing that fails is a `STDIO` refusal, never an empty list. On a Linux without `/proc` that refuses every
    worker, which fails closed.
  - On macOS, `/dev/fd` named the descriptor at 400 (above the soft limit the worker was about to set), so the listing
    is not bounded by the limit.
  - Linux was not run here.
- **`check_home` path spellings:**
  - A trailing slash on `HOME` seals: it normalizes to the same path, which is correct.
  - `TMPDIR=<home>/.cache/../tmp` seals: `resolve` follows the OS's own `..`-after-symlink semantics, so the check
    and the libraries agree.
  - `TMPDIR` set to the home itself is refused, so the exact-place rule is stricter than round 1's.
- **`PYTHONHASHSEED`:**
  - `""`, `"+7"`, `" 7"`, `"0"` and `"random"` (not ASCII digits) are refused 65.
  - `"0007"`, `"01"` and `"4294967295"` seal. The interpreter reads them as the same whole number, and
    `hash_randomization` is 1.
  - `"4294967296"`, `"-1"`, `"7 "` and an Arabic-Indic digit are refused by the interpreter itself before any Python
    code runs (`Fatal Python error: config_init_hash_seed`, status 1). The worker's check can't reach them in a
    spawned worker. The unit test's comment says so, and the host never builds them (`hash_seed` yields
    1..4294967295).
- **Fixed values:**
  - `PATH` with a trailing colon is refused by the exact comparison.
  - `LANG=C.utf8` is refused, because CPython's PEP 538 coercion adds `LC_CTYPE`, which the allowlist refuses.
  - `ANTHROPIC_API_KEY` planted is still refused 65.
- **`parse_args`:**
  - The 18-digit word cap keeps every value an exact int.
  - `WorkerLimits` raises only `Refused` for out-of-range ints, and `parse_args` maps it to `ARGV`.
  - `fd < 3` is still refused before the limits are judged, so the `--fd 0 --limits 1,2,3` case tests the descriptor
    rule and not the range.
- **`spawn_worker`'s new `start_new_session` and `_kill_group`:** these are in the Concurrency reader's lens. Through
  mine, a new session detaches the worker from the host's controlling terminal, which narrows what it can reach, and
  `killpg` is sent only to the worker's own pid-numbered group.
