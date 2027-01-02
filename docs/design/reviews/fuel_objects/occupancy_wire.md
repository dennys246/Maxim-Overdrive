# Wire integrity review: step 6.0b PR (3) occupancy (uncommitted, base b0bea6ac)

Lens: contracts on the wire and on every boundary a value crosses. Read in export `occ_export_wire`. No BLOCKER;
two SHOULD-FIX, two NITs.

## Findings

**W-1. SHOULD-FIX. `src/simcore/adapters/sem/bridge.py::region_parts`: the new early return runs before the gate
checks the region name, so a non-string name now crashes with `TypeError` instead of the coded `no_region`.**
`region_parts` is a registered trust gate (`scripts/gate_rows.py`: `bridge.py::region_parts`, `Gate(_V, _ACT,
"meets")`). At base its first act was `RegionInstrument(frames, region, q)`, which refuses anything that is not a known
string region `Refused(no_region)`. The diff puts `if region in frames.latest.object_only` first. `x in frozenset`
hashes `x`, so a list or dict region raises a bare TypeError before any check runs.
Failure scenario: `to_maxim_entity(port, frames, ["rod"])` (a region name taken from a tool call or an LLM-shaped
document) raises `TypeError: cannot use 'list' as a set element` where it raised `Refused(no_region)`. A caller
that catches `Refused`/`ValueError` at the membrane now crashes. No test covers a non-string region at this gate,
which is why nothing went red.
Ran: probe in the export: `["rod"]` and `{"a":1}` give `TypeError` with code None; `5` and `None` give
`Refused no_region`.
Fix (verified): move the object-only return below the sensors line, so the instruments check the name first:
`sensors = {q: RegionInstrument(...)}` then `if region in frames.latest.object_only: return {}, {}`. With that change
`["rod"]` and `{"a":1}` refuse `no_region`, `"rod"` still gives `({}, {})`, and `tests/test_object_only.py`,
`test_sem_bridge.py` and `test_act_validation.py` pass (248 passed, 1 skipped, 4 xfailed; the xfails and the skip
are already there). Add a test for a non-string region at `region_parts`. (The reorder builds four instruments and
then drops them; a name check of its own would avoid that but would repeat `RegionInstrument`'s check. The author
picks.)

**W-2. SHOULD-FIX. `src/simcore/core/simulation.py::Simulation.restore` / `checkpoint.py::Checkpoint.check`: a
checkpoint whose frame's `object_only` disagrees with its fuel store is adopted, and then the two halves of the
predicate disagree.**
`Frame.object_only` is a new part of the state a checkpoint carries (`Checkpoint.frame`). It is not digested, so the
member digests can't catch it, and `Checkpoint.check` is there for exactly that case: "refuse a checkpoint whose parts
disagree with each other where the member digests can't see it". It checks the frame's tick, grid and clock, but not
the new field. The predicate now has two live sources. The applier re-derives it from the fuel store
(`_check_region`). The bridge and `Frame.reading` read the frame's copy.
Failure scenario (reproduced): take `sim.checkpoint()` on the rod-and-board world and replace the frame with
`object_only=frozenset()`. `Simulation.restore` accepts it, and `frames.latest.reading("rod", "integrity")` returns
**0.0** and `temperature_max` returns **nan**. Those are the measurements O215 exists to forbid. Replace it with
`{"crate", "nonexistent"}` instead, and readings of the crate are refused `object_only_region` while the applier
still accepts strikes on the crate. Today only an in-process caller can build such a checkpoint, but step 9's save
serializes this object (`sim_core.md` §9; delta-2 review W2-4 asked which of "saved or re-derived" applies, and the
build answers neither).
Fix (verified): in `restore`, after the fuel type checks, refuse when `checkpoint.frame.object_only !=
object_only(fuel.tables, checkpoint.frame.cells.regions)` (ValueError). In the export this refuses the tampered
checkpoint, restores the real one with `{'rod', 'board'}`, and `test_checkpoint.py`, `test_object_only.py` and
`test_replay.py` pass (81 passed). Caveat: this equality holds only while object rows change in ticks that publish
(W2-4). Once a row can change in a tick whose publication raises (`test_a_restore_after_a_publication_that_raised_…`),
the right rule is to re-derive from the frame's own tick, not to compare with the store at rest. Say which rule holds
in §2 or in the build step.

**W-3. NIT. `src/simcore/core/refusals.py::CLASSES[OBJECT_ONLY_REGION]`: the class says stage 2 only, but `Frame.reading`
also raises the code.** The inline comment says so, but `docs/generated/refusals.md` (the artifact readers use) shows
`stage 2 | built`, with no sign of the reading site. No consumer maps a reading refusal to a `Stage` today
(`receipts.receipt_kind` would refuse it as "never given at …" only if someone logged it with another stage), so
nothing breaks. A reader of the generated table, though, can't learn that the code arises outside an intent. Fix
(unverified): record it in the `producer` note, or accept the comment as the record.

**W-4. NIT. `bridge.py::region_parts` / `RegionInstrument` / `StructureModulator`: the object-only rule lives only in
`region_parts`.** The two public constructors still accept an object-only region. A `RegionInstrument` built directly
on `"rod"` then raises `Refused(object_only_region)` from `value()`/`read()`. A `StructureModulator` on `"rod"` offers
`strike` and returns `"object_only_region"` as agent text (D15 says target facts are never told, and on the agents
path `receipts` maps it to `accepted` as the test pins). Both are refusals, so nothing silent, and the gate table
names `region_parts` as where Maxim's entities come from. Also, `region_parts` decides from `frames.latest` when it is
called, so an entity built before a region became object-only keeps its parts (this can't happen in 6.0b, where rows
exist only from construction). Record it against the step that first lets rows appear mid-run (`imagine` of objects,
S3).

## The coordinator's questions

- **Does `Frame.object_only` reach snapshot encoding, and should it?** No, and it should not (§5.6: no objects on
  the wire). `protocol/encoding.py::snapshot` takes a `CellFrame` (`frame.cells`), not `Frame`, and the cell-frame
  grammar (`frame_header.py`, `grammar.py`) carries `regions_version` and no region table. An object-only region has no
  cells, so its id never appears in the `region_id` channel either. `Frame` is never `asdict`-serialized; the stimuli
  `BoundFrame` is built from its own document. Watch for it at step 7: `replies.py`'s docstring plans a welcome that
  carries zones and the regions version. If a region table reaches the wire there, object-only names would go with it
  unless the step excludes them.
- **Is every place that lists refusal codes reached?** Yes, as far as I found: `RefusalCode` is appended last;
  `CLASSES` has the row (the module's import check would fail otherwise); `tick_digest.REFUSAL_NUMBER` numbers by
  enum order, so 75 is appended and the earlier numbers don't move (`test_digest_numbers.py` passes;
  `docs/generated/digest_numbers.md` shows `refusal | 75 | object_only_region`); `docs/generated/refusals.md` has
  the row; `tests/test_refusals.py::SHIPPED` and `test_stimuli_rows._EXPECTED_STAGE_2` list it. `agent_text` is
  generic (`code.value`). The client lists no refusal codes: `grep region_gone|object_ids_exhausted client/` finds
  nothing, and `docs/generated/protocol.md` doesn't list them either. The wire `error` reply carries `code.value`,
  but the server sends it only for decode, stage-1 and handshake refusals, never for a stage-2 outcome.
- **Is the intent log or replay format affected?** No format change. A log records intents
  (`intents.record_document`), not outcomes. A stage-2 refusal is re-derived on replay, and it enters the tick digest
  through member 5's refusal number. The applier's results do change for worlds with fuel objects: strikes on
  object-only regions, and O299's ownership beside a rod. But no committed replay log or shipped scene holds a fuel
  object: `data/world` has none, `tests/fixtures/scenes/alley_box.yaml` has `fuel: []`, and the v3 `scene.yaml` is a
  format fixture with no log. So no golden moves, and replay's bit-identity is promised on one build only.
- **Is a protocol version bump or a golden fixture needed?** No wire bump: nothing on the wire changed. No new golden:
  the digest numbering is append-only and held by `lint_digest_numbers`/`test_digest_numbers`.
- **Does each fix ship with a caller?** Yes. `fuel.object_only` is called by `Simulation.__init__` (frame 0),
  `Simulation._publish` and `Applier._check_region`; `fuel.object_holds` by `Applier._on_region`; `Frame.object_only`
  is read by `Frame.reading` and by `bridge.region_parts` through `Observation` (the protocol member is what
  `FrameSource.latest` is typed as); `region_parts` is on the shipped path through `to_maxim_entity`. `Frame` is built
  at only two sites, both of which pass the required kw-only field; no other `Observation` exists.
- **Is any contract stated in two places?** Nothing new that drifts. The predicate has one definition,
  `fuel.object_only`, used by both derivations. `fire_solid.md` §2 owns the rule, and its table row now points to
  O299. O299's ten points are in the record and in `object_holds`'s docstring, which is a decision and its
  implementation, not two contracts. The exception is W-2: the *value* exists twice (frame and store) and nothing
  ties the two together on restore.

## Checked and sound

Stage-2 order in `_check_region`: unknown, then air, then object-only, then gone, so a gone cell region still refuses
`region_gone` (tested). `Frame.reading` checks the name before the object-only set, so an unknown region is still
`ValueError` and nothing crashes there. `Frame.object_only` is kw-only and has no default, so a publisher can't omit
it. `test_frames`'s pin on `Observation`'s surface was updated on purpose (W2-4 asked for this). Ran:
`test_object_only`, `test_refusals`, `test_stimuli_rows`, `test_frames`, `test_sem_bridge`, `test_act_validation`,
`test_wire`, `test_replay` (746 passed, 2 skipped, 4 xfailed), then `test_checkpoint` and `test_digest_numbers` (54
passed).

## Not checked

I didn't check O299's geometry (the Physics lens owns that). I didn't run the full gate, mypy, ruff or
`lint_standards.py`. I didn't regenerate the generated documents myself: I trusted `test_digest_numbers` and
`test_refusals`. I didn't run the Godot client tests (the client is unchanged).
