# Architecture lens: merge of origin/main ce45044b into phase1/agents-log

Export: `<scratchpad>/merge_review/arch` (import proof: `simcore.__file__` =
`<export>/src/simcore/__init__.py`). I reviewed the resolution, not the branch's feature.

**Verdict: one BLOCKER (MA-1).** The merge brought back two helper functions that the branch had moved out of
`simulation.py`. They are now dead code, they use names that are never imported, and they push the module past
its 500-line limit. The rest of the resolution is sound.

## Findings

### MA-1 BLOCKER: `src/simcore/core/simulation.py::_edits_cells`, `::_lifecycle` came back as dead code
The branch had moved both helpers to `simcore.core.batch` (`edits_cells`, `lifecycle`). `step`, `_run` and
`_tick_digest` now call the `batch` versions. The resolution kept main's module-level copies (lines 461–467)
and the `LogRecord` import they need. Nothing calls them. It did not keep the `AgentReady, AgentFailed` import
(the branch had dropped it), so `_lifecycle` now uses names that are not defined.

This breaks the gate in three places:
- ruff: `F821 Undefined name AgentReady / AgentFailed` (simulation.py:467).
- mypy: `Name "AgentReady" is not defined [name-defined]` (two errors).
- Size tripwire: `check_sizes` reports `src/simcore/core/simulation.py: 502 lines (limit 500)`.

It also breaks a guard proof. `tests/test_bodies_guards.py::test_a_lifecycle_line_s_actor_and_reason_reach_its_tick_s_digest`
says in its docstring "Plant: `simulation._lifecycle` returns None … (red)". I ran both plants:
- Planting `return None` in the dead `simulation._lifecycle` leaves the test **green (2 passed)**.
- Planting the same in `batch.lifecycle` turns it **red (2 failed)**.

So anyone who follows the docstring to prove the member-5 guard gets a false "the guard cannot fail" result,
and the dead copy suggests member 5 has two owners.

**Fix (verified):**
1. Delete `_edits_cells` and `_lifecycle` from `simulation.py`.
2. Change the import to `from simcore.core.intents import Record`.
3. Repoint the docstring in `test_bodies_guards.py` at `batch.lifecycle`.

I verified steps 1 and 2 in the export, then restored the file:
- The module drops to 493 lines.
- ruff check and format pass, and mypy reports no issues.
- `check_sizes` has no finding.
- `tests/test_simulation.py tests/test_tick_digest.py tests/test_digest_numbers.py tests/test_ownership.py`: 197 passed.

The docstring edit in step 3 is unverified (it is text only). Prepush would have caught the ruff, mypy and size
failures. The stale plant target it would not catch.

### MA-2 NIT: `src/simcore/core/simulation.py::_check_tables` stays in `simulation.py`, which has 7 lines of headroom after MA-1
On Q1: main's refactor does **not** make `world_of_inputs` the owner for this check. `world_of_inputs` owns
construction from world documents and the check that a restore's documents are its run's (its own docstring
says so). `_check_tables` enforces stage 2's join rules for the SEM standing: a body exists, a producer exists,
`validate_bindings` against the archetype. Moving it to `world_of_inputs` would mix concerns.

If it moves anywhere, its natural home is beside `Standing` (`simcore.core.stimuli.standing`), which builds
`joined` from the same inputs. That would also give back about 12 lines of the module's budget. Leaving it
where it is is acceptable, because the `TEMPORARY(phase4/agent-save)` marker removes the parameter at save v1.
Unverified (not tried).

### MA-3 NIT: `docs/design/boundaries.md` §6.3, the bullet "Header v2 (O201)"
This bullet still names the header by v2, while sim_core.md §14 (the owner of the log's versions) says v3. It
is historical wording the branch's own edit left, not something the merge introduced. I found nothing in the
merge that leaves raw-3 named as current:
- sim_core.md §9 says `sha256/raw-4`.
- checklists.md line 425 says raw-4 is done.
- `TickReport`'s docstring says raw-4.

Optional: re-point the bullet at sim_core §14 rather than naming a version.

## Answers by question

**Q1 (restore):**
- `restore` is 29 code lines (limit 40).
- `Simulation` has 12 public methods, which is at the limit but not over it. The module is over 500 lines only
  because of MA-1.
- The steps are in the right order, and every refusal runs before `_adopt`: `checkpoint.check`, the documents
  check (`world_of_inputs.check_documents`), the bodies type, the fuel and Tables type checks,
  `BodyState.restored` (a new object, nothing shared is changed), `_check_tables`, then `joined`.
- On where the table check should live: see MA-2.

**Q2 (constructors):** One owner for construction holds.
- Both `from_scene` and `from_documents` build the world only through `world_of_inputs.constructed`.
- `producer=` goes only to `cls(...)`, which builds `Standing`, the SEM side.
- `producer` never reaches the world build, so construction has one owner and the standing has another.

**Q3 (log_header):** One owner each.
- `RUN_SEED_MAX` derives from `checks.RUN_SEED_LIMIT`. `agent_channel` and `adapters.agents.streams` import
  the same limit.
- `SCHEMES` is defined once and consumed once (`Header.read`). `TICK_SCHEME` is imported from `tick_digest`.
- Its comment's "raw-3 the fuel store (member 10)" is main's and correct: raw-3 predates member 10.
- I found no stale restatement in the generated files.

**Q4 (pyproject):**
- `lint-imports`: **18 kept, 0 broken**.
- Each contract's list covers both sides' new modules:
  - skip-layer: main's fuel and overlap modules and `world_of_inputs`, plus the branch's `npc_lanes`,
    `standing` and `batch`.
  - membrane-reads-frames: both sides, plus `lane_names`.
  - The body-protected `allowed_importers` gains `batch`.
  - agents-reads-body-frames: main's sorted list plus all four of the branch's modules.
- `tests/test_tooling_config.py`: 51 passed. The list-to-tree classification tests are among those 51. The 3
  failures are all `git ls-files` exiting 128, because the export is not a git repository; that is not a merge
  defect.

**Q5 (`tables={}`):** For all 11 sites, `{}` is the right meaning.
- None of main's fuel and digest tests joins a body or has a producer, so `_check_tables` has nothing to judge.
- Each joined body, if there were any, would get `Joined(key, None)`, which is exactly what those worlds hold.
- No site needs real tables.

On the API: a required keyword that every no-agent test passes as `{}` is friction, not a wrong API. BF-1's
reason (a load path must not drop senses without saying so) applies equally to a world that has no producer
today and may gain one. A default of `{}` would bring back exactly the silent drop that BF-1 refused. The
parameter disappears at phase4/agent-save in any case.

If the owner wants less friction before then, the root option is one parameter: an `Agents(producer, tables)`
value, or `None`, instead of two coupled ones. That makes "tables without a producer" impossible to express
rather than refused. It is an owner decision, not a merge fix. Unverified.

No `src/` caller of `restore` exists. All 59 call sites are tests, and 44 of them pass `tables={}`.

**Q6:**
- The resolved `test_intent_log` refusal rows (`version: 4`, `raw-5`) correctly stay one past the reader.
- The `v3` header fixtures differ from the branch's only in registry, scene and tick_digest, which is consistent
  with main's raw-4 and scene v3.
- `test_formats`' "scene v0 to v2 refused" matches `SCENE.refused == {0,1,2}`.

## Probes and tools run (all in the export, with `PYTHONDONTWRITEBYTECODE=1`)
1. `import simcore` resolved inside the export.
2. `lint-imports`: 18 kept, 0 broken.
3. `scripts/lint_sizes.py` has no entry point (exit 0, it checks nothing). I called `check_sizes` directly over
   `src/` and `scripts/` (spikes excluded): **simulation.py 502 > 500**.
4. `scripts/lint_contracts.py`: exit 0.
5. `ruff check` on simulation.py and log_header.py: **2 × F821**.
6. `mypy` on simulation.py: **2 name-defined errors**.
7. `pytest tests/test_inputs.py test_tick_digest.py test_intent_log.py test_formats.py test_checkpoint.py`:
   4745 passed (the replay golden was not in scope).
8. `pytest tests/test_tooling_config.py`: 51 passed, 3 failed (git unavailable in the export).
9. MA-1 fix applied, then restored (`cmp` confirmed): ruff and format clean, mypy clean, 493 lines; 197 passed
   (test_simulation, test_tick_digest, test_digest_numbers, test_ownership).
10. Plant probe on the member-5 guard: dead `simulation._lifecycle` → green; `batch.lifecycle` → red. Restored,
    `cmp` confirmed.
11. `pytest` over the generated, artifact and sealed-scan subsets of test_records, test_fields,
    test_digest_numbers and test_determinism: 19 passed.

## Decisions I interpreted
- I treated the module's 500-line limit as counted by `check_sizes` (raw `splitlines`), as the gate counts it.
- I treated the `test_bodies_guards` docstring's plant target as part of the guard's contract (CLAUDE.md:
  "prove a guard by deleting what it guards"). That is why the dead copy is a BLOCKER together with the
  F821, mypy and size failures, not a NIT.
- I took BF-1 and the TEMPORARY marker as settled, so I did not propose a default for `tables`.

## Delta (folded tree `arch2`; fold.diff against 406d7faf)

`import simcore` resolved inside `arch2`. The fold touches 4 files: simulation.py, test_bodies_guards.py, boundaries.md and alley.log.

- **MA-1: fixed.**
  - simulation.py no longer holds `_edits_cells`, `_lifecycle` or the `LogRecord` import. It is 493 lines.
  - ruff check and format are clean on simulation.py and test_bodies_guards.py, and mypy reports no issues.
  - `check_sizes` over `src/` and `scripts/` returns `[]`.
  - The docstring at test_bodies_guards.py:298 names `batch.lifecycle`. Plant rerun: the test is green unplanted (2 passed) and red with `batch.lifecycle` returning None (2 failed). batch.py was restored and `cmp` confirmed it.
- **MA-2: deferred** (the status is the author's, set on my own suggestion; a second reviewer may set it otherwise).
  - Reason: moving `_check_tables` is optional, and `world_of_inputs` is not its owner.
  - Trigger: phase4/agent-save removes the `tables` parameter, per the TEMPORARY marker. Whichever comes first, revisit it if `simulation.py` nears 500 lines again (7 lines of headroom now).
- **MA-3: fixed.** boundaries.md §6.3 now reads "Header (O201, O272):" and names no version. The rest of the bullet is unchanged.

**Does the fold introduce anything? No.**
- The simulation.py diff is deletions plus the narrowed import.
- The docstring and doc edits are text only.
- alley.log: I reviewed it only for layering, not its bytes. Its changed lines are the join lanes' keys and tick digests; the record lines are unchanged.
- `pytest tests/test_replay.py tests/test_simulation.py tests/test_tick_digest.py`: 130 passed on this Mac. The Linux byte-identical claim is the fold author's. I did not rerun it.
- **Wire W-N3: fixed.** The clause "; a later version is refused" matches `log_header.py::_check_sem_versions`: a version above `SEM_VERSIONS` is refused (`bad_version`, naming the slot). Null is read. An earlier version is read and reported, which the existing "else reported" covers. A word-level diff of wn3.diff shows only `reported:` → `reported; a later version is refused:`, so the reflow changed no other words. `wc -w` gives 10,638. Residual NIT, no action needed: the clause doesn't name `bad_version`, and it sits before a colon list that also holds the digest slots (`rows`, `binding_vocabulary`, `id_maps`). Only the three version slots are checked, which the word "version" already implies.
