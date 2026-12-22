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
  spawned workers. A worker whose file-size limit is 64 KiB cuts its own coverage file, which comes out malformed, so
  that one test runs unmeasured.
