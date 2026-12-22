# Architecture review: step 5b PR (2), world state and formats

## What I read and ran

- Read: `BRIEF.md`; `tree/docs/code_review.md` (Architecture lens, severities); `tree/CLAUDE.md`;
  `tree/docs/plans/next_steps/5b_code.md`; O201 (the cut), O214, O221; `pr2.diff` for every `src/` module, `pyproject.toml`'s
  import contracts, `scripts/gate_row*.py`, `CLAUDE.md`, `sim_core.md` §2, §6, §9, `sem_stimuli.md` §7.3,
  `boundaries.md` §6.4, `torch_pilot.md` §2, `bodies.md` §5.3 and §10, checklist "Step 5b", the roadmap's 5b row;
  `tests/test_ownership.py`'s writer scan, `tests/test_tooling_config.py`'s surface and contract tests.
- Ran, in my own copy (`<scratchpad>/review-pr2/arch-copy`, `PYTHONPATH` set, `simcore.__file__` confirmed as the copy's):
  - `lint-imports --no-cache`: 13 contracts kept.
  - Plant: `import simcore.adapters.sem.bridge` in `host/log_header.py`. `host-reaches-no-maxim` went BROKEN through
    `intent_log`'s import of it. Restored.
  - `tests.test_ownership._all_writers()` over the tree: the body-side world writers it sees are `body/held.py::kindle`,
    `body/held.py::douse` and `kindle.py::PilotsDraft.end`.
  - `Ignite(1000.0, 500.0).check(limits, tick_us=100000)` with the shipped `actions.yaml` passes (see S2).
- Sizes: no module over 500 lines (the largest is `simulation.py` at 434). `Simulation` has 12 public methods, exactly at
  the cap. Word counts: `sim_core.md` −1, `sem_stimuli.md` 0.

## Counts

BLOCKER 1, SHOULD-FIX 5, NIT 6.

## Findings

### B1. BLOCKER: the motion step writes `sources` and the pilots, and no owner declares it

`src/simcore/core/body/motion.py::step` → `src/simcore/core/kindle.py::PilotsDraft.expired` / `PilotsDraft.end`;
`src/simcore/core/fields.py::INPUTS`; `docs/design/boundaries.md` §6.4.

The standing rule (CLAUDE.md, "Flow runs one way"; `sim_core.md` §5.1) says every write to a field or input is
declared. The registry's input table has one appender for `sources`, `APPLIER` (`fields.py:192`).
`boundaries.md` §6.4, which says it is the one owner of the body store's writers, lists "the motion step | motion
state, pose, resting items' points". It does not list sources or pilots for the motion step. The code does this:
`motion.step(t, sources)` calls `t.pilots.expired(t.tick, sources)`, and that pops `sources["pilot:<id>"]` and
deletes the live pilot. So a step-2 writer outside the applier removes a heat source and ends a pilot, and no
registry row or §6.4 row allows it.

The pilots are also not declared as an input at all. `sim_core.md` §6 says "Inputs are declared beside fields:
`sources`, `source_exposure`, the tick's `loads` and pilots, each with its appender ... and one resolver", but
`fields.INPUTS` has no `pilots` row, although this PR makes the pilots live, saved and digested (member 6). Nothing
checks it either: the ownership scan only requires world writers to sit in `simcore/core/`. It doesn't hold
`sources` writers to a list, and no body-store writer scan exists (checklist "SEM 5b half": "the store's writer
allowlist and its ownership scan (A3-S6)", which names no PR).

Failure scenario: a kindle at tick 11 with `duration_ticks` 30. At tick 41, with no record, `BodyState.busy` makes the
tick run, and `motion.step` removes `pilot:1` from the window's sources. Two things now disagree with the code: the
registry, which `fields.md` prints, and the writer table everyone else reads. A future writer scan built "from that
table alone" (checklist, DE8) would flag shipped code, or someone would widen it to match the code after the fact.

Fix (*unverified*): pick one owner and make the code match it, recorded as the owner's ruling if it changes a
contract. Either (a) add the motion step, or `Simulation`, to §6.4 as the writer that ends expired pilots and their
sources, add a `pilots` `InputSpec` with its appender and resolver, and add `sources`' second writer; or (b) move expiry
somewhere a declared writer already owns. In the same PR, either build the body-store writer scan from §6.4 or tag
that checklist item "PR 3" so the gap is visible.

### S1. SHOULD-FIX: the TEMPORARY module holds permanent state, and the sphere deposit itself is in unmarked files

`src/simcore/core/kindle.py` (module docstring); `src/simcore/core/body/held.py::kindle`;
`src/simcore/core/applier.py::Applier._ignite`, `_extinguish`.

The brief puts the sphere deposit in "a module of its own (`core/kindle.py`) so the roadmap's file entry flags nothing
permanent". The code does the reverse:
- `kindle.py` holds `Pilot`, `Pilots` and `PilotsDraft`. Those are the pilots table (tile §2.2, `torch_pilot.md` §2,
  digest member 6) and live past 6.1b. It also holds `target`, tile §3.2's surface rule. Its docstring says 6.1b
  "removes this module". Done literally, that deletes the pilots table.
- The band-aid line itself, `sources[source_key(actor_id)] = HeatSource(point_m, radius_m, power_w)`, is in
  `body/held.py::kindle`. That file has no marker and is not in the roadmap row.
- v0's `_ignite` and `_extinguish` and their `_NAME_OF` entries in `applier.py` belong to the same scheduled removal
  as `intents.py`'s marked `Ignite`/`Extinguish` (O221 R4), but they are unmarked and unlisted.

Failure scenario: 6.1b follows the roadmap row, deletes `kindle.py`, and loses the pilots table and the target rule.
Or it misses the held.py deposit, because `lint_markers` only sees marked files. Fix (*unverified*): move `Pilot*` (and
`target`, if it is permanent) to their own module. Leave only the sphere deposit, factored out of `held.kindle`, in
the marked `kindle.py`. Mark the applier's v0 paths, and list `applier.py` in the roadmap row.

### S2. SHOULD-FIX: v0 `ignite`'s radius ceiling quietly removed

`src/simcore/core/intents.py::Ignite.check`; `data/world/actions.yaml`.

`_within("radius_m", self.radius_m, limits.min_radius_m, float("inf"))` replaces `limits.max_radius_m` (3.0 m), which
action limits v2 dropped. O221 R4 keeps v0's `ignite` in the core for in-process hosts (the spikes). It says nothing
about loosening that path's ceilings, and its minimum also moved from 0.3 m to 0.2 m with the shared `min_radius_m`.
Verified: `Ignite(1000.0, 500.0).check(...)` passes with the shipped data. The CLAUDE.md band-aid definition names
"a loosened tolerance", and `actions.yaml`'s own comment calls these ceilings the sizes the physics was measured at.
Fix (*unverified*): keep v0's 3.0 m ceiling as a constant beside the marked `Ignite` (it goes away with it), or ask the
owner to rule the loosening and record it.

### S3. SHOULD-FIX: `douse` ends a pilot, which neither O221 R6 nor the pilot's owner section says

`src/simcore/core/body/held.py::douse`; `src/simcore/core/kindle.py` docstring ("or when a `douse` takes its source
(O221 R6)").

O221 R6 rules that a douse removes every source within radius + 50 mm, "so its meaning doesn't change when 6.1b removes
the sources". The code goes further. It ends every pilot whose source it took: it emits `pilot_ended` and starts the
restrike wait (`ready`). `torch_pilot.md` §2, the pilot lifecycle's owner, says "Cut short only on `leave` ... Nothing
else ends a pilot early", and `bodies.md` §10 says that from 6.1b "a `douse` is applied and fruitless". Failure
scenario: in PR (2) a kindle, then a douse on it, gives `pilot_ended` and lets the actor rekindle after `restrike`.
After 6.1b the same log keeps the pilot live and refuses the rekindle `pilot_live`. That is the meaning change R6 was
written to prevent, and it entered without a ruling (plan: "a contract change now is the owner's ruling, never a
quiet edit"). Fix: raise it with the owner. Either rule douse-ends-pilot into `torch_pilot.md` §2, or keep the pilot
live and remove only its source.

### S4. SHOULD-FIX: the core's public surface now carries types it can't name

`src/simcore/core/checkpoint.py::Checkpoint.bodies` (`object = None`); `src/simcore/core/frames.py::Frame.bodies`
(`BodiesPart`, from `body.part`).

`checkpoint` and `frames` are in `CORE_PUBLIC_SURFACE`, but the state they now carry is defined in the protected
`simcore.core.body`. That package is in skip-layer's forbidden list for host, protocol and adapters. The checkpoint
erases the type to `object` (with a default of None), and `Simulation.restore` re-checks it with `isinstance`. Failure
scenarios with named triggers: (a) step 9's host-side save serializes a `Checkpoint` and has to serialize
`BodySnapshot`, `Body`, `Item` and `Pilot` without importing them, so it either breaks skip-layer or works through an
untyped `object`; (b) PR (4)'s `bodies` encoder in `simcore.protocol` reads `Frame.bodies`, but it can't import
`body.part`'s column specs (`ACTORS`, ...), even under `TYPE_CHECKING`, which import-linter counts. The layering is
pushing type erasure into the save and the wire. Fix (*unverified*): decide where the snapshot types and the
frame's part spec live: either a non-protected core module on the public surface, or an explicit surface entry for
`body.part` and a snapshot type. Record the decision before PR (4), or defer it with PR (4) and step 9 as named triggers.

### S5. SHOULD-FIX: PR (2) closes no checklist item

`docs/plans/checklists.md` "Step 5b". The brief says each PR "closes its checklist items as state". The diff only
re-words four bullets. None of PR (2)'s items (intent log v2, vocabulary v1, `join`/`leave` and lifecycle kinds, member
5's actor and reason, `no_spawn`, the efference copy, the v1 golden refused, scene v2 items, the bridge's
`ignite`/`extinguish` gone, `kindle`'s interim deposit) is marked done, and none that stays open says why. A reader
of the checklist can't tell what PR (3) inherits, and the A3-S6 writer scan (B1) has no PR. Fix: mark each closed
item "done, PR 2, `<test>`", and tag what moves to PR (3).

### N1. NIT: `host-reaches-no-maxim` doesn't list the two new log modules

`pyproject.toml` (`host-reaches-no-maxim`), `tests/test_tooling_config.py::test_replay_and_its_log_reach_no_agent_indirectly_included`.
`simcore.host.log_header` (split out of `intent_log`) and `simcore.host.intent_log_v1` are new log modules, but they
aren't in `source_modules`, against that contract's own "each listed, not covered by accident" (BF D1). Covered today
only through `intent_log`'s import (my plant went red). Add both, and add them to the test's list.

### N2. NIT: `Applier.apply` has no shipped caller, and `_region_act` exists to get past the scan

`src/simcore/core/applier.py::Applier.apply`, `_region_act`. `Simulation` now calls only `apply_record`, so `apply`
is public API that only tests (and the stale `spikes/specgen/m5_golden_recorder.py`) call. `_region_act`'s docstring
says the body was renamed because the ownership scan bans calling `.apply` from this module, so the code's shape
follows a name-based scan. Drop the public `apply` and move its tests to `apply_record`, or say in the docstring why it
stays.

### N3. NIT: two dispatch mechanisms in `_body_act`

`applier.py::_BODY` (a type map for five acts) beside a `match` for the other four. Use one table with a uniform
signature, or the match for all of them.

### N4. NIT: `BodyMember` and `Row` defined twice

`tick_digest.py::BodyMember` and `body/digest_rows.py::BodyMember` (and `Row`) are the same alias, written twice so
`tick_digest` needn't import the body. Have `digest_rows` import it from `tick_digest`, which is below it and public.

### N5. NIT: docs not updated for the split and the new modules

- `CLAUDE.md` Layout still says the gate registry's rows are "in `gate_rows.py`", and that module's docstring still says
  "a new gate adds a row here". The rows are now split by step into `gate_rows_bodies.py`, with `gate_row.py` for the
  type. That is a topical split, not a split by layer. It's acceptable, but the docs should say it.
- `sem_stimuli.md` §7.3: `body-protected`'s row says it "Lands 5b PR (1)", but its two new importers landed here
  (O221). `body-layers`' order (`contact`, `tissue | irradiance | needs`, `store`, `need_files`, `spec | sites`,
  `geometry`) doesn't place the seven new body modules (`world`, `stage2`, `held`, `motion`, `paths`, `part`,
  `digest_rows`), so PR (3)'s contract has no stated home for them. Trigger: PR (3)'s `body-layers`.

### N6. NIT: the order of `agent_failed`'s reasons now matters to the digest

`src/simcore/core/lines.py::FAILURE_REASONS`. Under O221 R3 a reason's number is its place in the registered
`agent_failed.reasons` vocabulary (`npcs_and_sem.md` §6.6), so reordering that list changes digest bytes. The
vocabulary's owner section and its contract row don't say it is append-only. Say so there.

## Checked, no finding

- Layers and contracts: all 13 kept. The new core modules (`acts`, `lines`, `items`, `kindle`, `walk`, `body/*`) are
  each classified on the skip-layer and membrane lists, and the tooling tests hold those lists to the tree. `inputs`
  and `lines` as `body-protected` importers match O221 R2.
- `intent_log.py` → `log_header.py` is a split along a responsibility (the header vs. the lines), and `intent_log_v1.py`
  is a migration module beside v0's.
- `Simulation.step` and `_run` still read as named steps: apply records, motion step 2, exposure, per-tick laws,
  physics. Body drafts commit only after the window commits, as the sources do.
- The `degC` TEMPORARY marker is removed with its roadmap entry. The roadmap's 5b row names both new
  `TEMPORARY(phase1/torch-pilot)` files (but see S1 for the files it misses).
- `sim_core.md` §9 edits are in place, without growth. O221 R3's member 5 actor and reason is stated once (§9) and
  cited elsewhere.
