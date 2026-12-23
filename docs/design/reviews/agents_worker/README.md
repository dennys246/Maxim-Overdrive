# Agent line part 2: the worker process, sealed and measured

The code review of part 2 (`docs/plans/next_steps/agents_2_worker.md`). An NPC worker starts sealed (its
environment, its stdio, its limits, Maxim's offline latch) on POSIX and refuses elsewhere, with a test that proves
each seal. Lenses: Executor, Architecture, Wire integrity, Concurrency and lanes, Trust boundary, and Determinism and
replay. Each reader works on its own, only in a `git archive` export of the branch that leaves out `spikes/specgen1b`,
`runs/` and `labels`, and reports verbatim in `round1_<lens>.md`. Reviewers, not the author, set every status (O25).

## The stop rule (`docs/plans/next_steps/rules.md`, written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, folded or left, recorded with its reviewer's trigger. It becomes a backlog row only if
  it is a rule waiting for a check (O80).

## For the Architecture reader: where the brief and the tree differ (O253)

The brief puts the worker in `simcore.adapters.agents` and makes that package the second `maxim` importer. Part 0's
merged contract (`agent_channel.md` §1, `boundaries.md` §3, O242) puts the spawn in `simcore.host.agent_channel` and
the entry in `simcore.host.agent_worker`, which is the `maxim` importer. It makes `simcore.adapters.agents` a second
sealed set, which can hold neither. The owner ruled for the tree (O253). So:

- `src/simcore/host/agent_channel.py` and `agent_worker.py` are new. Both are input gates (`lint_inputs.INPUT_GATES`),
  since §1 calls both gates.
- `src/simcore/adapters/agents/` holds `clock.py` (the injected host wall clock, the one module the sealed set leaves
  out) and `streams.py` (the per-NPC Philox streams). Two import contracts hold it.
- `data/agents/`'s gate is `src/simcore/adapters/agent_files.py`, outside the sealed package, because the sealed set
  bans `yaml` and `pathlib`. Its formats are `src/simcore/core/agent_data.py`.
- The gate rows are `scripts/gate_rows_agents.py`, merged by `scripts/lint_gates.py` (outside the brief's list). The
  coordinator asked that `gate_rows.py` never grow, and `lint_gates.py` is its only reader.

## Ruled before round 1

- **How the worker learns its limits** (agent_channel.md §2, §3): §2's argv was `--fd <n>` alone, §3's environment a
  closed list, so the worker had no channel for its rlimits before its first frame. The owner accepted one more argv
  field, `--limits <nofile>,<fsize>,<as>`, as O254; §2 carries it in place.

## Evidence run for this part

- **Red-first test 2**: before `check_home` existed, the two planted homes outside the agent home started a worker
  that exited 0 (red). With the check they exit `REAL_HOME`. With no `HOME` at all, the allowlist refuses first
  (`ENVIRONMENT`).
- **Proof by deletion** (each plant restored after): no stdio check, no allowlist check, no latch, soft limits only, a
  second agent allowed, streams numbered by order, the host leaking a key, and stderr drained only at close each turn
  their tests red. Deleting the worker's `SIGXFSZ` ignore turned nothing red: CPython ignores it at start. Planting the
  default action did (status −25, killed).
- **Coverage follows the child**: with coverage's `patch = ["subprocess"]`, `agent_worker.py` is measured in the
  spawned workers. A worker whose file-size limit is 1 MiB (the format's least) cuts its own coverage file, which
  comes out malformed, so that one test runs unmeasured.

## Round 1 (on a970b28e): 0 BLOCKER, 22 SHOULD-FIX, 28 NIT

Six readers; their reports are `round1_<lens>.md`, verbatim. Round 1 ran on a tree green on the fast suite but not
gated, on the coordinator's instruction (gate once, on the head handed over), which `docs/code_review.md` step 1
contradicts; the coordinator corrected it, so the fold commit is gated before the delta round. Two notes on how the
readers ran. Their export left out all of `spikes/`, so the determinism and isolation tests that require `spikes/`
failed there, and only there. A spawned worker imports `simcore` from the venv's install, not from an export (`-s -P`,
no `PYTHONPATH`), so a mutation to `agent_worker.py` reached a worker only in readers who built a venv of their own
(Executor, Trust). That fact is WI-S2's finding and is folded as a test.

### What the author folded (claims; the delta round sets each status)

| Finding | Fold |
|---|---|
| TB-S1, CL-S3, EX-S1 | `check_stdio` lists `/dev/fd` (`open_descriptors`), so a descriptor at any number is refused; test at fd 400 |
| TB-S2 | each home variable must be absolute and equal to its place under the home; empty, relative and `/tmp` tested |
| TB-S3 | the fixed variables' values and the hash seed's range are checked; `PATH`, seed 0, threads and `LANG` tested |
| TB-S4 | `parse_args` builds `WorkerLimits`, so limits outside `worker.yaml`'s format are `ARGV`; three plants tested |
| EX-S2 | a worker with a stdin pipe is refused `STDIO`; the host's `Popen` arguments are read by a spy test |
| CL-S1 | workers run in their own session; `close` kills the group when the worker hangs, or when its stderr outlives it, and every wait is bounded, ending in `WorkerOutlivedItsKill`; a `libc.fork` grandchild is tested. The group is killed only while it has a member, so its id can't name another group |
| CL-S2, EX-S3 | the hung-worker test runs `close` on a bounded thread, asserts `-SIGKILL`, and kills the group if it fails |
| WI-S1, AR-N6 | `maxim_overdrive.data.agents()` loads `data/agents/`; every spawn test uses its limits |
| WI-S2 | `test_a_worker_runs_the_code_under_test`: a venv installed from another checkout now fails loudly |
| WI-S3 | the texts that called the home budget enforced now say it ships as values; its check is a checklist item with two triggers (owner, 2026-12-22) |
| DR-S1 | `Philox` joins `SEEDED_CONSTRUCTORS`; an unseeded one in the streams is refused (tested) |
| DR-S2, AR-S2, AR-S3 | contract `agents-clock-is-the-hosts` (protected, the channel alone may import the clock) replaces the step path's no-clock contract; plants in a subpackage, the host's server and the protocol each break it |
| DR-S3 | the first draws of one stream, raw and as doubles, and one NPC word are pinned |
| DR-S4 | CLAUDE.md's rule links §3.4 instead of restating it, and names the streams test as a guard |
| DR-S5 | `streams.yaml` no longer claims tick and sensor keying; the API change waits on `npc_stream`'s first caller |
| AR-S1 | the merge is `lint_gates.merged`, tested with a duplicate row |
| AR-S4 | contract `agent-worker-is-run-not-imported` (protected, no importer); a planted import in the server breaks it |
| CL-N1, CL-N3, CL-N4, DR-N3, EX-N2, AR-N2, AR-N3, WI-N1, TB-N2 | folded: the drain's failure ends the worker; the burst read loops; the close test cleans up; `hash_seed` refuses a bad run seed (one `RUN_SEED_LIMIT`, in `agent_data`); `--fd 2` tested; the two stale importer texts; §8.1's row; §1's argv; stderr's message |

Every other NIT is left for its reviewer to defer with a trigger. WI-N2's §3 sentence and TB-N1 (coverage's values)
belong to part 3, which edits `agent_channel.md`, and part 8's production caller.

### Proof by deletion of the folds

Each fold, broken, turned its test red, and each break was restored: stdio scanned as a range, stdin unchecked,
relative homes admitted, fixed values unchecked, the hash seed unchecked, limits outside the format, the group never
killed, no session of its own, a hung worker not killed, and a drain that can't start leaving its worker. A changed
agent namespace turns the pinned draws red, and dropping `Philox` from the seeded set turns its test red.

### The gate on the fold (20e3d020): failed, then fixed

The mini's gate failed 2 of 10,673 tests. Both failures were the fold's. The fd-400 test couldn't open its descriptor:
the gate's shell starts pytest at a soft open-files limit of 256 (hard unlimited), which this Mac's shell didn't, so
`F_DUPFD` at 400 failed with `EINVAL`. `_spawn` had already opened its socketpair, so both ends leaked, and a bodies
test on the same pytest worker then failed on their `ResourceWarning`. The test now raises its own soft limit within
the hard one, and restores it after; `_spawn` opens the extra descriptor before the pair. Under `ulimit -Sn 256`, the
fold's version fails and the fix passes.

## Delta 1 (on e5ebdce1)

Six readers, one per lens, read round 1's fold and set each round 1 finding's status from the tree; their reports are
`delta1_<lens>.md`. Every round 1 SHOULD-FIX was set `fixed` by its reader. The NITs not folded were set `deferred` with
a trigger by their readers, as each report's status table records.

The delta found 8 SHOULD-FIX and 16 NIT, no BLOCKER. The middle column is the author's claim, not a status: a
status-only pass, in which the six delta readers each read the fold commit's diff and set statuses without a new review
(O25), sets them in its own section below.

| Finding | Author's claim | Fold or trigger |
|---|---|---|
| TB-D1 SF | fixed | `check_home` again refuses a home variable whose directory resolves out of the home (round 1's equality check had let a symlinked directory seal); test parametrized over `tmp` and `.config` |
| WI-D1 SF | fixed | `agent_channel.md` §2 states `start_new_session=True`, `--limits` and the bounded reap |
| EX-D1, CL-D2 SF; WI-D3 | fixed | `Worker.close` kills the group only before the reap, while the pid is reserved; a unit test pins the order of join, kill, join, wait |
| CL-D1 SF | fixed | `_kill_group` tolerates `PermissionError` (macOS's answer for a group with only a zombie) |
| CL-D3 SF | deferred | part 8 ends worker groups at the host's shutdown (`checklists.md`) |
| DR-D1 SF, AR-D1 | deferred | the clock reached through the channel; trigger: the channel's first clock import (`checklists.md`) |
| DR-D2 SF | fixed | the shipped stream keys are pinned, so renumbering one turns the test red |
| DR-D3 | fixed | `test_one_npcs_first_draws_are_pinned` is named in CLAUDE.md's guard list |
| DR-D4, TB-D2 | partly fixed | `RUN_SEED_LIMIT` moved; the out-of-range `TypeError` is kept (one rule, two exception types) |
| DR-D5 | deferred | `npc_stream`'s first caller pins the distribution it draws (`checklists.md`) |
| WI-D2 | deferred | part 8 handles `WorkerOutlivedItsKill` (`checklists.md`) |
| WI-D4, WI-D5, AR-D3, AR-D4, CL-D4, CL-D5, CL-D6, EX-D2 | fixed | the clock docstring cites the live contract; the overstated texts point at the checklist item; the drain failure closes stderr; `_closed_within` reports the failure it caught; `TimeoutExpired` documented |
| AR-D2 | not folded | the worker imports `agent_data` (and numpy) before its seals; the seals check the process, not what it loaded |

### Proof by deletion of the delta folds

Each was red with its fold removed and green with it back: a home directory linking out admitted (2 failed), the group
killed after the reap (1 failed), `EPERM` treated as a failure (1 failed), a drain failure leaving stderr open (1
failed), a shipped stream key renumbered. No worker process outlived the runs.

## Status pass (on 2e64fe9f)

The fold failed the mini's gate once, at 99.99% coverage: CL-D4's `is not None` check had no false branch, and
2e64fe9f replaced it with `with process:`. The gate then passed on 2e64fe9f. The six delta readers each read the fold's
diff (e5ebdce1..2e64fe9f) in an export and set statuses only, with no new review; their tables are
`status_d1_<lens>.md`.

| Status (reviewer's) | Findings |
|---|---|
| fixed (14) | EX-D1, EX-D2, AR-D3, AR-D4, WI-D1, WI-D3, WI-D4, CL-D1, CL-D4, CL-D5, CL-D6, TB-D1, DR-D2, DR-D3 |
| deferred (6) | AR-D1, AR-D2, WI-D2, CL-D3, DR-D1, DR-D5 |
| rejected (1) | TB-D2 |
| open (3) | CL-D2 (half: the kill now precedes the reap; a slow drain still kills a clean worker), WI-D5, DR-D4 |

Two readers checked a fold by breaking it: TB-D1 (the `is_relative_to` clause removed, symlinked homes seal) and DR-D2
(a shipped key renumbered, the pin goes red).

Three of the author's claims above were wrong, and the readers caught each: CL-D2 was claimed fixed and is half fixed;
"the overstated texts point at the checklist item" is false for WI-D5's comments; AR-D2's "not folded" named no
trigger.

The owner ruled (2026-12-22): no third fold of code. Deferred by the owner's ruling, each in `checklists.md`'s part 2
paragraph with its failure scenario: CL-D2's open half and the pass's new Linux `EPERM` item, to part 8; DR-D4 and TB-D2
(an out-of-range run seed's `TypeError`), to part 4 with DD-N3; AR-D2's trigger (part 3's leaf module); and the
`_closed_within` item below. Reviewers keep the statuses they set.

The author's edits in the status commit, on the same ruling (text only, no code path): WI-D5's `ENVIRONMENT` comment
names the hash-seed cause; the streams test's "in either order" comment says what the loop does; the
`agents-clock-is-the-hosts` comment no longer says "at any depth" and names DR-D1's trigger; `close`'s docstring no
longer cites §11 for the drain and states the four-`timeout_s` worst case, which the checklist gives part 3's pump in
place of the CL-N2 note's three.

The readers' other new items: `_closed_within` catches three exception types, so any other one `close` raises reads as
a hang (Executor, Concurrency; deferred above). The Executor reader ran one read-only `git rev-parse HEAD` in the
author's worktree, outside its export and against its brief; it returned 2e64fe9f.

## CI on #197, and delta 2 (on c26a2e24)

CI's two Ubuntu gates on ba3ce6c2 failed at mypy: on Linux, mypy reads `if sys.platform != "darwin": raise` in
`set_limits` as always raising, so its macOS branch was unreachable. Every gate before ran on a Mac, which can't see
this. c26a2e24 passes the OS in, as `check_environment` takes it; `mypy --platform linux` reproduced CI's error before
the fix and passes after it. The macOS 3.12 job was cancelled for runner capacity, not failed.

Executor and Architecture read c26a2e24's diff (`delta2_<lens>.md`): no BLOCKER or SHOULD-FIX, no other `sys.platform`
site mypy narrows, and one NIT both found, AR2-1 = EX2-1: nothing tested that `seal` hands `set_limits` its
surroundings' OS (a planted `"darwin"` stayed green). Folded on the coordinator's ruling, with
`test_seal_hands_set_limits_the_os_its_surroundings_name`, which a planted `"darwin"` or `sys.platform` turns red.
An Executor reader set it **fixed** (`delta2_fold_status.md`): each planted mutant failed on the test's own assertion,
and the restored code passed.
