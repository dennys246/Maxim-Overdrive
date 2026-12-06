# Step 6b round 1: Wire integrity lens

Diff read: `git diff origin/main...74b6c75` (base 2109aa1, head 74b6c75; commits 3be03d9 and 74b6c75), in `<worktree>`.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.

## What each neighbouring producer and consumer gets, before and after

I traced every line outside the hunks that produces or consumes a contract the diff touches. Each row was checked
against the tree, not against the author's README.

- **`intents.Action` union (now `| Imagine`).**
  - `bridge.Port.submit`: the type is wider, but `RegionModulator.execute` builds actions only through
    `parse_action`, which never returns an `Imagine`. `AFFORDANCE_OF` is unchanged, so the bridge's affordance labels
    and schemas are unchanged.
  - `tests/_sim.SteppingPort.submit`: same as the bridge. An `Imagine` passed with a region other than its name is
    refused at `LogRecord` construction.
  - `spikes/slice/slice_server/sim.py::_submit` / `_run_engine_tick`: reads `RECORD_KIND_OF[type(action)]` and never
    builds an `Imagine`. Unchanged.
- **`RECORD_KIND_OF` and `KIND_RANK`.**
  - `LogRecord.__post_init__` reads both, plus the new target-equals-name check.
  - `spikes/slice/tests/test_sim.py:105` spreads `KIND_RANK` into a patched copy, so `imagine` survives.
  - boundaries §6.2 ranks `imagine` at 30, and the code matches.
  - tile §3.2's `intent.kinds` contract already lists `imagine`. boundaries §6.1's `record.kinds` contract line
    dropped `imagine`, and the fold matches the checklist ruling.
- **`Outcome` for an imagine.**
  - `tick_digest.outcome_row` hashes `(index, code, len(effects), effects…)` only. An accepted imagine is
    `(i, 0, 0)`, as an accepted ignite is (pre-existing design: the records member carries no kind).
  - The regions member moves in the record's own tick:
    `test_tick_digest.py::test_a_region_an_imagine_record_names_moves_the_regions_member_in_its_tick`.
  - That test also restores a checkpoint taken after the imagine and compares two ticks of work.
  - `Outcome.params` has one consumer, `bridge._from`, which an imagine can't reach (see W2 for the params' shape).
- **`Physics.resolve_loads(loads, requests=())`.**
  - Callers: `Simulation._run` (as the applier's `resolve`), `applier._strike` (loads only), `applier._imagine`
    (requests only), `physics.strike` (loads only), and the tests (`test_laws.py`, `test_constructors.py`,
    `test_imagination.py`).
  - `test_act_validation.py:667` passes a one-argument lambda. That no longer meets the `Resolve` protocol, but the
    line is already `type: ignore`'d and raises `TypeError` before `resolve` is reached.
  - Behaviour change: `topology.apply` now runs on every record that reaches `resolve`, even with no requests. Before,
    an empty law batch skipped it. I read `MaterialGrid.as_writer`:
    - `_edited` stays False, so no `topology_version` bump.
    - `_handed` is empty, so no channel copy and no `versions` bump.
    - So the work counters and digests are unchanged.
    - The slice's 199 tests pass, its replay MATCH fixtures among them.
- **Removed `imagination.place`.**
  - No importer is left in `src/`, `scripts/` or `tests/`; the exit-test grep finds nothing.
  - `spikes/specgen/m5_golden_recorder.py:20,56` still imports and calls `place`. Its header says it runs only inside
    a `git archive c6d4f10`. `spikes/specgen/test_spike.py` asserts `burn.check_engine() == "c6d4f10"`, and that
    passes, so `burn.py`'s move to records still matches the committed M5 golden. The author's claim holds.
  - mypy doesn't cover `spikes/`, so the dangling import there is checked by nothing. That is acceptable for an
    archive-only script.
- **`spikes/specgen1b/check.py::_world`** calls `protocol.place_verdict(spec)`. The signature is kept:
  `(spec, offset=OFFSET_M, dx_m=TRUTH_DX_M)`, and `Verdict` is unchanged.
  - Stage 1's five frozen files (`protocol.FROZEN`) are untouched, so `check_frozen` still passes.
  - `_judging_grid` shares one grid per spacing. `judge` only reads (`solid`, `regions`, `mask`), so sharing is safe
    for a single-threaded caller.
- **`score.py::_voxel_m3`** now counts the `NameRegion` mask that `requests` yields, instead of the painted region's
  cells. Occupancy refuses any overlap with solid, so the union mask is exactly the cells the region would own. I
  checked this by reading the code; I didn't measure it against base M3 numbers.
- **Contract docs.**
  - boundaries §6.1 (table and `record.kinds` line) and §6.4 (the writer row) are edited in place.
  - `contracts.md` needs no change: `record.kinds` is still registered at §6.1, and the restates-at note doesn't name
    `imagine`.
  - sim_core §13 line 290 still says `imagination.place`. sim_core.md is outside the brief's file list, and the
    author lists it as an open item.

## Runs (all from `<worktree>/.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`)

- `pytest spikes/slice/tests`: 199 passed (9.8 s).
- `pytest spikes/specgen1b/tests`: 452 passed (205 s).
- `pytest spikes/specgen/test_spike.py` (stage 1; not in `testpaths`): 75 passed (48 s).
- `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest tests/test_imagination_corpus.py`: 2 passed (51 s) on the branch.
- Independent base check: `git archive 2109aa1` into my scratch copy, with the branch's `tests/_spec_corpus.py`,
  `test_imagination_corpus.py` and fixture copied in, run with base `src` (and its `place`) first on `PYTHONPATH`.
  Result: 2 passed (202 s), so base `place`'s verdicts hash to the recorded digest and counts, and the fixture
  really is 2109aa1's. This checks the fixture's claim to be `place`'s verdicts at 2109aa1, not something recorded
  from the branch.
- `pytest` on test_input_allowlist, test_imagination, test_simulation, test_ownership, test_lint_gates,
  test_tick_digest, test_act_validation, test_laws, test_constructors and test_sem_bridge: 662 passed, 1 skipped,
  5 xfailed.
- Probe (W3): `parse({"name": "x"*70, ...}, (1,1,0), Budget(max_name_chars=100))` returns an `Imagine`, and
  `LogRecord(kind="imagine", target=a.name, params=a)` then raises `Refused` with code `bad_identity_key`.
- The worktree's `git status` was clean after every run.

## Findings

### BLOCKER

None.

### SHOULD-FIX

**W1. `spikes/specgen/protocol.py::place_verdict` (with `score.py`, `burn.py`) → `spikes/specgen1b/provenance.py::drift`:
the move of stage 1b's recorded `spike_tree.stage1` is not recorded anywhere on the branch.**

- Stage 1b's committed run headers all carry `spike_tree.stage1 = ea0447…01f7`. I counted 41 occurrences under
  `spikes/specgen1b/runs` and `scores`. That digest equals `protocol.spike_tree()` on the 2109aa1 tree.
- At 74b6c75 it is `a84803…5573`. I computed both with the same function body (`*.py` and `*.sh` by name).
- `src_tree` moves too, as it does on any `src/` commit.
- Failure scenario: after merge, anyone running `spikes/specgen1b/scorer.py` on main against the committed runs is
  refused. `runset.load` → `provenance.drift` lists `src_tree` and `spike_tree.stage1`. The only way through is
  `--rescore-on-this-tree`, which stamps the output `rescored_on_a_moved_tree`.
- This consequence is expected, and the brief accepts it (stage 1b scores from its recorded commit). But the brief
  makes notifying the stage 1b session and the owner a precondition of the first push that touches `src/`.
- The review README's "What the author flags", its open items and both commit messages never mention
  `spike_tree.stage1`, the moved digest, or the notice.
- The branch isn't pushed yet (no remote-tracking ref), so this is still in time.
- Fix (unverified, process only): record the move with both digests in the README's flags, and send the notice
  before the push.

### NIT

**W2. `applier.py::Applier.apply` (the `params` line) for an `Imagine`: `Outcome.params` is not the "finite,
JSON-shaped" mapping the `Outcome` docstring promises, and it carries data placement drops.**

- `asdict` recurses, and only top-level tuples become lists. The probe gives
  `primitives = [{'min_m': (0.0, 0.0, 0.0), 'max_m': (0.4, 0.4, 0.4), 'material': 'wood', 'name': 'lid', 'kind': 'box'}]`.
  That is mutable dicts holding tuples, inside a `MappingProxyType` inside a frozen `Outcome`.
- Each primitive's optional `name` is kept in the typed action and the outcome, but `imagination._offset` drops it, so
  it never reaches the world.
- Failure scenario: no consumer today. The bridge never sees an imagine, and the digest doesn't hash params.
- Trigger: the first serializer of outcome params or of the `Imagine` payload (6c's log, `intent_result` on the
  wire). It would hash or echo LLM-supplied primitive names the world discards, and a consumer could mutate a nested
  dict of a "frozen" outcome.

**W3. `imagination.py::parse` vs `intents.py::LogRecord`: a stage-1 accept that the record refuses with a different
exception type.**

- `parse` bounds the name with the caller's `Budget.max_name_chars` (up to 1024) and `REGION_NAME` (128 chars).
- `LogRecord` then requires `identity_key(target)` (64 chars) and `target == name`.
- Failure scenario: a host with `Budget(max_name_chars=100)` parses a 70-character name successfully. Building the
  record raises `Refused(bad_identity_key)`, not `SpecRejected`. A host that catches `SpecRejected` around stage 1
  and record building gets an uncaught exception instead of a refusal.
- `tests/_sim.imagine` exposes the `budget` parameter that reaches this.
- `DEFAULT_BUDGET` (64) hides it today. The author's README calls this a narrowing, but the narrowing lives in the
  record, not in stage 1.

**W4. Live documents still name `imagination.place` / `` `place` ``, outside the author's open-items list.**

- `docs/known_gaps/overlap-is-judged-on-bounding-boxes-and-it-has-an-authoring.md:12`
- `docs/known_gaps/whether-an-imagined-object-fits-in-the-world-can-depend-on.md:11`
- `docs/design/ip_and_licensing.md:36,94`. Line 94 is where "`place` stores the spec in a spec store keyed by id",
  the content-identity hook 6c and the content-identity review will look for.
- `docs/plans/checklists.md:843,1024`
- The README's list names other files but not these.
- Failure scenario: a reader of a known gap or of the IP contract looks for a function that no longer exists.
- Trigger: the third planning session's sweep, or the next edit of each file.

**W5. `docs/plans/checklists.md:110`: the item "When `imagine` becomes an intent kind, fold `boundaries.md` §6.1's
separate `imagine` record kind into `intent`" is still open, though this branch did the fold.**

- The brief lets 6b mark the items it closes as state, and two other items in the same section were marked "Done
  (6b)".
- Failure scenario: a later session repeats or re-audits a closed contract fold.
