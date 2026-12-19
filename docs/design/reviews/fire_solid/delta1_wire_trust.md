## Wire and trust: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

I read my prior round (`status_wire_trust.md`), the amendment's fold table (`amendment.md`, taken as the author's
claims), the whole diff, and O215–O220 in `docs/design/decisions/fire_model/`. I then read, at 4f9dfe0b, `fire_solid.md`
in full, the 6.0b, 6.1 and step 9 plans, `checklists.md` ("Step 5a" §5.1, "Step 9", S3), `subcell_solids.md` §3.1, §12,
`sim_core.md` §5.1, §6, §9, §12, `boundaries.md` §6.3 and `world_model.md` §8 (the face table). Code read:
`simulation.py::_run`, `applier.py` (`apply`, `_imagine`, `_check_region`, `_on_region`), `frames.py` (`Observation`,
`Frame.reading`), `reductions.py` (`region_integrity`), `adapters/sem/bridge.py` (`RegionInstrument`, `region_parts`),
`grid.py` (`RegionEntry`, `Region`), `imagination.py::_within_world_rules`, `scene.py::boxes_overlap`,
`tick_digest.py::combine`, `refusals.py` (codes, `Stage`, `CLASSES`), `fields.py` (the reserved fuel and SEM tables),
`tests/test_fields.py` and `scripts/gate_rows.py`. Commands were read-only (`git diff`, `grep`, `sed`); I ran no tests.

### Status table

| Id | Status | Evidence |
|---|---|---|
| WT-B1 | fixed | The step that makes object-only regions now carries the refusal. O215 states the rule; `fire_solid.md` §2 (lines 125–127, and the `_check_region`, `region_parts` and `Frame.reading` rows, 136, 139, 140) refuses acts and readings with `object_only_region`, and §5.3 line 373 lists the code. `6_0b_fuel_objects.md` item 2 builds it with "a test per act and per reading", its files list now has `frames.py` and `sem/bridge.py` ("O215's refusal only"), and its exit test requires `RefusalCode.OBJECT_ONLY_REGION`. `checklists.md` S3 no longer holds the refusal back. Against the code: the applier sees the world, so `_check_region` can refuse before `_strike`, and the cratered floor from my failure scenario can't happen. The reading half is specified, but the channel `Frame` and `region_parts` would use to learn that a region holds only objects is not; that is new finding N2, not this row. |
| WT-B2 | fixed | `9_save_v0.md` item 4 (lines 25–27) takes the fuel store "as `fire_solid.md` §5.5 says": tables and counter, `contact` rebuilt and never read, name maps for `recipe_id` and `region_id`, offset, node-count and node-rule checks, and conservation, each refusal tested. `checklists.md` "Step 9" (line 513) adds the same item. Step 9 item 1 takes "every member `sim_core.md` §9 lists at your base", and the 6.0b plan's files include `sim_core.md` §9 in place, so the members reach §9 before step 9 starts. What §5.5's list omits (skins) is new finding N4. |
| WT-N1 | fixed | O219 rules the break, and it matches the code: `tick_digest.combine` (line 98) hashes each member's name, dtype, ndim and shape even with no rows. §5.4 (lines 377–378) says "the members change every tick's digest, empty or not"; §2's digest row says "a named break (O219)"; §6's identity row now holds only the pre-6.0b members unchanged, which is testable because each member keeps its own digest (§9). 6.0b item 7 names the break and re-records the replay golden on CI's image, as §12 requires. Old logs can't replay silently against the new members: the header's registry digest and version are refused on mismatch (`boundaries.md` §6.3), and 6.0b's registry writers change them. The reserved `fuel_pending` still listed as digested is new finding N1. |
| WT NIT (footprint only implied, §1.3) | fixed | §1.3 lines 83–84: "Today's footprint refusal (`imagination._within_world_rules`) still applies to every fuel entry." That closes the crater-in-a-wall scenario, and §2's `_on_region` row ("no fuel sits in a solid footprint") now rests on stated text. The clause sits awkwardly next to the 1 mm tolerance; that is new finding N7. |

### New findings

**N1. SHOULD-FIX. `src/simcore/core/fields.py` (`fuel_pending`), `docs/design/sim_core.md::§5.1`,
`docs/plans/checklists.md::Step 5a`, `docs/design/subcell_solids.md::§3.1`: `pending` is gone from the design but still
lives in its contract's owner and three citations.** O216 says "nothing is held between batches, so no `pending` table is
digested or saved", and the diff takes `pending` out of `fire_solid.md`. Four places still have it:
- The field registry, which is code-primary and the one owner of "saved" and "digested" (`sim_core.md` §6), reserves
  `fuel_pending` as saved and digested (`fields.py` line 95, `docs/generated/fields.md`).
- `tests/test_fields.py` lines 65 and 84 pin that exact list of reserved names.
- `sim_core.md` §5.1 (line 137) cites "`fire_solid.md` §1.4's `pending` and id counter, whose timing §1.4 owns".
- `checklists.md` line 68 and `subcell_solids.md` line 91 cite it as live.

The 6.0b plan's item 1 points its builder at that checklist item, and nothing in 6.0b's scope retires the field.

*Failure scenario:* the 6.0b builder follows the registry and the checklist and builds a digested, saved `fuel_pending`
member that nothing writes, so a member O216 says doesn't exist enters §9. Step 9 then saves it, because its item 1
takes every §9 member. Or the builder drops it on its own reading, turns the `test_fields.py` pin red, and edits a
contract the plan didn't give it.

*Fix (unverified):* 6.0b's item 1 retires `fuel_pending` (the registry entry, both pins and `fields.md`), and the three
citations change to §1.4's batch insertion and the id counter.

**N2. SHOULD-FIX. `fire_solid.md::§2` (the `Frame.reading`, `region_parts` and `Observation` rows), with
`frames.py::Observation`: the channel through which a frame or the membrane learns that a region is object-only is
unstated, and the frame's own data can't tell.** An object-only region and a gone region look the same in a frame. A
region row is `id`, `footprint`, `solid` (`grid.RegionEntry`), and in both cases `cells` is empty. "Gone" is defined as
"authored geometry took every cell" (`applier._check_region`), so a gone region has no cells either. §2 keeps
`Frame.is_solid`, `Observation.is_solid` and `CellFrame.solid` "unchanged". §5.6 makes `FuelFrame` step 7's work,
computed on the encoder's request, and "unread by `adapters.sem`". `region_parts` reads only `frames.latest.is_solid`.
O215 therefore needs either a new `Observation` member or a new region-row field, and the design names neither. That is
an interface between core and membrane, which makes it contract (CLAUDE.md, "A design document holds the contract").

*Failure scenario:* the builder takes one of the three obvious routes, and each breaks something stated:
- **A `RegionEntry` field.** Digest member 4 hashes each region's row (`sim_core.md` §9), so every fuel-free region's
  digest moves, and §6's "every pre-6.0b member's digest unchanged" goes red or is rewritten.
- **Reading `FuelFrame`.** That breaks §5.6's leak rule, and `FuelFrame` doesn't exist until step 7.
- **"No cells means object-only".** Gone regions then start refusing as `object_only_region` instead of `region_gone`.
  Old records' refusal numbers in digest member 5 change, and today's `region_gone` tests fail.

The code's class has the same gap. `object_only_region` needs a `RefusalClass` (`refusals.py::CLASSES`), and a
`Frame.reading` refusal fits none of `Stage`'s values (decode, stage 1, membrane, stage 2, authority, handshake, load).

*Fix (unverified):* §2 names the member and its source, digested or not, and the code's stages.

**N3. SHOULD-FIX. `fire_solid.md::§1.3` "Regions" and §2's `grid.Region.solid` row ("unchanged"): the region-table
row of a fuel object (`solid`, `footprint`) is unstated, and for a scene `fuel:` entry it is undefined.** `solid` is
set at `paint` (`mid != AIR_ID`) or is `True` when imagined. A scene `fuel:` entry paints nothing, so its value has no
rule. `_check_region` tests `not solid` before anything else.

*Failure scenario:*
- **One plank, two codes.** A plank authored in a scene gets `solid=False`, and a `strike` on it is refused `not_solid`.
  The same plank imagined is refused `object_only_region`. O215's "a test per act" passes on whichever route the test
  uses, and digest member 4 differs between the two routes.
- **The 1 mm rule unreachable.** If fuel regions are solid with an axis-aligned bounding-box footprint, §1.3's newly
  stated footprint refusal (`_within_world_rules` refuses any solid region whose footprint box overlaps) refuses a
  second rod inside a diagonal rod's box even where the two don't touch. §1.3's 1 mm metric rule between fuel objects
  can then never be reached.

*Fix (unverified):* §1.3 states the row: `solid`'s value for both routes, and whether a fuel region's footprint takes
part in the footprint refusal.

**N4. SHOULD-FIX. `fire_solid.md::§5.4` and `§5.5`, against §3.2's skin (O217): the skin's state is in neither the
digest list nor the save list.** §3.2 puts the skin's 1D profile in "world_model §8's face table", and O217 makes it
about 96 mm deep, with its own nodes. §5.4 digests "every `FuelStore` table but `contact`, with the counter". §5.5
saves the same. `world_model.md` §8 declares the face table, but `fields.py` reserves no face field. §6's rebuild test
claims "the tables are the whole state", yet skin temperatures are carried state that no listed table holds.

*Failure scenario:*
- **Replay.** 6.0b digests the `FuelStore` only. A replay that orders contact clusters differently drifts in skin
  temperature, and the digest doesn't show it until the drift reaches an object node.
- **Save.** Step 9 builds the save from §5.5 and drops the skins. A load resets each contact face to the cell mean, and
  heavy mode fails at step 9 with the cause in this design.

*Fix (unverified):* §5.4 and §5.5 name the skin rows (face table) as digested and saved, with their load checks.

**N5. SHOULD-FIX. `sim_core.md::§5.1` (`contact_exchange`) and `fields.py` (`contact_exchange`, reserved, saved,
digested), against O218 and §3.2's new scheme.** The two contracts describe incompatible exchanges:
- §5.1 has "contact's exchange with the solid" as the field `contact_exchange`, "written by contact each tick it runs,
  read and reset by the solid law at its physics step, saved". It also says laws couple only through fields.
- O218 makes contact "one implicit solve over an object's nodes and the skins it touches". It rejects a flux computed
  on one side and handed to the other because that overshoots.

§7's placement still splits the work into `solid.py` and `coupling.py`. The diff doesn't say what `contact_exchange`
holds under O218, or which law owns the joint solve, and that field is a saved, digested member.

*Failure scenario:* to satisfy §5.1, the 6.0b builder routes contact through `contact_exchange` as a handed-over flux,
which is the scheme O218 rejected. Or the builder does the joint solve and leaves `contact_exchange` a reserved,
digested, saved member with no writer, which step 9 then saves. This overlaps the Architecture and Physics lenses. I
raise it here for the saved member.

*Fix (unverified):* `fire_solid.md` §3.2 or `sim_core.md` §5.1 states the field's meaning under O218, or retires it
from the contact path.

**N6. SHOULD-FIX (outside this lens, found in the diff). `docs/plans/next_steps/6_1_solid.md::Exit test`: the diff
reflowed the fenced block into prose.** Lines 87–91 now read "```bash set -e test -f src/simcore/core/solid.py
grep -rqn …", wrapped at the comment columns. The fence's info string swallows the first commands, the comments run into
the following commands, and the `&& exit 1` guard has merged into a comment line. As written, the exit test can't be
pasted and run, so 6.1's exit is unenforceable. *Fix (verified by reading the base):* restore the block from 82452e6.

**N7. NIT. `fire_solid.md::§1.3` lines 82–84: with the footprint clause, the "by more than 1 mm" tolerance against
solid regions can't be reached.** `boxes_overlap` is strict (`scene.py` line 162), so any interpenetration of a solid
region's footprint is `space_taken`. §1.3 admits up to 1 mm of overlap with "any solid region's present geometry", and
for box solids the footprint is that geometry.

*Failure scenario:* a slab resting 0.5 mm into a concrete floor is refused `space_taken` by the footprint rule, though
the metric rule admits it. A test written to the metric rule fails. One clause saying which rule wins closes it
(unverified).

Counts: 4 rows fixed, 0 open, 0 deferred, 0 rejected. New: 0 BLOCKER, 6 SHOULD-FIX, 1 NIT.
