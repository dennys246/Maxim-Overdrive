# Wire integrity review: step 5b PR (2), world state and formats

## What I read and ran

Read: `pr2.diff` (all of `src/`, `data/`, `spikes/`, `pyproject.toml`, the doc hunks), the charter's Wire integrity
section, `5b_code.md`, `boundaries.md` §6.2–§6.3, `sim_core.md` §9 and §14, `tile_and_client.md` §2.2 and §3.2,
`fire_model.md` §5.4, `bodies.md` §13 and O221. For each contract the diff touches, I grepped the tree outside the
hunks for its producers and consumers: `src/`, `scripts/`, `tests/`, `spikes/` (sealed paths excluded), `client/`,
`docs/generated/`, `README.md`, `.github/`, `ci/` and the design and plan docs.

Ran, in my own copy (`<scratchpad>/review-pr2/wire-copy`, `PYTHONPATH` set to the copy, confirmed with
`simcore.__file__`):
- `pytest` on test_intent_log, test_replay, test_formats, test_tick_digest, test_sem_bridge, test_checkpoint,
  test_sem_lanes, test_validation, test_wire, test_frames, test_refusals, test_fields, test_bodies,
  test_act_validation, test_simulation, test_client_fixtures, test_fuel_fixtures, test_exposure, test_imagination,
  test_inputs, test_scene_v1, test_lint_gates, test_sem_compat, test_ownership, `spikes/slice/tests` and
  `spikes/slice2/tests`. Everything passed except two `test_validation` tests that call `git ls-files`, which the
  export can't run (an artefact of the export).
- `lint-imports`: 13 contracts kept. `lint_contracts.check_contracts` over the tree: no findings.
- The README quick-start snippet (in-process `Ignite` at the new default record v1): it runs, and the outcome
  carries `region=None`.
- A probe of `Recorder.step` with v0's region `douse` and with `ignite` on a vocabulary-1 log (finding N1).

## Counts

BLOCKER 0, SHOULD-FIX 1, NIT 4.

## The table

| Contract (owner) | Producers, before → after | Consumers outside the hunks | What each gets, before → after |
|---|---|---|---|
| Intent log format v1 → v2 (`boundaries.md` §6.3, `sim_core.md` §14) | `recorder.header_of` via `world_of`/`sem_of`, which moved from `intent_log` to `log_header` | `replay.py`, `recorder.py` (re-pointed in hunks); `tests/test_replay.py`, `test_intent_log.py`, `test_sem_lanes.py` import only `encode_line`, `read_log`, `tick_line`, `FORMS` and friends, which stayed in `intent_log`; `docs/plans/next_steps/validity_floor_build.md:105` imports `INTENT_LOG` from `intent_log` | Unchanged for all of them. `INTENT_LOG` is still importable from `intent_log` (it is imported there, though not in `__all__`), so the old plan's one-liner still prints the version, now 2. `docs/design/boundaries.md:461` still says "`intent_log.py`'s `HEADER`" (S1). |
| v0 and v1 migrations (`sim_core.md` §14 "Versions") | `from_v0`, then the new `from_v1` (null `body_instance`, null `navigation`); `Format.read` chains them (`schema.py:473`) | `tests/fixtures/replay/v0/`, `v1/`; `tests/fixtures/formats/v0/`, `v1/` `intent_log_*.json` | Before: v0 migrated to v1 and replayed. After: both read whole and migrate to v2, and replay refuses their world, naming `body_instance, content, navigation, registry, scene, tick_digest, vocabulary` (pinned exactly by `test_replay.py:403`). Line-form checks are per version (`FORMS` gains `1: (to_v1, _TICK)`, and v0 now goes through `to_v0(to_v1(..))`). |
| Header world part `WORLD_KEYS` += `body_instance`, `navigation` | `Simulation.identity` (`BODY_INSTANCE.version`, `digest(NAVIGATION)`) | `replay.replay`'s world comparison; `Header.world` | Every world now names both members, non-null. Logs from before bodies get null, so the world part is refused (as intended). |
| Header version checks: `tick_digest`, `vocabulary`, `protocol` | `Header.read`: exact equality → membership in `SCHEMES` (raw-1, raw-2) and `VOCABULARIES` (0, 1) | `read_log`, `Recorder` | Older schemes and vocabularies are read, then refused at the world part. A v2 header claiming raw-1 or vocabulary 0 is readable but never replayable. No writer produces one. |
| Record version 0 → 1 (`boundaries.md` §6.2: `target` null for point kinds) | `LogRecord` default `schema_version=RECORD_VERSION` (now 1) | In-process hosts: `spikes/slice/slice_server/sim.py:119`, `spikes/slice2/slice2_server/sim.py:129`, `spikes/specgen/burn.py:54`, `README.md:38`, `tests/test_exposure.py:29`, `tests/test_simulation.py`; `TickRule` | In-process hosts now build record v1 with `ignite` and the region-aimed `douse`. `Simulation.step` applies them (README run: success). A recorder refuses them: `ignite` as `unknown_kind`, but the region-aimed `douse` as `missing_field` (N1). `TickRule` holds a vocabulary-0 log to record v0 and a vocabulary-1 log to v1. |
| Action vocabulary 0 → 1 (`tile_and_client.md` §3.2, `intent.kinds` contract) | `intents.VOCABULARY = 1`, `VOCABULARIES`, `KIND_RANK` (lines 0–3, moves 20, acts 30, `ignite` 30) | `log_header.world_of`, `TickRule`, `read_record`, `LogRecord`; `boundaries.md` §6.2's rank list | Code ranks match §6.2 exactly. Vocabulary 1 = the four lines, the nine acts, `strike` and `imagine`, which matches §3.2 plus the lines. `read_record` is gated by kind per vocabulary. |
| `read_record(raw, what)` → `(…, *, vocabulary, body_instance_version)` | `intents.read_record` | `intent_log._record`, `recorder._line`, `tests/test_intent_log.py:93`; `scripts/records.py`'s `read_record` is an unrelated function | All callers are updated, and the keyword arguments are required, so a missed caller is a `TypeError`. |
| Lines `join`/`leave`/`agent_ready`/`agent_failed` (`boundaries.md` §6.2, `lines.py`) | New: `lines.read_line`, `Join.document` | `Simulation._check_batch` (no `apply_us` check, outside the intent-id set), `TickRule`, `applier.apply_record`, `tick_digest.outcome_row` (lifecycle `actor_id`, reason number) | Keys `(tick, rank, 0, actor, 0)` agree with §6.2. A join in a log whose header names no body-instance version is `bad_version`. |
| `parse_action(…)` → `(…, *, tick_us)`; `_ALLOWED_PARAMS` loses `ignite`/`extinguish` and gains the nine acts | `intents.parse_action` | `bridge.StructureModulator.execute`; tests (`test_lint_gates.py:193`, `test_constructors.py:239`, `test_act_validation.py`) | All callers pass `tick_us`. The bridge now short-circuits any affordance that isn't `strike` to `unknown_kind` before parsing, so a structure is never offered `kindle` or `move` (`test_sem_bridge.py:73` covers it). |
| Bridge `Port` gains `tick_us` | `bridge.Port` (a Protocol) | `tests/_sim.py::SteppingPort` (has it), `tests/test_sem_bridge.py:31` port; `scripts/gate_rows.py:413` row | Structural typing, so mypy holds the implementers to it. No shipped host implements `Port` yet. |
| Bridge affordances: `ignite`, `extinguish` removed (`fire_model.md` §5.4, `bodies.md` §6.1) | `StructureModulator.affordances`; `AFFORDANCE_OF = {Strike}` | `applier._NAME_OF` (re-adds `ignite`/`extinguish` names for in-process outcomes); Maxim's `generate_tools_for_entity` (`test_act_validation.py:484`); the exit test's grep; docs | NPCs lose both tools. Outcome names for in-process `Ignite`/`Extinguish` are unchanged ("ignite", "extinguish"). The table in `docs/design/fire_solid.md:138` that still lists them is a dated audit ("read at 396ae10"), not a contract. `lessons/8` is evidence from its own time. |
| Tick digest `sha256/raw-1` → `raw-2` (`sim_core.md` §9) | `tick_digest.SCHEME`, `_int` (signed), list values, `record_member(trailer)`; members `pilots`, `actors`, `items` from `body/digest_rows.py` | `Simulation._tick_digest`, `rest`, `checkpoint` (`_state_members`, `PER_TICK` now only `records`); `log_header.SCHEMES`; `tests/test_tick_digest.py` golden; the v2 replay golden; spike digests (`spikes/slice*/sim.py::digest`) | A non-negative int's bytes are unchanged, and an empty trailer adds no bytes. `pilots` moves from per tick (always empty) to state, with a live-count trailer. The spikes' `Sim.digest` hashes its own arrays, not the engine's scheme, so it is unaffected. `test_tick_digest`'s golden is re-recorded and its comment names the break. §9's prose differs from the bytes in two places (N3). |
| Checkpoint gains `bodies` (a `BodySnapshot`) | `Simulation.checkpoint` → `take(…, bodies=)` | `Simulation.restore` (type check), `tests/test_checkpoint.py:135` | A restore without a `BodySnapshot` is a `TypeError`. Body members 6, 7 and 9 are among `members`, so a snapshot that disagrees with its digests is refused at `_adopt`. Nothing serialises it yet (step 9). |
| Scene v1 → v2 (`items` required; v1 refused, repo-only) | `scene.SCENE` | `tests/fixtures/scenes/alley_box.yaml` (v2), `scripts/client_fixtures.py:56` and `scripts/fuel_fixtures.py:240` (read alley_box), `tests/_log.py` | Every scene YAML in the tree is v2 except the format fixtures v0 and v1, which are kept as refusal fixtures. The client and fuel fixtures regenerate identically (`test_client_fixtures`, `test_fuel_fixtures` green). `from_scene` without `body=` ignores a scene's items and spawns, as its docstring says. |
| `actions.yaml` v1 → v2 (`tile_and_client.md` §3.2): `ignite` → `kindle` (`max_duration_s`, `min_radius_m` 0.2), `gaze`; `max_radius_m`/`default_radius_m` gone | `limits.ACTION_LIMITS`, `data/world/actions.yaml` | `maxim_overdrive.data.action_limits`; both slice sims' `_check_fits_the_limits`; `Ignite.check`; `tests/test_validation.py:1183` | Slices: the check loses its 3.0 m maximum and its floor drops to 0.2 m. v0's `Ignite.check` now reads kindle's floor and no maximum (N2). The header's `budget` digest (imagine) is unchanged. |
| Frame gains `bodies: BodiesPart` | `Simulation._publish`, frame 0 | `protocol.encoding.snapshot`, the bridge's frame reads, `tests/test_frames.py:127` (`Frame(cells)` with the default) | The cell consumers are unchanged. No wire encoder reads the part yet (PR 4), and `PROTOCOL` stays 0, so `client/` and `client/tests/fixtures/wire/` are untouched (`test_wire` green). |
| Refusal codes (7 appended; producer strings dropped on 10; `duplicate_id` gains stage 2) | `refusals.py` | `tick_digest.REFUSAL_NUMBER` (enum order), `docs/generated/refusals.md`, `agent_text` via the bridge, `client/addons/engine/net/wire_read.gd` (strings only, none of the new ones) | Appended at the end, so existing numbers keep their place (`test_tick_digest.py:91`). Each newly "built" code has a producer in `src/` (grep counts 1–3 each; `coalesced` keeps its planned producer and has none). |
| `fields.UNITS`: `degC` removed, temperature → `celsius` | `fields.FIELDS` | `docs/generated/fields.md` (regenerated), the header `registry` digest, the `Unit()` converter (coupling and need files), lane rows | No `degC` remains in `src/`, `data/`, `content/` or `tests/`. It survives only in spikes' prose and research docs, which aren't consumers. The registry digest moves, so older logs are refused by `registry` (pinned). The protocol catalogue's `celsius` is its own vocabulary and is unchanged. |
| `inputs.build(documents)` → `(…, *, tick_us)`; `WorldDocuments` gains archetypes, item types, `type_index`; content gains 3 entries | `inputs.build` | `Simulation.from_documents`, `restore`, `tests/_log.py:126` | All callers updated. The default `type_index` hard-codes `version: 1` (N4). |
| `Simulation.step(Iterable[LogRecord])` → `Iterable[Record]`; `Applier(world)` → `(world, *, tick_us)` | `simulation`, `applier` | `log_step.step_tick`, spikes, tests; `spikes/specgen/m5_golden_recorder.py:57` | The spikes and tests are fine. `m5_golden_recorder.py` calls `Applier(world).apply(name, Ignite(…))`, already broken before this diff (`apply` needed `sources`/`resolve`). It is meant to be copied into an old checkout (its docstring says so), so it is not a consumer of this tree. |
| `Outcome.region` (new, defaulted) | `applier._body_act` (kindle) | `bridge._from`, spikes' `Outcome` use, `test_act_validation.py:1151` | A defaulted field: positional constructions still work, and the bridge never sees a kindle. |
| `intents.ActionRefused` moved to `acts` | `acts.py` | `intents` re-imports it; `bridge` imports from `acts` | Every `from simcore.core.intents import ActionRefused` still resolves. |

## Findings

### S1 SHOULD-FIX: `docs/design/boundaries.md::§6.3` ("Header v1 (O191)") and `docs/design/sim_core.md::§14` (first bullet) still describe header v1

The format whose version this PR bumps is owned by boundaries §6.3 (with sim_core §14). `bodies.md` §13 lists both
sections as ones 5b edits in place. After the diff:
- `boundaries.md:461` reads "**Header v1 (O191):** `intent_log.py`'s `HEADER` …". The schema is now
  `simcore/host/log_header.py::HEADER` at version 2, and no bullet states v2's two new world members as the header
  schema's members. §6.3's first and third bullets do name the body instance and the navigation constants in prose.
- `sim_core.md:298` reads "The intent log is a declared `Format` (v1, O191 …)". Its own "Versions" bullet, two lines
  further down, says v2.

Failure scenario: a reader (or the 6.0b or K1 session, which builds on this log) follows the owner's pointer to
`intent_log.py` for `HEADER` and finds nothing. Worse, they take "v1" as current and size a migration from the wrong
base. This is exactly the stale copy that "one owner per contract" exists to prevent.

Proposed fix (*unverified*): in §6.3, make the bullet "**Header v2 (5b):** `log_header.py`'s `HEADER`; v1 (O191) and
v0 migrate (`sim_core.md` §14)", and in §14 change "(v1, O191" to "(v2, 5b". Both are same-length edits, so the
word budget holds.

### N1 NIT: `src/simcore/host/intent_log.py::TickRule._check_one` admits by kind word, so v0's region-aimed `douse` reaches the recorder's read-back and is refused `missing_field`

`douse` names two typed forms: `Extinguish` in vocabulary 0 and `acts.Douse` in vocabulary 1. The vocabulary check
looks only at the word. Probe: `Recorder.step([LogRecord(kind="douse", target="crate", params=Extinguish())])` on a
`from_documents` world gives `Refused missing_field record 0.params: missing key(s) ['point_mm']`. The same with
`ignite` gives `unknown_kind … not in the log's vocabulary 1`. Nothing is logged in either case, so the O221 R4
claim ("admit them only at vocabulary 0") holds in effect. But the refusal names a fix (add `point_mm`) that would
turn the record into a different act. Fix (*unverified*): also hold `type(record.params)` to the vocabulary's typed
form in `_check_one` (for example, refuse `Extinguish`/`Ignite` params unless the vocabulary is 0) as
`unknown_kind`.

### N2 NIT: `src/simcore/core/intents.py::Ignite.check` reads `kindle`'s floor and no maximum; the slice spikes' comments and O221 R4 are now stale

After v2, v0's `Ignite.check` is `min_radius_m` (kindle's, 0.2 m) to `inf`, where it was 0.3 to 3.0 m. Both slice
sims' `_check_fits_the_limits` drop their maximum. `spikes/slice*/data/fuel.yaml:16–17` still says
`source_radius_m: 0.3  # … at the action limits' minimum` (now 0.2). O221 R4 says "No spike changes", but this diff
changes both slice sims. Nothing breaks: the slices use 0.3 m, and only in-process hosts build `Ignite`. Still, the
sphere-era safety ceiling on `ignite`'s size is gone with no note in the `TEMPORARY(phase1/torch-pilot)` marker. Fix
(*unverified*): state it in the marker's reason, and correct the two YAML comments.

### N3 NIT: `docs/design/sim_core.md::§9` doesn't fully state the raw-2 bytes the code hashes

- "a trailing counter follows the last row as a u64" (singular, unsigned). The code writes a trailer *tuple*
  through `row_bytes`: members 6 and 7 have one counter, member 9 has two (`next_item_id`, `rested_version`). The
  member list's own text does say member 9 carries both. Ints are signed `<q` when negative.
- Member names enter the tick digest's bytes. §9 names members 2–6 (`sources` … `pilots`) but not 7 and 9, which
  the code calls `actors` and `items` (`body/digest_rows.py::members`). It also doesn't say member 6's rows are the
  live rows followed by `(actor_id, ready_tick)` rows in a single row list (shape = live + ready).

A second implementation (the save format at step 9, or a cross-check tool) written from §9 alone can't reproduce
raw-2. Fix (*unverified*): "trailing counters follow the last row, as above", name `actors` and `items`, and say
that member 6's shape counts both row kinds.

### N4 NIT: `src/simcore/core/inputs.py::WorldDocuments.type_index` defaults to a hard-coded `{"version": 1, …}`

If `ITEM_TYPE_INDEX` moves to v2, every world built without item types (`WorldDocuments` with the defaults) is
refused `bad_version` by its own default. Fix (*unverified*): build the default from `ITEM_TYPE_INDEX.version`.

## Not findings (checked)

- Old intent-log names: every caller of `INTENT_LOG`, `Header`, `world_of`, `sem_of`, `TICK_MAX`, `BIT_ENTRIES` and
  `MAX_LANES` outside the hunks still resolves. Docstrings in `environment.py`, `replay.py` and `recorder.py` were
  re-pointed to `log_header`.
- Import contracts: `simcore.core.lines` and `inputs` are allowed body importers (O221 R2, `sem_stimuli.md` §7.3
  updated in place). The membrane forbids `lines` but allows indirect imports, so `bridge → intents → lines →
  body.spec` is permitted as written. `lint-imports` is green.
- Refusal-number stability, generated docs (`fields.md`, `refusals.md`, `schemas.txt`) and the v2 golden: its header
  says Linux-glibc-2.43 on x86_64, `raw-2`, vocabulary 1, and it carries every line and act kind except `ignite`.
