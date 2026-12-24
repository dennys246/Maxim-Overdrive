# Delta 1: Architecture

Reads the fold `a970b28e..e5ebdce1` (`fold.diff`) in `<export>`, a `git archive` export of e5ebdce1. Every status
below is read from that tree, not taken from the author's fold table (`docs/design/reviews/agents_worker/README.md`).

## What I ran

- `PYTHONPATH=src <venv>/bin/lint-imports --no-cache`: 16 contracts kept, 0 broken. Both new contracts are listed and
  kept.
- `coverage run --source=scripts -m pytest tests/test_lint_gates.py tests/test_tooling_config.py` (filtered to the
  gate, plant and contract tests), then `coverage report --include=scripts/lint_gates.py`: 102 statements and 36
  branches, 0 missed, 100%. The one test that failed in that run was
  `test_the_gate_runs_every_tests_directory_in_the_tree`, which fails because the export leaves out `spikes/`.
- `pytest tests/test_tooling_config.py -k "planted_violation or only_the_hosts"`: 15 passed. That includes the new
  plants: the clock imported from `streams.py`, from `agents/sched/step.py` (a new subpackage), from
  `host/server.py` and from `protocol/encoding.py`, and `agent_worker` imported from `host/server.py`.
- **Proof by deletion.** I widened `agents-clock-is-the-hosts`' `allowed_importers` to admit `server`, `encoding`
  and `streams`, and gave `agent-worker-is-run-not-imported` the importer `server`. Five tests then went red: the
  config test and four plants (clock from server, from encoding, from streams; worker from server). Then
  `git checkout pyproject.toml`. The `sched/step.py` plant stays red under any list, because a module that doesn't
  exist can't be named as an allowed importer.
- **Residual probe (AR-D1).** In a second copy of `src/` I added the clock import to `agent_channel.py` and
  `from simcore.host.agent_channel import HOST_CLOCK` to `server.py`. Result: 16 kept, 0 broken.
- **Import cost (AR-D2).** In a fresh interpreter, `import simcore.core.agent_data` alone loads 151 modules, numpy
  and `simcore.core.fuel_fields` among them.

## Status of my round 1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| AR-S1 | **fixed** | The overlap check is now `scripts/lint_gates.py::merged`, which `GATES` uses. `tests/test_lint_gates.py::test_gate_tables_merge_into_one_and_a_row_two_define_is_refused` checks both the merge and the refusal. `lint_gates.py` is at 100% branch coverage (above). A merge reordered as `{**a, **b}` would no longer raise, and the test would go red. |
| AR-S2 | **fixed** (direct imports) | The new `protected` contract `agents-clock-is-the-hosts` admits only `simcore.host.agent_channel`. Plants in the server and the protocol break it, and widening the list turns those plants red (above). It holds direct imports only, so a re-export through the channel slips past. Today that path is closed, because the channel doesn't import the clock. The residual is AR-D1. |
| AR-S3 | **fixed** | The protected contract bars every importer it doesn't name, at any package depth. The `sched/step.py` plant breaks it, and the plant harness now makes a planted subpackage's `__init__.py`. The non-recursive enumeration test is gone, replaced by `test_only_the_hosts_channel_may_import_the_agents_clock_and_nothing_imports_the_workers_entry`. |
| AR-S4 | **fixed** | `agent-worker-is-run-not-imported` is `protected` with `allowed_importers = []`, and `root_packages` covers `simcore` and `maxim_overdrive`. The planted import in the server breaks it, and allowing the server turns that plant red (above). The tests that import the entry in process are outside the graph, as before. |
| AR-N1 | **deferred**, trigger: part 3, when the codec joins `agent_channel` | Not folded. The worker still imports `agent_channel` whole, and the fold adds a direct import of `simcore.core.agent_data`, which pulls numpy on its own (AR-D2). So AR-N1's leaf-module fix now also needs AR-N5. |
| AR-N2 | **fixed** | `src/simcore/__init__.py` now names both importers. `tests/_imports.py` points to §8.1. The package docstring still restates the rule rather than linking to it, but the statement is now true. |
| AR-N3 | **fixed** | §8.1's row no longer lists "the per-agent home". |
| AR-N4 | **deferred**, trigger: the next branch that edits `boundaries.md` §3 (part 3 or the step-scheduling part) | Not folded. The nested exclusion list in §3's first bullet is unchanged. |
| AR-N5 | **deferred**, trigger: the first change to `fuel_fields.Citation`, the next `agent_data` format version, or AR-N1's fix, whichever comes first | Not folded. It now matters more, because it carries numpy into the worker before its seals (AR-D2). |
| AR-N6 | **fixed** | `tests/test_agents_worker_seal.py::LIMITS = agents().limits` reads the shipped `data/agents/worker.yaml` through the new locator, and every spawn in the seal suite uses it. |
| AR-N7 | **deferred**, trigger: part 3's edit of `agent_worker.py` / `agent_channel.py` (the codec) | Not folded. `resource: object`, `flags: object` and `stream: object`, with their ignores, are unchanged. |
| AR-N8 | **deferred**, trigger: the next part allowed to edit `CLAUDE.md`'s Layout | Not folded. The fold edited `CLAUDE.md` in two other places (Commands and Determinism), but the Layout still leaves out the five new modules. |
| AR-N9 | **deferred**, trigger: the next split gate table | Partly addressed. There is now one tested merge function, but `scripts/gate_rows.py` still merges `BODY_GATES` by `**` with no collision check. `gate_rows.py` can't import `lint_gates.merged` (`lint_gates` imports `gate_rows`), so the real fix is to move `merged` to the leaf `gate_row.py` and use it at both sites. |

## Review of the fold diff

What holds:

- **The two contracts and their test.** The `protected` shape is the one I verified in round 1. The test pins type,
  module and importer list, and asserts that the one allowed importer exists. That check matters, because a missing
  allowed importer otherwise matches nothing. The deletion proof is above.
- **`lint_gates.merged`.** One job, keyword-free, and variadic, so a third table needs no new code at this site.
- **`RUN_SEED_LIMIT`.** It is now one constant, and both `hash_seed` and `npc_stream` read it. The host side's
  `TypeError` (the host's own value, a programming error) and the stream side's `Refused` are different contracts,
  which is defensible.
- **`maxim_overdrive.data.agents`.** It sits in the game layer, which may import `adapters.agent_files`. The host
  can't import the game, so the production caller is the game, passing `WorkerLimits` down. That matches O254's
  direction.
- **`parse_args` builds `WorkerLimits`.** The range check now has one owner, the `WORKER_LIMITS` format, instead of
  a second "positive" rule in the worker. `Refused` becomes `ARGV`, chained.
- **`Worker.close` / `_kill_group`.** Every wait has a bound. `start_new_session=True` makes the pgid the worker's
  pid. The `ProcessLookupError` handler is narrow, commented and returns nothing anyone reads, so it is not a swallow.
  Whether the second `process.wait(timeout=...)` can raise `TimeoutExpired` past the docstring's
  `WorkerOutlivedItsKill` promise is a Concurrency-lens question, which I leave there.
- **Documents.** In `boundaries.md` §8.1 the row lost three words. `agent_channel.md` §1 gained one word, a
  correction made necessary by O254's `--limits`. The `CLAUDE.md` Determinism rule now links to §3.4 instead of
  restating it, and its new guard
  `test_adding_an_npc_or_a_stream_leaves_every_other_npcs_draws_bit_identical` exists. The checklists ATR-S10 bullet
  names `npcs_and_sem.md` §4.7 as the rule's owner.

### AR-D1 NIT: the clock's protected contract can be bypassed by re-export once the channel imports the clock

- **Where:** `pyproject.toml` (`agents-clock-is-the-hosts`), `src/simcore/adapters/agents/clock.py::HOST_CLOCK`.
- **Defect:** `protected` checks direct imports only (the contract's own comment says so). The one allowed importer,
  `simcore.host.agent_channel`, is the module every host loop will import in order to spawn workers. Once the channel
  imports `HOST_CLOCK` (the clock's docstring says the worker's ceilings read it), any host module can do
  `from simcore.host.agent_channel import HOST_CLOCK` and decide something world-visible from wall time. That is
  AR-S2's failure scenario, moved one hop.
- **Evidence:** in a copy of `src/` I planted the clock import in `agent_channel.py` and the re-export import in
  `host/server.py`. `lint-imports` reported 16 kept, 0 broken. Today the channel doesn't import the clock, so the
  hole is latent. My round 1 fix had the same weakness, so this is a residual, not a regression.
- **Trigger:** the first commit in which `agent_channel` (or any later allowed importer, such as part 6's gateway)
  imports the clock.
- **Fix (unverified):** make the allowed importer the one site that builds the agent lane. That site takes the clock
  and hands it to the channel as a `HostClock` parameter, as the clock's docstring says ("a host hands it in once,
  where it builds its lane"), so no module-level name is left to re-export. Alternatively, keep it in the channel
  under a private name and add an AST check that no other module reads `agent_channel.HOST_CLOCK` or `_clock`.

### AR-D2 NIT: the worker's new direct import of `simcore.core.agent_data` loads numpy before its seals

- **Where:** `src/simcore/host/agent_worker.py` (`from simcore.core.agent_data import WorkerLimits`; `from
  simcore.core.refusals import Refused`).
- **Defect:** `agent_data` takes `Citation` from `simcore.core.fuel_fields` (AR-N5), which loads numpy. Measured
  alone, `import simcore.core.agent_data` adds 151 modules, numpy and `fuel_fields` among them. Before this fold, that
  cost came into the worker only through `agent_channel` (AR-N1). Now the worker depends on it directly, so moving
  the shared vocabulary to a leaf module, AR-N1's fix, would no longer keep numpy out of the unsealed prologue.
- **Failure scenario:** as in AR-N1. Something with import-time work (numpy's own start-up, or a later change in the
  format chain) runs in every worker before `check_environment`, `check_stdio` and the limits run, and nothing in the
  worker's code shows it.
- **Trigger:** AR-N1's (part 3), folded together with AR-N5.
- **Fix (unverified):** AR-N5 (a shared `Citation` in a numpy-free core module), then AR-N1's leaf module.

### AR-D3 NIT: "the budgets ship as values only; the check comes later" is stated in four places

- **Where:** `data/agents/thought_budget.yaml` (header comment: "the check is the host's, before it stores and at
  save"), `src/simcore/core/agent_data.py::AgentData` (docstring: "once enforced (ATR-S10; part 2 ships its values
  only)"), and `docs/plans/checklists.md` twice: the part 2 paragraph ("ship as values only; their check is
  deferred…") and the ATR-S10 bullet, which holds the two triggers.
- **Defect:** this is a status with triggers, and it is written in four places. When the store-side check lands,
  three of them go stale unless each is found. That is the one-owner rule applied to a deferral.
- **Fix (unverified):** keep the ATR-S10 bullet as the owner. The YAML comment, the docstring and the part 2
  paragraph should cite "ATR-S10, `checklists.md`" without restating when or where the check lands.

### AR-D4 NIT: `RUN_SEED_LIMIT` splits the worker-limits comment from the format it describes

- **Where:** `src/simcore/core/agent_data.py`, lines 28–31.
- **Defect:** the comment "A worker's hard limits (agent_channel.md §3)… The bounds are the formats' sanity range"
  now sits above `RUN_SEED_LIMIT` rather than `WORKER_LIMITS`. Separately, the run seed is `boundaries.md` §6.3's
  value, not a field of any `data/agents/` file, yet it now lives in the agent data files' formats module.
- **Failure scenario:** a reader takes the run-seed bound for one of the worker's limits, or a later run-seed reader
  outside the agent line (the intent log header, a save) defines its own copy, because it doesn't look for the
  constant in `agent_data`.
- **Fix (unverified):** move the constant above the comment block, at minimum. If a second consumer outside the
  agent line appears, move it to a core module that owns run-level constants.

## Summary

All four of my round 1 SHOULD-FIXes are fixed, each checked by running it and each guard proven by deletion. Of the
nine NITs, three are fixed (AR-N2, N3, N6) and six are deferred with triggers. AR-N9 is partly addressed. The fold
adds no BLOCKER and no SHOULD-FIX through this lens. It does add four NITs. The one worth tracking is AR-D1: the
clock's new contract holds direct imports only, and it can be bypassed the moment `agent_channel` imports the clock,
which its intended use implies.
