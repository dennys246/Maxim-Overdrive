# Delta 1: Wire integrity

Branch `phase1/agents-worker`, fold diff `a970b28e..e5ebdce1`, read in `<export>` (a `git archive` export of e5ebdce1,
without `spikes/`). Two interpreters:

- `<venv>/bin/python`, the branch worktree's venv. Its editable install puts the **worktree's** `src` on `sys.path`, so
  a spawned worker run with it imports the worktree's `simcore`, not `<export>`'s.
- `<export>/.xvenv`, a private venv built for this round. It has the same base Python 3.14 and two `.pth` files: the
  first puts `<export>/src` first, the second adds `<venv>`'s site-packages. `-s -P -c "import simcore"` prints
  `<export>/src/simcore/__init__.py`. Every spawn result below that relies on a plant was run with this interpreter,
  with `PYTHONDONTWRITEBYTECODE=1`, and restored afterwards with `git checkout .`.

Baseline: `tests/test_agents_worker_{seal,units,data,streams}.py` gave 130 passed (34 s) under `.xvenv`.

**Summary: of round 1's 7 findings, 4 are fixed and 3 deferred. New: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.**

## Round 1 findings: status read from the tree

| Id | Status | Evidence |
|---|---|---|
| WI-S1 | **fixed** | `maxim_overdrive.data.agents()` loads `data_dir() / "agents"`, and `tests/test_agents_worker_seal.py::LIMITS = agents().limits`, so every spawn test, `spawn_worker`'s included, runs with the shipped file's values. I planted `open_files: 64` in `data/agents/worker.yaml` and the seal suite still gave 58 passed: `test_the_limits_are_hard_soft_equal_to_hard` now asserts the loaded value, so a change to the file reaches a spawned worker instead of a literal. Residual, accepted under O19: no shipped code calls `agents()` yet. Its docstring names the consumer (`spawn_worker`'s `--limits`), and part 8 is that consumer. |
| WI-S2 | **fixed** | `test_a_worker_runs_the_code_under_test`, run from `<export>` with `<venv>` (whose install points at another checkout), goes red with both paths in its message (`…/agents-worker/src/simcore/__init__.py` ≠ `<export>/src/simcore/__init__.py`). Under `.xvenv` it passes. The plant that left round 1 green (`check_stdio(args.fd)` replaced with `pass`) now turns 5 tests red under `.xvenv`: stdin pipe, stdout, stderr, and the descriptor test at 3 and at 400. CI (`test.yml`, `nightly.yml`, `drift.yml`) and `remote_gate.py` each install `-e` from their own clone, so the test holds there. CLAUDE.md's new venv line and `prepush.sh`'s header say the same thing. The shipped-path half (a host run from an uninstalled checkout spawns workers that exit 1 and are read as crashes) was left to the author in round 1; it isn't addressed, and I don't hold it open. |
| WI-S3 | **fixed** (owner's ruling, 2026-12-22) | ATR-S10's check is a deferred checklist item under Precedence. Its two triggers are the store-side check, which lands with the first code that stores a body or home, and the save-side check, which lands with part 11 / step 9. The item cites `npcs_and_sem.md` §4.7 as the rule's owner. Part 2's state paragraph points to it. `AgentData`'s docstring is now conditional ("once enforced"), and `thought_budget.yaml`'s header says "values only". One present-tense remnant is left in `worker.yaml` (WI-D5). |
| WI-N1 | **fixed** | `agent_channel.md` §1 now reads "its argv (`--fd`, `--limits`)". |
| WI-N2 | checklist half **fixed**, §3 half **deferred** | The checklist bullet now says "Maxim's offline latch (`MAXIM_OFFLINE` is outside the allowlist, `agent_channel.md` §3)", which matches the code. §3 still doesn't name `COVERAGE_PROCESS_{CONFIG,START}` (admitted by name from the host) or `OS_ADDED`'s macOS name. Reason: §3 is an existing design doc with a word budget, and part 3 edits `agent_channel.md`. Trigger: part 3's edit of `agent_channel.md`, or earlier, any change to `ALLOWED_VARIABLES` or `OS_ADDED`. |
| WI-N3 | **deferred** | The exit-status vocabulary is still stated only in `WorkerRefusal`'s docstring. The fold widened the gap: `close` has a new outcome (WI-D2), and two members' comments no longer list all their causes (WI-D5). Reason: the mapping onto §11's `agent_failed` reasons is the host loop's decision. Trigger: part 8 (`agents-host`), when it maps `close`'s statuses and exceptions onto `hung`, `crashed`, `protocol` and `build`, and at the latest when it writes its first `agent_failed` line. |
| WI-N4 | **deferred** | The inventory still holds. `spawn_worker`, `Worker.close`, `exit_refusal` and `data.agents()` go to part 8, and `OneAgent` to part 3. `npc_stream` and `streams.yaml` still have no caller named in `agents_audit/audit.md` §3. The fold's DR-S5 text says only that the API change "waits on `npc_stream`'s first caller". `StderrRing.purge` clearing the ring is now tested (`test_a_purge_clears_the_stderr_ring`), but no part's row names the call (ATR-S6's behaviour is part 11's). Trigger: the first PR that calls `npc_stream` names its part in audit §3. For the ring, part 11 (`agents-restore`, ATR-S6). |

## Contracts the fold touches

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| `--limits` argv (§2, O254) | `worker_argv(fd, WorkerLimits)`, unchanged | `parse_args`: any positive int → `WorkerLimits` within `WORKER_LIMITS`, else `ARGV` | The host can only emit values inside the format, because `WorkerLimits` refuses the rest, so every host argv still parses. Tests: `test_limits_outside_the_worker_files_format_are_refused_before_any_seal`. |
| Limits data → spawn | test literal → `data.agents().limits` | seal tests now; part 8 later | WI-S1, fixed |
| Environment allowlist (§3) | `worker_environment`, unchanged values | `check_environment`: names only → names, `FIXED_VARIABLES` values, and a seed in `[1, HASH_SEED_MODULUS]` | One table on both sides, and `hash_seed`'s range `mod + 1` equals the checker's. No drift found. |
| Home variables (§3) | `HOME_VARIABLES`, now name → place | `check_home`: under the home → absolute and equal to its place | Same table on both sides. `spawn_worker` passes `prepare_home`'s resolved path as both env and cwd. |
| `WorkerRefusal` (code only, WI-N3) | the worker | `exit_refusal`, unchanged | The members are the same. STDIO, ENVIRONMENT and REAL_HOME have more causes, and two comments are stale (WI-D5). |
| `Worker.close` (Lifecycle, §2, §11) | `status` or kill+`wait()` → bounded waits, group kill, `WorkerOutlivedItsKill` | tests only (part 8 later) | WI-D1, WI-D2, WI-D3 |
| `StderrRing.join` (Call) | `join()` → `join(*, timeout_s) -> bool` | `close`, `_ended`, units test | Every caller is updated (grep). |
| `hash_seed` (Call) | any int → `TypeError` outside `[0, 2**53)` | `worker_environment`, tests | Tested with `True`, `-1`, `2**53` and `1.0`. |
| `RUN_SEED_LIMIT` (Call) | `streams` → `core.agent_data` | `streams`, `agent_channel` | There was no other reader of the old name (grep). |
| Clock import contract | `agents-step-path-has-no-clock` → `agents-clock-is-the-hosts` | `test_tooling_config`, `test_determinism`'s comment (updated), **`clock.py`'s docstring (not updated)** | WI-D4 |
| `agent-worker-is-run-not-imported` (new) | pyproject | `test_tooling_config` with a planted import | No `src/` importer (grep). Tests' drivers import it out of scope. |
| `lint_gates.GATES` | dict merge → `merged()` | `check_gates` | Same rows. A duplicate row now raises inside a tested function. |
| CLAUDE.md venv rule | "borrow `PYTHON=`" → "every worktree its own venv" | `prepush.sh` header, `remote_gate.py` (builds its own) | Consistent |

## New findings

### WI-D1. `agent_channel.md` §2, the owner of the spawn, no longer describes the call or the reap the code makes

- **Severity:** SHOULD-FIX
- **Where:** `docs/design/agent_channel.md` §2; `src/simcore/host/agent_channel.py::spawn_worker`, `::Worker.close`
- **Defect:** §2 gives the `Popen` call argument by argument and says the host "reaps with `wait()`". The fold adds
  `start_new_session=True`. It also changes the reap: a bounded wait, then SIGKILL to the worker's whole process
  group, then a second bounded wait. The group is killed again if stderr outlives the worker, and `close` raises
  `WorkerOutlivedItsKill` if stderr survives even that. None of this reached §2 or §11. The contract that part 8
  builds `hung` and restart on (§11: "is killed") now kills a group, not a process, and has an outcome that is
  neither a status nor `TimeoutExpired`. The owner section is silent on both. The spy test
  (`test_the_host_gives_a_worker_dev_null_for_stdin_and_stdout`) holds the code to `start_new_session`. Nothing holds
  the document to the code.
- **Failure scenario:** part 8 builds its ceiling-kill path from §2 and §11 and kills with `process.kill()`, or
  re-spawns in its own helper. A worker that forked (which `test_a_child_the_worker_forked_never_holds_its_close_open`
  shows is possible past the latch) then leaves a grandchild holding the old stderr pipe, and the restart leaks a
  process per crash. Or part 3, re-pointing the seal tests at §2's call, drops `start_new_session` from `_spawn`, and
  the fork test hangs until its 60 s bound.
- **Fix (unverified, a documentation edit):** in §2, add `start_new_session=True` to the call and replace "reaps with
  `wait()`" with "reaps with bounded waits, killing the worker's process group if it outlives them". This is close to
  word-neutral. Leave the exception's mapping to WI-D2.

### WI-D2. `WorkerOutlivedItsKill` has no handler and no reason in §11's closed vocabulary

- **Severity:** NIT (part 8 is the caller under O19; this extends WI-N3)
- **Where:** `src/simcore/host/agent_channel.py::WorkerOutlivedItsKill`, `::Worker.close`; `agent_channel.md` §11
  (`agent_failed.reasons: hung crashed protocol build`)
- **Defect:** `close` can now raise instead of returning a status. After the raise, the worker is reaped, but the
  drain thread (a daemon) and whatever escaped the group are still alive. No design text says which `agent_failed`
  reason this is (`crashed`? `protocol`?), or that the host must go on after it. Only a units test with a stub ring
  raises it (`test_close_kills_the_group_when_stderr_outlives_the_worker_and_raises_if_that_fails`).
- **Failure scenario:** part 8 calls `close` in its per-park ceiling path without catching it. A worker whose Maxim
  code (or a library) spawns a `setsid` helper that holds stderr then ends the host loop with a `RuntimeError`.
  That is the frozen world §11 forbids, triggered from inside a container that §12 admits is not a sandbox.
- **Fix (unverified):** defer with WI-N3 to part 8, so that its mapping row covers this exception and the leaked
  drain thread. Trigger: part 8's first caller of `close`.

### WI-D3. `close`'s claim that the killed group "can't yet name another process's group" fails in the case it raises for

- **Severity:** NIT
- **Where:** `src/simcore/host/agent_channel.py::Worker.close` (docstring), `::Worker._kill_group`
- **Defect:** In the stderr branch, both `killpg` calls run after `process.wait` has reaped the worker. Two cases:
  - stderr is held by a member of the worker's group: the group still exists and its id is reserved, so the claim
    holds.
  - the holder left the group (a new session, the case `WorkerOutlivedItsKill` names): group P may have no members
    left. POSIX then lets pid P be reused, and a new session or group leader with pid P makes P another group's id.

  The host spawns every worker with `start_new_session=True`, so the most likely reuser is another NPC's worker. The
  window is the join timeout, and pid reuse within it is improbable but not impossible on a busy Linux host after
  pid wrap. The docstring states it as impossible.
- **Failure scenario:** NPC A's worker exits and its `setsid` grandchild holds stderr. NPC B's worker is spawned with
  pid P in the meantime. `A.close()` then sends SIGKILL to NPC B's group, and B dies as `crashed` with no cause in
  its own ring.
- **Fix (unverified):** either reword the docstring ("only while the worker, or a child left in its group, lives"),
  or keep P reserved by not reaping first: wait with
  `os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT)`, kill the group while the zombie still holds P, and then reap.
  Not run here.

### WI-D4. `clock.py`'s docstring cites the contract the fold deleted

- **Severity:** NIT
- **Where:** `src/simcore/adapters/agents/clock.py` (module docstring, line 7)
- **Defect:** It still says "no other module of this package may import it (pyproject.toml,
  ``agents-step-path-has-no-clock``)". That contract no longer exists (grep finds it nowhere else outside round 1's
  reports). Its replacement, `agents-clock-is-the-hosts`, is stricter: only `simcore.host.agent_channel` may import
  the clock, from any package. The neighbouring comment in `test_determinism.py` was updated; this one was outside the
  fold's hunks.
- **Failure scenario:** part 6's author reads the clock module, sees that only "this package" is barred, imports
  `HOST_CLOCK` from `simcore.adapters.inference`, and meets an import-linter failure the docstring didn't predict.
  The decision to make (add an allowed importer, or have the host hand the clock in) then happens by accident.
- **Fix (verified by grep only):** replace the clause with "only the host's channel may import it (pyproject.toml,
  `agents-clock-is-the-hosts`)".

### WI-D5. Three texts still state more than the tree does

- **Severity:** NIT
- **Where:**
  - `data/agents/worker.yaml` (`file_size_bytes`'s trailing comment): "so that budget refuses first". Its
    provenance line was fixed ("which is to refuse a write first"), but the comment is still in the present tense
    about a check that ATR-S10 defers.
  - `src/simcore/host/agent_channel.py::WorkerRefusal.ENVIRONMENT`: the comment lists "a variable outside the
    allowlist, one missing, or a flag other than -s -P". It now also covers a fixed variable at another value and a
    hash seed outside `[1, 2**32 − 1]`.
  - `::WorkerRefusal.REAL_HOME`: "a home variable … outside the agent home". It now also covers an empty, relative or
    misplaced value inside the home.

  Because this enum is the vocabulary's only statement (WI-N3), its comments are the contract until part 8 moves it.
- **Failure scenario:** part 8 maps `ENVIRONMENT` to `build` on the reading "the host's allowlist was wrong". A
  `PYTHONHASHSEED` refusal is a run-seed bug in the host, and it is filed under a cause the comment doesn't list.
- **Fix (unverified, text only):** add "once checked (ATR-S10)" to the YAML comment, and widen each member's comment
  to its causes.

## Not findings, checked

- The worker now imports `simcore.core.agent_data` and `simcore.core.refusals` before it seals. `check_stdio` runs
  after those imports, and the fd-3 and fd-400 tests pass, so neither import leaves a descriptor open.
- Both sides of the seed and home tables come from one module (`agent_channel`), so host and worker can't drift.
- `open_descriptors` refuses an unreadable listing (`STDIO`) rather than answering empty (tested).
- After SIGKILL, the second `process.wait(timeout=timeout_s)` can still raise `subprocess.TimeoutExpired` for a
  process in uninterruptible sleep. That is bounded, as §11 asks, and only part 8 would see it, so it is folded into
  WI-D2's mapping.
