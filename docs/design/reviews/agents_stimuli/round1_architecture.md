# Pre-push review, Architecture lens: agent line part 1 (`phase1/agents-stimuli`), round 1

- **Lens:** Architecture (`docs/code_review.md`): layering and import contracts, separation of concerns, one owner per
  contract, band-aids, invariants in types, size limits.
- **Commit:** `126efab0` on main `05556530`. **Date:** 2026-12-28.
- **Read:** the commit message; the whole diff (`<scratchpad>/review_diff.patch`), with every `src/` hunk read in full;
  in the export: `core/stimuli/{wire,schema,receipts,timing,lanes,__init__}.py`, `core/body/store.py` (`Found`,
  `PointsDraft`), `core/law.py`, `core/physics.py` (`check_laws`, `run_tick`), `core/body/needs/warmth.py`,
  `scripts/lint_need_names.py`, `pyproject.toml`'s `agents-reads-body-frames`, `tests/test_laws.py`'s store-read
  tests, `sem_stimuli.md` §2.1, §4.1, §5, §6.2, §7.1 to §7.4, `sim_core.md` §5, `bodies.md` §8.2,
  `agent_channel.md` §4's `load` row and §8, the plan `agents_1_stimuli.md`, decisions O268 to O270.
- **Ran** (in my copy `<scratchpad>/mut_architecture`, `simcore.__file__` confirmed there): `lint-imports` (18 kept, 0
  broken); `lint_sizes.check_sizes` over `src/` and `scripts/` (no finding); `tests/test_tooling_config.py -k "agents or
  surface or membrane"` (11 passed); a probe test for ARCH-1 and the fix for it with `tests/test_laws.py` and
  `tests/test_simulation.py` (132 passed); a probe for ARCH-4.
- **Process slip, mine:** my first `lint-imports` ran with the export as its working directory and wrote
  `.import_linter_cache` there (21:14:11). I deleted it five seconds later; nothing else in the export was touched.
  Every later run was in my copy.

## Rulings on the brief's items

**Item 1, `Warmth.name` in `CORE_TEMPERATURE.reads`: the route §8.2 intends, not a way round the lint.** `bodies.md`
§8.2 lists "the stimulus models (each declares the stores it reads, the one statement of that relation)" among the
consumers, and bans the *literal*. The lint exists so a need is never named by a hidden string; an import is an edge
the import contracts can see. The coupling of `core_temperature` to warmth is real and already ruled: O278 makes
warmth's core node the row's sole producer and has it freeze the row's range, and `schema.py` imports
`warmth.CORE_TOP_K` for that range whatever the name's spelling. So the import adds no new dependency; it names the
existing one honestly. `body-protected` allows `simcore.core.stimuli` as an importer. One forward conflict, ARCH-6.

**Item 2, `host/agent_channel.py`: a consequence the ruling implies, not scope creep.** O270 moves `RUN_SEED_LIMIT`
out of `agent_data.py`. The only ways to leave `host/` untouched were a re-export from `agent_data` or a second
constant, each a second home for one value, which the one-owner rule forbids. The plan lists the file under "touched as
their consequence", and the change is the one import line. (Pre-existing and not this diff's: `agent_channel.py:85`
checks a run seed with its own bool/int/range test while `streams.py` uses `whole_number`; same bound, two checks.)

**Item 3a, `receipts.py` and `timing.py` off the adapters' reach: the right reading.** §7.3's adapters' row says
"gaining only ... `stimuli.wire`, `stimuli.schema`", and §6.2 gives the refusal-to-kind map to layer 6, never the
worker, so the worker has no use for either module. The forbidden list in `pyproject.toml` names both and
`lint-imports` keeps it. Their *placement* in `core/stimuli` is defensible (pure functions, no state, below every
caller) but the design was not told: ARCH-3.

**Item 3b, `core/physics.py`: a consequence, and in fact ruled.** O269's own text says "the orchestrator hands each
store law the held store through `HeldFor`", which is `physics.py`. The change is in scope. It is incomplete: ARCH-1.

## Findings

### ARCH-1 SHOULD-FIX `src/simcore/core/physics.py::Physics.run_tick`: a per-tick law that writes no `body_points` field is handed the un-narrowed store and the raw held store, so its body reads are neither refused nor seen by the lanes

**Defect.** O269's guarantee is "a read it didn't declare raises rather than go unseen by its lanes' keys". `run_tick`
builds `inputs = LawInputs(tick=tick, store=store, held=held)` once. Store laws get `own` (narrowed store, `HeldFor`).
Every other per-tick law, in both the `elif cells:` and `else:` branches, gets `inputs` itself: the store window
*not narrowed*, where `PointsDraft._check_read` lets every read through (`self._narrowed is None`), and `held`
unwrapped. `check_laws` forbids such a law from declaring any `store_reads`, so it has no honest way to declare a body
read either, and nothing stops it reading one.

**Failure scenario (run).** A per-tick law `t.cellaw`, `reads=("material",)`, `writes=("t.cell",)` (a cell field),
`store_reads=()`, whose step reads `inputs.store.read("t.other", 1)` and `inputs.held.read("t.other", 1)`.
`check_laws` accepts it; `run_tick(1.0, cells=False, tick=1, store=..., held=store.found())` runs both reads without a
raise; and `lane_key` for a row reading `t.cell`, with the feeder law that writes `t.other` in the tuple, gives
producers `(('t.cellaw', 1),)`: the feeder is missing, which is exactly A2's defect (a version bump of the feeder
leaves the lane key unchanged, D13). No shipped per-tick cell law exists today, so this is latent, but the first one
(a body heating the room's air is the obvious candidate) reopens A2 silently.

**Fix, verified.** In both non-store branches hand the law `replace(inputs, store=None, held=None)`. With that change
the probe goes red (`AttributeError` on `inputs.store`), and `tests/test_laws.py` plus `tests/test_simulation.py` stay
green (132 passed). A regression test like the probe should ship with it.

### ARCH-2 SHOULD-FIX `docs/design/sem_stimuli.md` §5 vs `docs/design/sim_core.md` §5: the lane-key closure rule is now stated in two places, and the owner is stale

**Defect.** The lane key's producers are `sem_stimuli.md` §5's contract: "the sorted `(law, version)` closure upstream
of its `reads` over the laws' declared reads, writes and Topology requests (O195)". The commit changed the closure
(`lanes.lane_key` now follows `store_reads` too) but did not edit §5; instead `sim_core.md` §5 gained "and lanes close
over them (O269)", and O269 restates it. `sim_core.md` §5 defines `store_reads` as distinct from `reads`, so §5's
"declared reads" doesn't cover it.

**Failure scenario.** Someone implementing the replay side of D13 (or the `stimuli-layers` / bound-lane work of part
4) from the lane's owner section builds the closure over `reads` and `writes` only and reproduces A2; or edits §5 later
and leaves `sim_core.md`'s copy behind. This is the stale-copy case CLAUDE.md's "one owner per contract" exists for.

**Fix, unverified.** In `sem_stimuli.md` §5 say "declared reads and store reads (`sim_core.md` §5)", and in
`sim_core.md` §5 drop "and lanes close over them" or make it a link to `sem_stimuli.md` §5. Net words about zero.

### ARCH-3 SHOULD-FIX `docs/design/sem_stimuli.md` §7.1 and §7.3: two new `core/stimuli` modules the design doesn't have

**Defect.** §7.1's module table is the placement contract, and §7.3's `stimuli-layers` row lists the package's layer
order (`run`, `registry | reduce | events`, `models`, `frame | schema`, `wire`). `receipts.py` and `timing.py` are in
neither. §6.2 still says "layer 6 maps them to kinds", while the map now lives in the stimuli package. The commit's
§7.1 erratum touched the `wire.py` and `schema.py` rows but not these.

**Failure scenario.** When the tissue row's PR writes `stimuli-layers` from §7.3, neither module is in any layer:
import-linter's `layers` contract leaves unlisted modules unconstrained, so `receipts.py` importing `run.py` or
`timing.py` importing `schema.py` (each an upward import) passes. And a reader of §6.2 looking for the receipt map in
layer 6's modules won't find it.

**Fix, unverified.** An erratum in place: name both in §7.1's stimuli rows (an existing row can take them, so the
document needn't grow) and add them to §7.3's `stimuli-layers` order (both sit just above `wire`, since `receipts`
imports `wire`), and have §6.2 say where the map lives.

### ARCH-4 SHOULD-FIX `src/simcore/core/stimuli/wire.py::MAX_BINDINGS`: one constant for three different limits, copied from `body.spec.MAX_POINTS` with no test holding them equal

**Defect.** `MAX_BINDINGS = 256` ("a body declares at most 256 points per site set: one binding each") bounds (a)
the sites in one binding, (b) the bindings in a table (`BindingTable`, `BINDING_TABLE`'s `ListOf`), and (c) the values
in a `BoundFrame`. Only (a) follows from `MAX_POINTS`. A table can legitimately bind more than one site set's worth:
one binding per skin point for `noci_heat` plus the core, or `thermo_skin` and `noci_heat` both per point. The value is
also a copy of `body.spec.MAX_POINTS` (which `wire.py` may not import, by the agents surface), and no test ties the two
together.

**Failure scenario (run).** 256 single-site `noci_heat` bindings over a 256-point skin plus one `core_temperature`
binding: `BindingTable(...)` raises `Refused: a binding table holds at most 256 bindings` for a table
`validate_bindings` would accept. Separately, raising `MAX_POINTS` to 512 refuses a 300-site area-mean `thermo_skin`
binding on a body the spec accepts, and no test notices. These limits are frozen into binding table v1 and
`BoundFrame` v1, so changing them later is a version bump.

**Fix, unverified.** Separate constants for sites per binding and for bindings per table (and so values per frame),
each derived from what bounds it (points per site set; the rows' receptors times the site sets), with a test in
`tests/` that the first equals `body.spec.MAX_POINTS`. The second number is a contract value for the owner.

### ARCH-5 SHOULD-FIX `src/simcore/core/stimuli/schema.py::bindings_digest`: the worker can't check a `bindings_digest` against its own table inside the agents surface

**Defect.** §3.2: "A `bindings_digest` (c14n) goes in `load` and every `BoundFrame`; the worker refuses a mismatch
with its own table" (`agent_channel.md` §8's `bindings_mismatch`). That needs the digest of the worker's own table.
`bindings_digest` is in `schema.py`, and the scheme is in `core/digest.py`. Both are on `agents-reads-body-frames`'
forbidden list. `binding_table_document` is in `wire.py`, but the digest over it isn't. Part 1 freezes this surface.

**Failure scenario.** Part 3 or 8 implements `bindings_mismatch` in `adapters/agents`. Importing
`schema.bindings_digest` or `core.digest` breaks `lint-imports`. The only route inside the contract is a second
implementation of `sha256/c14n-1` in the agents package: two owners of one digest scheme, which can drift (a float or
key-order rule changed in one) and refuse every frame as `build`, or accept a mismatched table.

**Fix, unverified (one fact checked).** `core/digest.py` imports only `hashlib`, `math`, `re` and `refusals`, so adding
it to `AGENTS_SURFACE` keeps the surface closed under imports. `bindings_digest` could then move to `wire.py`, beside
the document it digests. This changes O270's surface, so it is the owner's call. The alternative is a recorded ruling
that the worker compares digests as strings only and never computes one, with §3.2's "its own table" reworded to match.

### ARCH-6 NIT `src/simcore/core/stimuli/schema.py::CORE_TEMPERATURE`: the row's import of `body.needs.warmth` conflicts with §7.3's future models allowlist

**Defect.** Item 1's route is right for `schema.py` today. But §7.3's "models allowlist" (the tissue row's PR) lets
`core/stimuli/models/*` import only `stimuli.schema`, the field-reader type, `body.geometry`, `body.sites` and
`checks`, while §7.4 has each model declare its `reads`.

**Failure scenario.** When `core_temperature` gets its model (or its row's `reads` move into one), the model has to
name `warmth.core`: an import of `body.needs.warmth` breaks the allowlist, and a literal breaks `lint_need_names`.
Nothing permits it. Today's code doesn't hit this, so it is a NIT, deferred to the tissue row's PR as its trigger: that
PR has to say whether the model reads its fields through the row in `schema.py` or the allowlist gains need modules.

## Checked, no finding

- Layering: `lint-imports` 18 kept; `wire.py` imports only `checks`, `readonly`, `refusals`, numpy and stdlib;
  `stimuli/__init__.py` imports nothing; the closure tests pass; `HeldFor` in `law.py` imports `writers` only, which
  is lower.
- Size limits: no module, function or class over its limit (`check_sizes` returns none; `wire.py` 288 lines,
  `physics.py` 302, `store.py` 358).
- Invariants in types: `narrow(..., *, reads=...)` is a required keyword, so a call site that forgets reads is a
  `TypeError`; `store_reads` is a required protocol member, so mypy catches a law missing it.
- `PointsDraft.found()` and `.rows` are reachable unchecked, but a law sees the store as `StoreDraft`/`StoreReader`,
  which doesn't expose them, so mypy strict holds that. No finding.
- Callers: `receipt_kind`, `apply_tick`, `validate_bindings` and the codecs have test callers only. The plan rules this
  ("its only callers are tests until part 8", O19), so it isn't a "fix ships with a caller" breach.
- No band-aid or `TEMPORARY` marker; the quanta have one home (`schema.py`; `test_warmth.py` reads them).
- `sim_core.md` §5's cut removes "numba waits for a profile", the design's last mention of numba; `docs/roadmap.md`
  :159 still holds the rule, so nothing is lost.

## Status

| Id | Severity | Where | Status |
|---|---|---|---|
| ARCH-1 | SHOULD-FIX | `core/physics.py::Physics.run_tick` | open |
| ARCH-2 | SHOULD-FIX | `sem_stimuli.md` §5 / `sim_core.md` §5 | open |
| ARCH-3 | SHOULD-FIX | `sem_stimuli.md` §7.1, §7.3, §6.2 | open |
| ARCH-4 | SHOULD-FIX | `core/stimuli/wire.py::MAX_BINDINGS` | open |
| ARCH-5 | SHOULD-FIX | `core/stimuli/schema.py::bindings_digest` | open |
| ARCH-6 | NIT | `core/stimuli/schema.py::CORE_TEMPERATURE` | open |
