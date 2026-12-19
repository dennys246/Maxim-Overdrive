# Trust boundary review: step 5b PR (2), world state and formats

Reader: Trust boundary lens (charter, "The situational lenses"). Tree: `tree/` at f55bfbbc, run from my own copy
`<scratchpad>/review-pr2/trust-copy` (import of `simcore` confirmed to come from the copy's `src/`). Probe scripts are
in `<scratchpad>/review-pr2/trust-probes/` (p1–p4). Nothing in the copy was mutated; no plants were needed.

## What I read

- `src/simcore/core/acts.py`, `lines.py`, `intents.py` (stage 1 of the v1 acts, the lifecycle lines, `LogRecord`,
  `read_record`, `parse_action`).
- `src/simcore/host/intent_log.py`, `intent_log_v1.py`, `log_header.py`, `log_step.py` (the v2 reader, `TickRule`,
  the v0/v1 header migrations and line-form checks).
- `src/simcore/core/checkpoint.py`, `Simulation.restore`, `Simulation._check_batch`.
- `src/simcore/core/scene.py` (scene v2 `items`), `src/simcore/core/inputs.py` (`build`, `_body`),
  `src/simcore/core/body/world.py::_scene_items`, `body/motion.py::_rest`, `walk.py::rest_z`,
  `body/spec.py::BodyInstance.read`.
- `src/simcore/core/limits.py` (actions.yaml v2: `kindle`, `gaze` sections, v0/v1 refused).
- `scripts/gate_rows.py`, `scripts/gate_rows_bodies.py`, `scripts/lint_gates.py`.
- Contracts: `bodies.md` §5.1–5.2, §6.1–6.2; `tile_and_client.md` §1.3; `docs/design/reviews/tile_v1/architecture.md`
  AR-S9.

## What I ran

1. **Stage 1 probes** (`p1.py`, 33 inputs through `parse_action`): zero and out-of-i32 directions, bools, floats,
   strings and dicts as vectors, `duration_ticks` 0 / at ceiling / one past / i32 max, gaze one past the ceiling,
   10,000-character, empty, `:`, NUL and integer posture names, out-of-range `regulate.value`, wrong-length points,
   unknown params, line kinds and v0 kinds as affordances, non-mapping params, non-string affordances. Every one is
   refused with the right code and field or accepted in canonical form (`[-2^31, -2^31]` → `(-1000, -1000)`). No crash.
2. **Stage 2 half-apply probes** (`p2.py`, 23 cases): each case steps one world with the hostile record and a twin
   world with an empty tick, then compares the body snapshot (bodies, items, pilots, counters). Every refusal
   (`unreachable`, `out_of_reach`, `hands_full`, `act_not_offered`, `out_of_range`, `duplicate_id`, `no_spawn`,
   `no_body`) left bodies, items and pilots identical to the empty tick; a refused join moves only `last_actor_id`, as
   bodies.md §6.2 requires. MoveTo/Kindle/Grab/Drop/Douse at i32 extremes: refused, no crash.
3. **Log-reader mutation fuzz** (`p3.py`): 27,000 single-line structural mutations (delete key, add key, replace a
   value at any depth with one of 30 hostile values, re-canonicalised so the c14n check doesn't mask them) over the
   committed v0, v1 and v2 `alley.log` fixtures. **Zero non-`Refused` exceptions.** ~2% accepted; I read the first 60
   accepted edits by hand: all are valid-at-the-reader edits (a different identity key, a different in-range id, a
   digest of zeros), which replay, not the reader, catches.
4. **Targeted log probes**: a join whose `initial_stores` pushes the line past 1 MiB (`bad_json`, cap), 2,000 stores
   (`over_budget`, 64), a list instance (`bad_shape`), an instance carrying its own `version` (`unknown_field`),
   non-null `bindings` (`bad_shape`), a v1 header carrying `body_instance` (refused by the line-form check). A v1 header
   edited to vocabulary 1 carrying a `move` line: **accepted** (NIT 3).
5. **Scene v2 item and spawn probes** (`p4.py` and an inline script): items at the extent's corners, inside the floor,
   inside a wall, 64 at one point; spawns on the extent's edge and inside a wall; both at 0.2 m and 0.1 m.
6. **Coverage of the gate modules by their registered tests**: `pytest tests/test_act_validation.py
   tests/test_intent_log.py` with branch coverage on acts, lines, intents, intent_log, intent_log_v1, log_header:
   394 passed, 1 skipped, 3 xfailed; acts, lines, intent_log and intent_log_v1 at 100%. The uncovered lines
   (`intents.py` 245/247/320–322, `log_header.py` 141–147) are covered by `test_simulation.py` and
   `test_sem_lanes.py`, the modules their rows or earlier steps name, so the floor holds suite-wide.

## Counts

BLOCKER 0, SHOULD-FIX 2, NIT 4.

## Findings

### S1 (SHOULD-FIX) `src/simcore/core/simulation.py::Simulation.from_documents` / `from_scene`: construction does not check spawn clearance, which tile §1.3 and the AR-S9 fold say it does

Contract: `tile_and_client.md` §1.3, "clearance is checked at construction and `join` (AR-S9)"; the AR-S9 fix reads
"Construction (`Simulation.from_scene`) and `join` apply the blocked predicate ... and refuse loudly"; fold table
status `fixed`. In the tree, the only callers of `stands`/`blocked` are `body/stage2.py` (join, posture) and the
walk/paths code. Nothing runs at construction.

Failure scenario (ran it, `p4.py`): alley fixture with `spawns[0].at_m = [5.0, 0.2, 0.4]` (inside `wall_south`), or
`[12.0, 2.0, 0.4]` (on the extent's far face). `Simulation.from_documents` builds without complaint; every `join` at
that spawn is then `space_taken` at run time, logged and replayed as a normal refusal. An authored scene error that
the contract says refuses loudly at load becomes a silent per-join refusal that an NPC host would read as a
transient. Proposed fix (*unverified*): at construction, for each spawn, run stage 2's `stands` predicate for the
spawn's archetype's default posture and refuse (`space_taken`, naming the spawn) before the simulation exists. Add a
rejection test per case and point a gate row at it. If the owner rules construction-time clearance out of 5b, the
fold status of AR-S9 has to change from `fixed` and tile §1.3 has to say so. As things stand the document claims a
check that the code doesn't make.

### S2 (SHOULD-FIX) `src/simcore/core/body/world.py::_scene_items` (with `scene.py::Scene._check_items`): a scene item placed inside a solid is accepted and "rests" inside it, at a height that depends on the grid

`_check_items` checks only that the item is inside the extent, inclusive at the far faces. Nothing at construction
checks the point against the built grid. `walk.py::rest_z` then searches downward from the cell *containing* the point,
so a point inside a solid rests on the top face of a solid cell that is still inside that solid. `drop` refuses that
same point at stage 2 (`space_taken`, bodies.md §5.2). The scene path has no equivalent check.

Failure scenario (ran it): alley fixture, `items: [{type: torch, at_m: [0.6, 2.0, 0.3]}]` (inside the 0.4 m concrete
floor). After two ticks the item's `pos_mm` is `(600, 2000, 200)` at dx 0.2 m and `(600, 2000, 300)` at dx 0.1 m. It
is embedded in concrete in both cases, at different heights per grid, so the frame's item table, digest member 7 and
anything that reads resting items (K1, fire, an NPC's percept) differ by tier for the same scene. Same for
`[5.0, 0.2, 2.0]` (inside `wall_south`, stays at z 2000) and `[12.0, 2.0, 1.0]` (on the far face inside `wall_end`,
stays at 1000). An item at a correct height (`[3.0, 2.0, 0.5]`) rests at 400 at both grids, as designed. Scene files
are repo-only, so this is authored-content validation, not a hostile-client path. But the standing rule is "authored
geometry is validated where primitives are made", and the outcome is grid-dependent. Proposed fix (*unverified*):
refuse at construction (the same place S1's check belongs, after the grid is built) any scene item whose point lies
in a solid truth cell, with `drop`'s rule and code (`space_taken`) and the same half-open face rule. Add a test at
both verification grids. Contract note: bodies.md §5.1/tile §1.3 don't state this rule for scene items, so it needs a
line in the owner section (tile §1.3's "clearance is checked at construction" is the natural home).

### N1 (NIT) `scripts/gate_rows.py`: scene v2's `SceneItem` and `SceneItem.from_document` have no gate row, while `Spawn` and `Spawn.from_document` do

`scene.py` isn't in `GATE_MODULES`, so `lint_gates` can't see the gap. The existing rows for `Spawn` were added by
hand, and `SceneItem` is its exact sibling: it reads from a scene document, and the outside-extent rejection is
tested in `tests/test_scene_v1.py` (line 132). Proposed fix (*unverified*): add `scene.py::SceneItem` (meets,
`tests/test_scene_v1.py`) and `scene.py::SceneItem.from_document` (no input) beside the Spawn rows.

### N2 (NIT) `src/simcore/core/body/stage2.py` (join): a second live body may join under a `body_key` that a live body already holds

Ran it (`p2.py`, "join dup key"): actor 1 joins as `k`, then actor 2 joins as `k` at the same spawn, and it
succeeds. bodies.md §6.2 says a `body_key` is persistent and "a rejoin keeps its `body_key` under a new `actor_id`".
That implies one live body per key, but stage 2 refuses only a non-increasing id. With two live bodies on one key,
`AgentReady.npc` / `AgentFailed.npc` (the actor's `body_key`, O201 R3) and provenance's creator (O137) each name two
bodies. This is a contract question for the owner, not a code defect against the text as written. If one live body per
key is intended, it needs a refusal code and a line in §6.2.

### N3 (NIT) `src/simcore/host/log_header.py::Header.read`: a log can carry a version/vocabulary pairing no writer ever produced

A v1-format header (5a's, which predates vocabulary 1) edited to `vocabulary: 1` reads, and its `move` record lines
read with it (ran it: accepted, `body_instance` null). A v2 header may likewise carry `vocabulary: 1` with
`body_instance: null`, and a join there is refused only line by line (`bad_version`). Replay still refuses such a log
by its world part, so nothing reaches state. But the reader accepts a form the writer can't emit, which the reader
otherwise refuses on principle ("the one line its record writes"). Proposed fix (*unverified*): in `Header.read`,
refuse a version-1 header whose vocabulary isn't 0, and a version-2 header with vocabulary ≥ 1 and a null
`body_instance`.

### N4 (NIT) `src/simcore/core/lines.py`: two small refusal-shape gaps

(a) `Join.__post_init__` refuses non-null `bindings` with no `field` (every sibling refusal names its field; an agent or
bug report gets `bad_shape` with nothing to point at); proposed `field="bindings"`. (b) `AgentReady`/`AgentFailed`
document `npc` as "the actor's `body_key`", but nothing checks it. An `agent_ready` for an actor with no body, or with
an `npc` that isn't its body's key, applies with no refusal (ran it: outcomes `[None]`, state unchanged). These are
host-stamped lines, so the risk is a host bug or a hand-edited log, not a client. Either check it at stage 2 or drop
the docstring's claim.

## Checked and clean

- Every v1 act's stage 1 refuses by code and field. Directions are canonicalised before they're logged, and a
  non-canonical logged direction is refused by `_record`'s "the line its record writes".
- `LogRecord` holds point-aimed kinds to record v1 with a null target, and `TickRule` holds each log's records to its
  vocabulary's version and `apply_us < tick_us`. A line is kept out of the `(actor_id, seq)` set, and its key makes a
  second line of one kind for one actor in one tick out of order.
- Header v0/v1 migrations: added members come in as null, and a v1 header that carries them is refused by the
  line-form check. Old logs read whole.
- Joins: the instance is read at the header's version only; an inline `version`, a non-mapping instance, more than 64
  stores and a line over 1 MiB are all refused.
- No refused act, line or join half-applied anything in the probes. `Simulation.step` checks the whole batch before
  anything applies.
- actions.yaml v2: v0 and v1 are refused by version with reasons, gaze ceilings are bounded `Whole(1, 4000)`, and
  `Kindle.check` judges in integer microseconds.
- The checkpoint has no file format yet (O113), so it isn't an untrusted input today. `restore` type-checks
  `bodies` and, given documents, holds them to the run's identity.
- Gate rows exist for every public callable in acts.py, lines.py and intent_log_v1.py, and the registered tests
  cover all three modules to 100% on their own.
