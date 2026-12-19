## Determinism and performance: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

**A correction to my delta round 1 comes first.** My FS-S12 failure scenario read `sim_core.md` §5.1's old sentence
("Contact's exchange with the solid is ... `contact_exchange` ..., written by contact each tick it runs, read and reset
by the solid law") as fuel-to-cell contact. It is not about that. The "contact" there is the body contact law
(`sem_stimuli.md` §7.1, `contact.py`, per tick), and `fields.py` keys `contact_exchange` by "(contact component,
object_id)". The old sentence never contradicted O218. The fold rewrote it on my finding, and the rewrite is now the
defect (FS-S12 below).

Read: `git diff e5e884b 865ebe0a` in full (`fire_solid.md`, `sim_core.md` §5.1, `subcell_solids.md`,
`torch_pilot.md` §3, O217, `checklists.md`, the 6.0b and 6.1 plans, `roadmap.md`, `amendment.md`'s "Fold of delta
round 1"). Also read: my delta-1 report; what the diff touches, namely `subcell_solids.md` §5.1 and §11.4,
`sem_stimuli.md` §7.1, `bodies.md` (exchange fields), O218, `fields.py` (`fuel_pending`, `contact_exchange`),
`tests/test_fields.py` and `rules.md`'s scope rule. Ran, with the worktree's venv (scripts in `_durable/fire_solid_delta2/delta2_determinism/`): (1) the author's
`_durable/fire_solid_amend/probe/scheme.py`, unchanged; (2) `nf3.py`, §4.2's update exactly as the fold states it,
against a 60-digit `decimal` reference, including FS-S1's case, three steps past depletion, and the plan's "clamped at
−1" in vectorised numpy under warnings-as-errors; (3) `split.py`, an S1 island (object B touching object A) and a contact
cluster (A on a floor skin), each solved alone in either order, against one solve over the connected set. Also
byte-diffed 6.1's exit test against 82452e6. Every status is read from the tree; "Where" was used only as a pointer.

### Status table

| Id | Status | Evidence |
|---|---|---|
| FS-S12 (with Wire N5) | open | **§3.2's scheme is consistent now** (lines 178–181: one solve per contact cluster, both sides together, O218). **But the fold's `sim_core.md` §5.1 sentence (lines 143–145) is wrong:** "fuel contact solves both sides together, writing it [`contact_exchange`] for the ledger alone". That makes fuel contact a second writer of body contact's field. `bodies.md` line 293 gives each exchange field "one writer and one reader that resets it". `fields.py`'s key "(contact component, object_id)" has no slot for a skin row. Nothing resets a ledger-only write. The field is saved and digested. And the ledger already has fuel contact's term, `contact_to_cells` (§5.4's outputs). **Also still unstated (the rest of my FS-S12):** which law runs the cluster solve, and how 6.1's in-depth conduction of a contacting object relates to it. §7 places the solid (`solid.py`, conduction by Thomas) and contact (`coupling.py`) as two layer-4 modules. O218 puts "an object's nodes" in the cluster solve. §3.2 line 182 has "the solid and contact" run "as a law". Neither §3.2, §7 nor 6.1's plan says whether a contacting object's depth conduction runs inside the cluster solve or is a second solve on the same nodes, and in which order. **Failure scenario:** 6.0b registers `coupling.py` as a writer of `contact_exchange` per §5.1. 6.1's solid law implements the field's "read and reset" contract (and checklist "Step 5a"'s reset test), so it applies those rows to the object nodes the cluster solve already updated. The object then loses its contact heat twice, and only the ledger's closure catches it. Or 6.1 runs its Thomas conduction after the cluster solve on the same surface node, and the per-step splitting O218 ruled out is back (in delta 1, probe 2 measured 79.2 against 65.3–70.4 kJ/m²). Fix direction, unverified as text: fuel contact writes no exchange field (its ledger term is `contact_to_cells`); §3.2 names the law that owns the cluster solve, and says a contacting object's depth nodes are inside it. |
| NF-D1 (`pending` elsewhere) | fixed | `grep` over `docs/` outside `reviews/` finds no fire `pending`: `sim_core.md` §5.1 line 137, `torch_pilot.md` line 98 (O216), `subcell_solids.md` §3.1, §4.3 and §11.4 ("batch insertion (O216)", "counted with the batch's requests", "enters in its batch", digest "plus the counter"), and checklists lines 68, 277 (now tests O216's "an object `imagine`d earlier in the tick included") and 1021. `fuel_pending` is retired by 6.0b item 1 (lines 28–29: `fields.py`, its two pins in `tests/test_fields.py`, `generated/fields.md`). 6.0b's file list allows `fields.py` (line 90), `tests/` and `docs/generated/` (`fields.md`). The pins are at `tests/test_fields.py` lines 65 and 84, as the item says. |
| NF-D2 (cluster undefined, order) | fixed | `fire_solid.md` §3.2 lines 178–179: "the connected set of objects and skins joined by `contact` rows, assembled in key order". 6.0b item 2 (lines 51–52): "assemble each cluster in key order, with a test that the scene's `fuel:` entries in another order give the same bits". Clusters are disjoint by definition, so the order between them can't matter. My delta-1 probe 1 showed that a fixed node order is all bit-identity needs. One residue outside 6.0–6.1 is new: S1's object-to-object islands (ND2-2). |
| NF-D3 (the solve's cost) | deferred | Trigger: 6.0b's code. 6.0b item 2 (lines 50–55) names the solver (a cluster isn't tridiagonal) and asks whether BLAS threads enter. It counts skin nodes and cluster sizes, and measures `process_time` per step at the limits' worst tile against the solid's 25 ms, citing my 84/214/555 ms. "A miss is a Known gap with its numbers and goes to the owner before you merge." §6 line 440 adds the skin-node and cluster-size counters to the "any increase" row. Under (a), the writer rule's own cost (heat's lateral conduction updating profiles on every heat substep) is item 2's separate bar (lines 46–48), derived before measurement, a miss to the owner (O217). The plan carries the budget, the bar and the trigger. |
| NF-D4 (6.1's exit test) | fixed | `diff` of the `## Exit test` section through "The FDS" between 82452e6 and 865ebe0a: identical, byte for byte (13 lines, one `bash` fence). |
| NF-D5 (skins in no digest or save list) | fixed | `fire_solid.md` §5.4 line 374 ("with the counter and the skins' nodes (§3.2)"), §5.5 line 391, and 6.0b item 7 line 79 ("the skins' nodes in the digest and the rebuild"). `tick_digest.py` and `checkpoint.py` are in 6.0b's files. There are two residues: S1's restated digest list drops the skins (ND2-3), and the profile and the cell field are redundant state with no load check (ND2-4). |
| NF-D6 (842 K) | fixed | `amendment.md` states the layout (two skin nodes of C1 each, k/0.5 mm, insulated behind). Rerunning `scheme.py` gives skin node 842.1 K against the object's 458.5 K at C1 = 75, and 79.2 kJ handed against 68.1 coupled at C1 = 1,029. A NIT stays in O218 (not edited by this fold): it pairs "68.1 coupled" with the 75 J/m²K case, where the same script gives 28.2 kJ coupled. O218 rests on conservation either way. |
| NF-3, first half (log1p NaN) | fixed | §4.2 line 211–212: "x = −(1−n)kΔt·ρ^(n−1) ... exactly 0 at ρ = 0 or x ≤ −1". `nf3.py` against the 60-digit reference matches to the last digit in all ten cases: FS-S1's ρ = 10⁻³, n = 0.5, kΔt = 25 gives 0.0; n = 0 at kΔt = 20 gives 0.0, and at 5 gives 5.0; n = 1.5, n = 1 and 1 ± 10⁻¹²; ρ = 0 at n = 0.5 and 1.5; the boundary x = −1 exactly (ρ = 4, n = 0.5, kΔt = 4) gives 0.0. It stays 0.0 for three steps after depletion at n = 0 and 0.5. §6 line 421 and 6.1 item 2 (line 20) test "two steps past depletion at n = 0 and 0.5". The plan's wording carries a NIT (ND2-5). |
| NF-3, second half (competing reactions) | deferred | Trigger: 6.1's code. 6.1 item 2, lines 20–22: "**Two reactions on one reactant** ...: state the composition rule (independent of reaction order, never removing more than ρ) and test it, or have the loader refuse such a set until it's stated". The bar is order independence and no over-removal; the fallback is a loader refusal. |

**Counts:** fixed 6 (NF-D1, NF-D2, NF-D4, NF-D5, NF-D6, NF-3 first half), deferred 2 (NF-D3, NF-3 second half), open 1
(FS-S12 with Wire N5, SHOULD-FIX), rejected 0. No BLOCKER is open, and none of the findings below is a BLOCKER.

### New findings

**ND2-1 (SHOULD-FIX), `docs/plans/next_steps/6_0b_fuel_objects.md::Files you may touch` against item 2 (O217's
writer rule).** Item 2 (lines 42–49) requires "a test per other writer of those cells' energy (heat's lateral
conduction, deposits, damage) that the cell's field stays the profile's integral". §3.2 (lines 174–176) makes those
writers update the profile. But the file list (lines 90–92) names neither `heat.py`, `deposit.py`, `damage/` nor
`grid.py`, and `rules.md` line 23 says "touch only the files your brief lists". **Failure scenario:** the 6.0b session
obeys the list. It puts the profile update in `coupling.py`, which re-derives each skin from the new cell mean at
contact's next physics step. Between those steps, every heat substep conducts from a mean whose profile is stale. The
writer order becomes "heat writes the mean, coupling repairs the profile later", which O217's rule doesn't allow and the
contact row was set to catch. The session might instead stop at the list, which is the better case but costs a
round-trip to the owner. Fix direction, unverified: add those modules to 6.0b's files, scoped to O217's writer rule.

**ND2-2 (SHOULD-FIX, trigger S1), `fire_solid.md::§3.2` (the cluster) against `subcell_solids.md::§5.1` (islands).**
The fold defines a contact cluster as objects and skins connected through `contact` rows only. `subcell_solids.md` §5.1
has the solid law solve each island (objects connected through object-to-object contact) as a separate implicit system.
From S1 on, an object touching both another object and the floor sits in two solves in the same step, and nothing says
in which order. `split.py` (A at 700 K and B at 400 K, 560 J/m²K each, a 1,400 J/m²K skin at 300 K, H = 500 and
1,000 W/m²K, 0.5 s) gives B = 436.76 K from one solve over the connected set, 470.76 K with the island solved first and
433.32 K with the cluster solved first. That 37 K spread is the same per-object splitting NF-D2 found. Energy is
conserved in all three, so no ledger notices. S1's checklist (lines 1017–1044) tests an island alone and island order,
not islands against clusters. **Failure scenario:** S1 builds §5.1's island solve in the solid law, next to 6.0b's
cluster solve in contact. A crate stacked on a plank on the floor then gets a first-order splitting error that changes
with which law the tuple runs first. Cluster membership changes with dx, so that error also shows up as a cross-grid
difference that isn't physics. Fix direction, unverified as text: one connected set through `contact` and
`object_contact` rows, solved once in key order. Or S1's checklist names the test (the split above against the joint
solve) with S1 as the trigger.

**ND2-3 (SHOULD-FIX), `subcell_solids.md::§11.4` ("Digested").** The fold edited this line to drop `pending`. It still
restates `fire_solid.md` §5.4's list as "every `ObjectStore` table but `contact` and `object_contact` ..., plus the
counter", and it doesn't add the skins. §5.4 now digests "the skins' nodes", which live in world_model §8's face table,
not in the store, so "every `ObjectStore` table" misses them. §11.4's save line does defer to §5.5 ("§5.5's list
plus"), so only the digest line is stale. **Failure scenario:** S1 builds `ObjectStore`'s digest from §11.4 and the skins
drop out of the tick digest. Then the rebuild-equals-running test passes while a load restarts every skin, which is the
NF-D5 failure again, one step later. Fix direction, unverified: §11.4 says "`fire_solid.md` §5.4's list plus" instead of
restating it, as its save line already does.

**ND2-4 (NIT), `fire_solid.md::§3.2` and `§5.5` (under the owner's (a)).** Each cell's field "is the volume integral
of the skin and its part below", and both the profile and the field are now digested and saved. The design doesn't say
which one is authoritative, so it doesn't say whether the field is recomputed from the profile (exact) or both are
updated in step (they drift apart by rounding). §5.5's load checks don't include "the field equals the profile's
integral", so a hand-edited or corrupt save loads two inconsistent copies of one energy. Two more things are unnamed: the
skin's lifecycle writer (where a skin's profile starts at contact onset after a mid-run `imagine`, and how its energy
returns to the mean when contact is lost to burnout) and heat's conduction normal to the face across skin-covered cells.
§3.2 lists heat's "lateral" conduction only, so the normal flux inside the skin could be counted by both the skin solve
and heat. 6.0b's contact row (the cells' means against the erfc cell averages) and item 7's rebuild test would show a
double count or a reset skin. The save check is step 9's and isn't in its plan. Trigger: 6.0b's code and step 9.

**ND2-5 (NIT; a correction to my own delta-1 fix direction), `6_1_solid.md::item 2` ("its argument clamped at −1").**
§4.2's contract ("0 at ρ = 0 or x ≤ −1") is right. But the plan's wording repeats the fix I called verified in delta 1,
and in its natural vectorised form, `np.log1p(np.maximum(x, -1.0))`, numpy emits "divide by zero encountered in
log1p", which raises under the repository's warnings-as-errors (`nf3.py`). It also computes `0.0 ** (n − 1)` for
ρ = 0 at n < 1, which warns the same way. It gives exactly 0.0 only under `np.errstate(divide="ignore")`. 6.1 will see
this as a test error, not a silent wrong value, so it's a NIT. Fix direction, verified by `nf3.py`: mask ρ = 0 and
x ≤ −1 to 0 before calling log1p, as §4.2 states it.

**ND2-6 (NIT), naming: "contact".** `sem_stimuli.md` §7.1, `bodies.md`, checklist "Step 5a" and `fields.py` use
"contact" for the body law (`contact.py`, per tick). `fire_solid.md` §3.2 ("the solid and contact run once per 0.5 s"),
§7 ("Contact rows, skins, exchange", `coupling.py`) and now `sim_core.md` §5.1 ("fuel contact") use it for fuel-to-cell
coupling. That collision caused my FS-S12 misread and the fold's wrong sentence. Naming fuel contact by its module
(`coupling`) wherever it means that would stop it recurring.

**No new determinism defect within 6.0–6.1's own assembly:** clusters are disjoint and assembled in key order, the
solver and its threads are named and measured at 6.0b, and the skins are in the digest and save lists. The remaining
order dependencies are the two-solves-on-one-node cases: the solid's depth conduction against the cluster solve
(FS-S12, 6.1) and islands against clusters (ND2-2, S1).
