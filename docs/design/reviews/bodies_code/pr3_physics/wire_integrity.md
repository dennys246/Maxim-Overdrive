# Wire integrity: 5b PR (3a), `phase1/bodies-physics` at 5bbb6b2c

## What I read and ran

Read: the charter (`docs/code_review.md`, the Wire integrity row and contracts table), CLAUDE.md, `commits.txt`, and the
diff's hunks in `simulation.py`, `fields.py`, `tick_digest.py`, `body/digest_rows.py`, `body/part.py`, `body/world.py`,
`body/store.py`, `body/stage2.py`, `body/need_files.py`, `body/needs/registry.py`, `applier.py`, `imagination.py`,
`law.py`, `physics.py`, `walk.py`, `scripts/gate_rows*.py`. Outside the hunks: `host/log_header.py`, `host/recorder.py`,
`core/digest.py`, `core/checkpoint.py`, `core/stimuli/lanes.py`, `core/writers.py`, `core/refusals.py`,
`body/held_rows.py`, both slice spikes' `sim.py`, `spikes/specgen/{burn,protocol,m5_golden_recorder}.py`, the README,
the `v0`/`v1`/`v2` header and replay fixtures, `client/` (grepped for any bodies or needs decoder: none), and the owner
sections `sim_core.md` §2, §4, §6, §9; `bodies.md` §5.2, §7, §8.2, §13; `boundaries.md` §6.3; `tile_and_client.md`
§2.3; `sem_stimuli.md` §6.2, §7.4; O261, O262. Every consumer search was `grep -rn` over `<R>/tree` (src, scripts,
tests, spikes, client, docs, README).

Ran, in `<R>/work-wire_integrity/` (import path checked to be the copy):
- `pytest tests/test_replay.py test_intent_log.py test_tick_digest.py test_need_run.py test_checkpoint.py
  test_fields.py test_held_rows.py test_formats.py test_readme.py`: 3779 passed, 1 skipped; `test_readme.py` under
  `MAXIM_OVERDRIVE_ALL_TIERS=1`: 1 passed.
- `spikes/specgen/burn.check_engine()` on HEAD: `TypeError: Simulation.__init__() missing 1 required keyword-only
  argument: 'needs'`. Planted `needs=NeedRegistry(tick_us=CONFIG.tick_us)` in `burn.lit`: `check_engine()` returns
  `c6d4f10` (the M5 golden still matches). Restored; `diff` against the tree is clean.
- Brief point 4 probes (below): four hostile need-file documents through `NEED_FILE.read` + `NeedFile.from_document`,
  and a walk of every value a loaded file holds; and a hand-built `NeedFile` with a tuple vs a list.

## Counts

BLOCKER 0, SHOULD-FIX 4, NIT 4.

## Contracts table

| Contract (owner) | Producers before → after | Consumers outside the hunks | What each gets, before → after |
|---|---|---|---|
| `Simulation(world, *, config, needs, …)`, `from_scene(…, needs)`, `from_documents(…, needs)`: required keyword (sim_core §2, §4, §6) | — → caller passes a `NeedRegistry` | README; `tests/_sim.py`, `_log.py`, `_kindled.py`, 15 test modules; `spikes/slice/slice_server/sim.py`, `spikes/slice2/slice2_server/sim.py`; **`spikes/specgen/burn.py::lit`**; no src or scripts caller (host builds none) | All updated except `burn.lit`, which now raises `TypeError` (W1). sim_core §4's signature lines already name `needs` |
| `Simulation.restore(checkpoint, …)`: needs from the checkpoint (O261 R2) | — | 20+ test call sites | Unchanged call shape; restored run steps the checkpoint's registry |
| Header `registry` digest (boundaries §6.3) | `{fields: FIELDS, inputs}` → `{fields: assembled tuple (now with `perceivable` key and 2 held rows), inputs, needs: [...], couplings: [...]}` | `host/log_header.py` (WORLD_KEYS), replay's content check, `tests/fixtures/formats/v2/intent_log_header.json`, `replay/v2/alley.log`, `alley-raw2.log`, v0/v1 goldens | Every pre-3a log is refused at `registry` (and `navigation`), as the tests assert; the fixtures were re-recorded. Owner text places need files elsewhere (W3) |
| Header `navigation` digest (boundaries §6.3, tile WT-S3) | `NAVIGATION` with `sample_mm` → without it | same | Older v2 logs refused at `navigation` (tested). Owner text of the walk is stale (W2) |
| Header `laws` list | 3 fixed laws → plus `need/<n>`, `coupling/<c>` | `log_header._LAW` (WireName, `ListOf(…, 64)`), replay | Names pass `WireName` (no `:`); the 64 cap is new pressure (N4) |
| Tick digest member 8 (sim_core §9) | none → one record member per digested need field, between `actors` and `items` | `tick_digest.StateDigest._bodies`, checkpoint `members`, replay | Zero new members when no need is registered, so every digest without needs is unchanged; member names contain `.`, so none collides with `pilots`/`actors`/`items` |
| `BodySnapshot.points`, `.needs`; `BodyState(…, needs=)`; `BodyTick(…, needs, points)` | new required fields | `checkpoint.py` (carries `object`), `Simulation.restore`, `body/world.py` | Only in-hunk constructors; no outside constructor (grep). Checkpoint comment stale (N1) |
| Frame bodies part `needs` table (bodies §7.1) | `(actor_id,)` empty → `(actor_id u4, store u2, value i4)` | `frames.Frame.bodies`; `tests/test_need_run.py`; no protocol encoder, no client decoder yet (PR 4) | Matches §7.1's columns and 10 B row; i32 range guarded at load by `_scale` |
| `BodiesPart.of(state, events)` (was `(bodies, items, pilots, events)`) | — | `simulation._part` only | updated |
| `Navigation.walk_grid(…, stride=)`, `WalkGrid.build(…, stride=)`, `walk.clear(…, stride=)`, `pruned(…, stride=)` | new required kw | `body/paths.py`, `tests/test_walk*.py` | all updated |
| `LawInputs.tick/store/held`, `Physics(…, fields=)`, `run_tick(…, tick, store, held)` | defaults added | `heat.py`, `damage/*`, `test_heat.py`, `test_laws.py`, `test_need_laws.py` | Defaults keep every old caller's meaning |
| `fields.WRITERS` (+`applier`, `store`), `FieldSpec.perceivable`, `held_type`, `held_charged` (sim_core §6; generated `fields.md`) | — | `writers.py`, `tests/test_fields.py`, `stimuli/lanes.py::check_rows`, `_TOPOLOGY_FIELDS`, `render()` | `fields.md` regenerated and in sync (test passes). `check_rows` reads names only, never `perceivable`: Row.values reads the grid only, so no row can read a need or held field today; the held rows have no producer (W4) |
| `Applier.apply` removed; `_region_act` refuses `Imagine` | — | gate row → `Applier.apply_record`; `tests/test_act_validation.py`, `test_constructors.py`; `spikes/specgen/m5_golden_recorder.py` (already broken before: `Applier(world)` lacks `tick_us`) | Only the recorder still names it; pre-existing, not counted |
| `space_taken` reused for imagine (O262 R3; refusals.md) | judge's (no field) → plus `room_for`'s (`field="primitives"`) | `refusals.md` (stage 2 already), receipts (`sem_stimuli` §6.2 maps it to `accepted`) | Agents get `agent_text` (code and field) only through a receipt that is target-independent, so no new oracle; human text names ids the frame already publishes |
| `imagination.validate` (spec generator's scorer) | stage 1 + judge | `spikes/specgen/protocol.place_verdict`, specgen1b/1c | Unchanged on an empty grid; its docstring's claim is no longer true in a world with bodies (N2) |
| Gate rows | `Applier.apply` → `Applier.apply_record`; + `solid_cells`, `room_for`, `need_document`, `coupling_document` | `lint_gates.py` | `room_for`'s test file `tests/test_bodies.py` holds `test_room_for_refuses_…` (line 941) |
| `need_files._plain_doc` list branch (brief point 4) | removed | `need_document`, `coupling_document` → `digest` | See below: unreachable from the format; digest-neutral from a hand-built file |

## Brief point 4: `_plain_doc`'s removed branch

I could not reach it through a loaded file. Four hostile documents through `NEED_FILE.read` and `from_document`: a list
as a parameter's `value` is refused `not_finite`; a list as an extra `law` key, `unknown_field`; a list as a `stand_in`
entry, `bad_shape`; a list as an extra parameter key, `unknown_field`. A walk of every value a loaded probe file holds
(`law`, `params`, `stand_in`, each store's `params` and `initial`, each effector's `initial`) found no sequence: `bounds`
and `range` become `Range` and are written by `_range_doc`, and `wire_scale` by `list(...)`. A hand-built `NeedFile`
(a test's) with a tuple where a list was gives the same `digest(need_document(…))` as the list (probe printed
`True`), because `digest.canonical` writes every non-string `Sequence` the same way. The registry is only ever
digested (`identity["registry"] = digest(registry)`), never written out, so the removal changes no byte anywhere. The
claim holds; no finding.

## Findings

### W1 SHOULD-FIX: `spikes/specgen/burn.py::lit`: the M5 engine check crashes on the new required `needs=`

`lit` builds `Simulation(world, config=CONFIG)`. 3e481712 made `needs` a required keyword and updated both slice
spikes and the README, but not this caller. **Scenario:** run `spikes/specgen/test_spike.py` (run by hand, outside
`testpaths`) or `burn.check_engine()`: `TypeError: Simulation.__init__() missing 1 required keyword-only argument:
'needs'`, so M5 refuses to score for a reason that is not the errata E18 physics check it was built to make. Nothing in
the gate reaches it. **Fix, verified:** `needs=NeedRegistry(tick_us=CONFIG.tick_us)` in `lit`; with it,
`check_engine()` returns `c6d4f10`, so the golden still matches and the keyword is the only break.

### W2 SHOULD-FIX: `docs/design/tile_and_client.md` §2.3: the owner of path walking still describes the 50 mm samples

The crater fix changed the walk contract: `NAVIGATION` drops `sample_mm`; `walk.clear` and `pruned` check exactly the
footfalls at the posture's stride (`walk.footfalls`); the walk grid is keyed by stride and A\* refuses a leg whose
in-between footfalls aren't walkable (`WalkGrid.legs`). §2.3, which `bodies.md` §13 names as edited in place by 5b,
still says the walk grid is "a node free iff …" with "A\*: 8-connected, … no corner cutting", and that pruning keeps
the farthest waypoint "whose segment passes the node test sampled every ≤ 50 mm". The tree's own record of the change
is only the Known gap's "Closed, the crater rim" bullet and code docstrings. **Scenario:** step 5b PR (4) or the
client team reimplements or reviews planning from §2.3. It reproduces the 50 mm sampler and its plans differ from the
server's at 0.05 m on the crater scene (the 32 mm rim stretch), and a reviewer checking "does the code match the
owner" finds `sample_mm` missing from the header digest with no owner text explaining it. **Fix (unverified):**
amend §2.3's walk grid, A\* and pruning lines in place to the footfall rule and the stride key, and cite the owner's
2026-12-21 ruling. No decision record carries that ruling today (grepped `docs/design/decisions/` for "crater" and
"footfall").

### W3 SHOULD-FIX: `boundaries.md` §6.3 vs O261 R3: where the need files' digest sits has two owners

§6.3 (the header's owner) lists "the body archetypes, item types, need and coupling files, spawns" together. In the
v2 header fixture, archetypes and item types are `content` entries, by logical name and version. O261 R3 instead puts
every need and coupling file inside the `registry` digest ("the header gains no key"), and `Simulation.identity` does
that. §6.3 wasn't edited. **Scenario:** the session that ships `data/needs/*.yaml` through `inputs.build`, reading
§6.3, adds them as `content` entries too. A need edit then refuses a log at both `content` and `registry`, and the
`content` entry carries no need-file version the registry digest lacks, or the other way round. A replay report
names a mismatch the owner text doesn't predict. This is a contract stated in a decision record rather than its owner
section (charter, "One owner per contract"). **Fix (unverified):** edit §6.3 in place to say need and coupling files
are digested inside `registry` (O261 R3), and drop them from the content list.

### W4 SHOULD-FIX: `src/simcore/core/fields.py::FIELDS` `held_type`, `held_charged`: registered with a writer and a container that nothing produces

Both rows are registered perceivable, with writer `applier` and container `held rows`, and they now enter the header's
`registry` digest. On the shipped path nothing writes or stores them. `held_rows.held_rows` has no caller outside
`tests/test_held_rows.py` (grep). The applier never calls it. `BodyState`, the frame and the checkpoint hold no
`held rows` container. `held_rows.py`'s docstring says "World-side state only (O175 R4)", but no state exists. The
commit message bullet ("The held-thing rows … derived from the item table through held_rows.pays") and O261 R6
("the one writer of the held-thing rows") describe a write that doesn't happen. **Scenario:** the self-state receipt
model (`phase1/agents`) declares `reads=("held_type",)`. `sem_stimuli` §7.4's completeness check (a perceivable
registered field) passes, but there is no array to read and no window the applier writes it in. The registry, which is
"the writers' one owner" (sim_core §6), was wrong from the day it was digested. The digest is also already committed in
the v2 golden, so making the rows real later moves the `registry` digest a second time. **Fix (unverified):** either
produce the rows (derived per tick in the frame or store, with the applier as the actual writer) or register them
when their producer lands. Either way, the R6 wording should match what the code does. Architecture owns whether R6
stands. This finding is only that the contract has no producer.

### N1 NIT: `src/simcore/core/checkpoint.py::Checkpoint.bodies` comment says "§9 members 6, 7 and 9's state"

The `BodySnapshot` it carries now holds member 8's state (`points`) and the `NeedRegistry` too (`body/world.py`'s
docstring says "6, 7, 8 and 9"). A step-9 save writer reading this comment would serialize the old three members and
drop `points` and `needs`.

### N2 NIT: `src/simcore/core/imagination.py::validate` docstring (and `spikes/specgen/protocol.py:268`)

It says `judge` is "the one judgement stage 2 makes too", and that at a world's budget "the verdict is the one a record
gets in that world". After O262, stage 2 also runs `stage2.room_for`. In a world with a resting item or a standing
body, `validate` says yes and the record is refused `space_taken`. The scorer's own use (a fresh empty grid) is
unaffected, so this is a claim fix only.

### N3 NIT: `space_taken`'s `field` now tells apart the two causes

`judge`'s refusal carries no field, while `room_for`'s carries `"primitives"`, so `agent_text` gives `space_taken` versus
`space_taken (primitives)`: terrain in the way versus a body or item in the way. Today the receipt path maps
stage-2 imagine refusals to `accepted` (`sem_stimuli` §6.2), so no NPC sees it. The day a target-dependent receipt
kind returns, this becomes a one-bit oracle for a hidden body or item behind a wall. Worth one line in O262 R3, or the
same field for both.

### N4 NIT: header `laws` is capped at 64 entries (`log_header._LAW` list), and need and coupling laws now join it

`NeedRegistry` doesn't cap needs or couplings. A world with more than 61 of them simulates, but
`recorder.header_of` refuses to record it. The refusal is loud, since it reads the header back, but it comes at the
first log rather than at registration.

## Checked, no finding

- Member 8 is empty without needs, so every golden digest is unchanged by it. Member names can't collide.
  Copy-on-write in `PointsDraft.writable` means a checkpoint's `points` is never mutated after it is taken.
- The `needs` table's `store` index uses the same `NeedRegistry.stores()` list that `welcome` is to carry (PR 4), and
  `value` cannot pass i32 (checked at load by `_scale`). No client or protocol consumer exists yet.
- `check_rows` and `_TOPOLOGY_FIELDS` still read `fields.FIELDS`, not the assembled tuple. `Row.values(grid)` reads
  only the grid, so no row can read a need field today; the trigger is the first body-reading row.
- Every renamed or re-keyworded internal call (`walk_grid`, `WalkGrid.build`, `clear`, `pruned`, `BodiesPart.of`,
  `run_tick`, `Physics(fields=)`) has no caller outside the hunks except tests, all updated.
- `README.md`'s example runs (`test_readme.py` under ALL_TIERS: passed).
