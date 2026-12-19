## Wire and trust: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

I started from my delta-1 report (`delta1_wire_trust.md`) and the fold table in `amendment.md` ("Fold of delta round
1"). I took every status there as the author's claim. I read the whole diff `e5e884b..865ebe0a`, then each section that
uses a contract the diff changes:
- `fire_solid.md` §1.3, §2, §3.2, §5.3–§5.5, §6 and §7's placement;
- `sim_core.md` §5.1 and §9;
- `subcell_solids.md` §2.3, §3.1, §4.3, §5 and §11.3–§11.4;
- `bodies.md`'s exchange-field rule;
- `sem_stimuli.md` §7.1 and §7.4;
- `boundaries.md` §4.2;
- `world_model.md` §8 (the face table);
- the 6.0b, 6.1 and step 9 plans, `rules.md` ("Scope"), and checklists "Step 5a" and "Step 9".

I read this code: `frames.py` (`Observation`, `Frame.reading`, `Frame._region`), `adapters/sem/bridge.py`
(`RegionInstrument`, `StructureModulator`, `region_parts`), `applier.py` (`_check_region`, `_on_region`),
`imagination.py::_within_world_rules`, `scene.py::_check_no_solid_overlaps`, `grid.py` (`name_region`, `RegionEntry`),
`topology.py`, `refusals.py` (`Stage`, `STAGES`, `CLASSES`), `fields.py` (the reserved fuel and SEM entries),
`tick_digest.py`, `checkpoint.py`, `tests/test_frames.py` and `tests/test_fields.py`.

What I ran:
- I extracted 6.1's exit-test fence at 82452e6 and at 865ebe0a into scratch and diffed them.
- `grep` over `docs/` for live `pending` citations, and for every use of `contact_exchange` and `Observation`.
- `wc -w` on each changed design document and plan, at 82452e6, e5e884b and 865ebe0a.

I ran no tests, and I edited no file but this one.

### Status table

| Id | Status | Evidence |
|---|---|---|
| N1 | fixed | `6_0b_fuel_objects.md` lines 28–29: item 1 retires `fuel_pending` in `fields.py`, its two pins in `tests/test_fields.py` (lines 65 and 84) and `generated/fields.md`. All three are in the files list (`fields.py` by name, `tests/`, `docs/generated/` `fields.md`), so 6.0b is allowed to make the edit. A grep finds no live fuel `pending` left. `sim_core.md` §5.1 (line 137) now reads "keyed-table rows and the id counter (`fire_solid.md` §1.4 owns their timing)". `subcell_solids.md` §3.1, §3.3's limits line, §4.3, §8.4 and §11.4 now say batch insertion and the counter. So do `torch_pilot.md` §3 and checklists "Step 5a", 6.1b and S1. The remaining `pending` hits belong to the SEM and receipt sense (`sem_stimuli.md`, `boundaries.md`), a different word. |
| N2 | fixed | `fire_solid.md` §2 lines 123–126 name the channel: `Frame.object_only` on `Observation`, derived from `objects.region_id` at publication, undigested. Its predicate is "no cells and an object row in any state", and gone (no rows) stays `region_gone`. That clears all three failure routes I named. No `RegionEntry` field is added, so digest member 4's rows don't move. `FuelFrame` isn't read. Gone regions stay `region_gone`. The stages hold against the code: acts are refused at `Stage.STAGE_2` (logged), and readings raise `ValueError`, which `Frame._region` already calls "one exception type (§5.4)" (`frames.py` line 169), so no new `Stage` is needed. "Undigested" holds: no frame is a `tick_digest` member (`sim_core.md` §9's list). 6.0b item 2 (lines 31–33) builds it, with tests for burnt-out and gone regions, and `frames.py` and `sem/bridge.py` are in its files list. Two loose ends are W2-4 (NIT). |
| N3 | fixed | `fire_solid.md` §1.3 lines 90–92: "its row `solid` on both routes, its footprint the object's box in µm". The code supports the scene route: `grid.name_region(..., *, solid=)` (line 417) takes `solid` explicitly through a Topology name request with an empty mask, so a scene `fuel:` entry needs no paint. Both routes now give `not_solid` no purchase, so `_check_region` reaches O215. The consequence for `_on_region` is new finding W2-1. |
| N4 | fixed | The lists now carry the skins: §5.4 line 374 ("with the counter and the skins' nodes (§3.2)") and §5.5 line 391. 6.0b item 7 (line 79) has "the skins' nodes in the digest and the rebuild", and its files list has `sim_core.md` §9 in place. Step 9 item 4 and checklists "Step 9" (line 513) take the fuel store "as §5.5 says". Not fixed are the load checks my delta-1 fix proposed: under O217's new placement the skin carries an invariant against the cell field that no load check holds. That is new finding W2-3. |
| N5 | open | The half of the defect that mattered most is closed: §5.1 no longer obliges a handed flux, which was the scheme O218 rejected. The remaining defect: `sim_core.md` §5.1 (line 144) now says fuel contact writes `contact_exchange` "for the ledger alone", but three other statements of the same field still hold the old meaning, and none of them is in 6.0b's edit list or brief. (1) The registry, which owns "saved" and "digested", still describes the field as "read by the solid law at its physics step, so it is carried state, saved and digested" (`fields.py` lines 98–100). 6.0b may touch `fields.py`, but its brief never mentions `contact_exchange`. (2) Checklists "Step 5a" (line 65) still asks for "a test that the solid law resets it at its physics step", and 6.0b's files list covers checklists "Step 6" and "Content identity" only. (3) `bodies.md` (line 293) defines an exchange field as having "one writer and one reader that resets it". Under "for the ledger alone" no law reads it, and nothing says what resets it or when. Separately, `fire_solid.md` never names `contact_exchange`: its §5.4 ledger books contact as `contact_to_cells`, and nothing ties the two. *Failure scenario:* the 6.0b builder writes the joint solve's per-row exchange into `contact_exchange`. Then one of two things happens. Nothing resets it, so a ledger that reads it on a later tick books the same joules again and tile §5.4's balance fails. Or 6.1's builder follows checklists "Step 5a" and makes the solid law reset a field it never reads, a declared write with no purpose that `test_a_law_reads_and_writes_only_what_it_declares` must then bless. *Fix (unverified):* one clause in §3.2 or §5.4: what fuel contact writes there, when it is reset and by whom, and that `contact_to_cells` books it. 6.0b's brief then edits the registry comment and the "Step 5a" item to match. |
| N6 | fixed | Verified. I extracted the `## Exit test` fence from `6_1_solid.md` at 82452e6 and at 865ebe0a, and `diff` reported no difference (9 lines each, fences included). The `&& exit 1` guard and every comment are back on their own lines. |
| N7 | fixed | `fire_solid.md` §1.3 lines 79–81: fuel is judged on its geometry, "never its box", and today's box refusal "judges cell regions only". The 0.5 mm slab in my failure scenario is now judged by the metric rule. Read together with "Overlap with any part is `space_taken`" (line 82), a later cell region is still judged against a fuel part's geometry, so no cell paints through a plank. One consequence remains: `_within_world_rules` iterates every `region.solid` (line 220), and fuel regions are now solid (N3), so 6.0b must exclude object-only regions from that loop. The phrase "cell regions only" says so, if tersely. The other consequence is W2-1. |

### New findings

**W2-1. SHOULD-FIX. `fire_solid.md::§2` (the `applier._on_region` row, line 136) with `applier.py::_on_region`: the row
says "unchanged; no fuel sits in a solid footprint", but the fold removed that premise. Fuel regions now own strike
points by their boxes.** Two folded texts combine here:
- N3 makes every fuel region `solid=True`, with the object's box as its footprint.
- N7 deletes the clause that kept fuel out of solid footprints, so a fuel object is judged on its geometry, and its box
  may overlap a cell region's box.

`_on_region` (lines 143–144) gives a strike point to any other region where `other.solid` holds and the point lies inside
that region's footprint box. Its docstring's premise is "Solids can't overlap (`scene._check_no_solid_overlaps`)". With
the fold, fuel boxes join `others`. Fuel boxes can overlap cell-region boxes, and a fuel box covers empty space around a
diagonal rod.

*Failure scenario:* a 1 m rod leans at 45° against the alley wall, its tip within 1 mm of the face, which §1.3's metric
rule accepts. Its box fills a wedge of air in front of the wall. An NPC strikes the wall with `point_m` 2 cm in front of
the face and `sigma_m` 5 cm. Today that is accepted, because the point is within the wall's footprint plus σ and no other
solid owns it. After 6.0b it is refused `not_on_region`, although the rod is nowhere near the point. The refusal turns
on a box in a design that says overlap and contact are judged "on present geometry in µm … never on cells". The record
is logged at stage 2, so the wrong refusal is in digest member 5 and replays faithfully. No 6.0b test catches it,
because the row says "unchanged".

*Fix (unverified):* the row states how an object-only region takes part in `_on_region`. Either `others` are cell
regions only, which matches N7's "box refusal judges cell regions only", or the ownership is judged on the object's
geometry. 6.0b item 2 adds a strike next to a fuel box as a test.

**W2-2. SHOULD-FIX. `fire_solid.md::§3.2` (the skin, O217 amended) against `6_0b_fuel_objects.md`'s "Files you may
touch" and `fields.py`: the writer rule needs edits to laws 6.0b may not touch, and the skin has no registry entry
declaring its writers.**
- O217 now says that "every other writer of those cells' energy (heat's lateral conduction, deposits, damage) updates
  the profile, not the mean alone". 6.0b item 2 (lines 43–48) asks for "a test per other writer".
- 6.0b's files list has `physics.py` and `fields.py` but not `heat.py`, `deposit.py` or `damage/`. `rules.md` line 23
  says to "touch only the files your brief lists".
- Every write is a declared writer of a registry field (`sim_core.md` §5.1; `test_a_law_reads_and_writes_only_what_it_declares`).
  §3.2 still says the skin is "held in world_model §8's face table", and `world_model.md` §8 says "the registry declares
  a face table". No face field exists in `fields.py`, reserved or otherwise. 6.0b's brief doesn't say to add one, or
  which laws it names as writers.
- §5.4 lists "the skins' nodes" beside the `FuelStore` tables, so whether the skin is a face-table member or a
  `FuelStore` member, and under which §9 member name, is unsettled.

*Failure scenario:* the builder can't change `heat.py`, so the profile update goes into `coupling.py`. Contact then
redistributes the cells' energy after heat runs, which makes contact a second, undeclared writer of `temperature`. The
law test then fails, or gets the writer added to make it pass. Either the ownership contract bends, or the builder
stops at item 2. O217's fallback ("never silently") covers a missed cost or determinism bar, not a scope wall.

*Fix (unverified):* 6.0b's files list gains the writer laws. The brief names the skin's registry field (kind, key,
declared writers, saved and digested) and its §9 member.

**W2-3. SHOULD-FIX. `fire_solid.md::§5.5` (the save list) against O217's placement: the skins are saved, but no load
check holds their invariant with the cell field.** Under the amended O217 "each cell's field is the volume integral of
the skin and its part below". The save now carries both the cell temperatures (§9 member 1) and "the skins' nodes". §5.5
lists load checks for every other fuel table: offsets, node counts, thicknesses, areas, conservation. For skins it lists
none: no depth ≥ 3√(α·t_h) for the face's material, no node count, no integral equal to the saved cell value, and no
rule that a skin exists only on a face with a `contact` row (and `contact` is rebuilt on load). Step 9 builds "as §5.5
says", and world_model F14 makes the save's reader the strictest gate.

*Failure scenario:* a hand-edited or corrupt save gives a skin whose nodes sit 300 K above their cells' mean. It loads,
because no check reads it. Contact then couples to the skin while heat and every reduction read the cell, so energy is
created at load. Heavy mode's "save, load, continue matches" (step 9 item 6) never sees it, because the corrupt file
didn't come from a run.

*Fix (unverified):* §5.5 adds the skins' load checks: integral equal to the cell field within a stated quantum, depth and
node rule, and a face with a rebuilt `contact` row. Step 9 item 4 then names them.

**W2-4. NIT. `fire_solid.md::§2` / `6_0b_fuel_objects.md` item 2: two consequences of `Observation.object_only` go
unnamed.**
- `tests/test_frames.py::test_the_observation_protocol_offers_no_way_to_the_world` (line 105) pins `Observation`'s
  surface exactly, and goes red when the member is added. The brief names `fuel_pending`'s pins but not this one, so a
  builder may "fix" the pin without the reviewer seeing the surface grow.
- `Checkpoint.frame` holds the last published frame (`checkpoint.py` line 50), and `sim_core.md` §9 says step 9's save
  serializes the checkpoint. So the frame's `object_only` is saved state or re-derived at load, and neither step 9 nor
  §5.5 says which.

Re-derivation is sound today: object rows change only in a tick that runs, and every such tick publishes. Saying so
costs one clause.

**W2-5. NIT. `fire_solid.md::§2`: two lines go stale with the fold.**
- The `grid.Region.solid` row (line 134) still reads "set once: at `paint` … or `True` when imagined | unchanged", but
  N3's fix adds a third setter: the scene `fuel:` route's name request.
- "A gone region has no rows" holds from 6.0b until S1 only. `subcell_solids.md` §4.3 then defines gone as having no
  live cell and no `live` or `failed` object, so a gone region can hold burnt-out rows. The order ("after O215's
  refusal") keeps the codes consistent, but §2's sentence will read false at S1, and `subcell_solids.md` §12's edit
  table doesn't list it.

Counts: 6 rows fixed (N1, N2, N3, N4, N6, N7), 1 open (N5), 0 deferred, 0 rejected. New: 0 BLOCKER, 3 SHOULD-FIX
(W2-1, W2-2, W2-3), 2 NIT (W2-4, W2-5). Word budgets: `fire_solid.md` 5,904 → 5,889, `sim_core.md` and
`subcell_solids.md` unchanged or smaller. The 6.0b and 6.1 plans grew to 1,604 and 1,335 words, both under the plan
budget of 2,500.
