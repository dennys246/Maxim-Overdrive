## Determinism and performance: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

Read: `git diff 82452e6 4f9dfe0b` in full (`fire_solid.md`, the 6.0b, 6.1 and 9 plans, `checklists.md`,
`subcell_solids.md`, `roadmap.md`, O215–O220), the author's fold table (`amendment.md`), my prior round
(`status_determinism_performance.md`), and what the diff touches: `sim_core.md` §4 and §5.1, `torch_pilot.md` §3,
`subcell_solids.md` §4.3, §5.1 and §11.4, `world_model.md` §8, and the code: `simulation.py::_run`,
`applier.py::Applier.apply` and `_imagine`, `physics.py::Physics.resolve_loads`, `topology.py::apply`,
`world.py::World.writing`, `intents.py`/`imagination.py` (`edits_cells`), `tick_digest.py`, `fields.py`
(`contact_exchange`) and `chemistry.py` (reactions keyed by name, no per-reactant uniqueness). Ran five scratch probes
(numpy 2 / scipy from the worktree's venv; kept in `_durable/fire_solid_delta1/delta_determinism/`): (1) two lumped nodes under O218's coupled backward-Euler
solve, my FS-S12 cases and the author's 75 J/m²K case, plus 2,000 random chains for fp conservation and boundedness,
plus a shared skin solved per object in both orders against one cluster solve, plus 500 random clusters with
permuted node order; (2) the same with the skin as a uniform 96 mm concrete chain whose first node is 75, 560 or
1,400 J/m²K; (3) the cost of one coupled solve (SuperLU, `process_time`) for 200 m² of 0.02 m strips on a floor at
0.05 m, with 1, 5 and 20 skin nodes; (4) §4.2's log1p form transcribed literally, against a 60-digit `decimal`
reference; (5) that form with its argument clamped at −1. Every status below is read from the tree; the author's
"Where" column was used only as a pointer.

### Status table

| Id | Status | Evidence |
|---|---|---|
| FS-B2 | fixed | `fire_solid.md` §1.4 (lines 112–121, O216): an accepted object is a Topology request applied at the end of its batch, `sim_core.md` §5.1's "one record's apply", inside the tick's one window; checks run against the tables plus the batch's earlier requests; the id is minted at acceptance, the counter in the rollback; nothing is held between batches, so `pending` is gone from §1.1, §5.2, §5.4, §5.5, §6 and §7. Checked against the code: `Applier._imagine` judges first and then calls `resolve((), requests)`, which is `Physics.resolve_loads`, which runs `topology.apply` for that record alone, inside `_run`'s `with self._world.writing(...)` (`simulation.py` 321–327); an `imagine` sets `edits_cells`, so its tick always opens the cell window. My scenarios: two same-tick `imagine`s are two batches in the log's key order, the second judged against the first's rows (well-defined); an `imagine` then a `kindle` later in the same tick: the `kindle`'s stage 2 starts after the rows landed, so it sees them, and so does the next tick's (well-defined, key order decides; a `kindle` with a lower key doesn't see it); on a physics tick the new object is heated in that tick's physics, since records apply first; a window that raises rolls back both stores and the counter (§1.1). Residue outside §1.4: `pending` is still named in four other documents (NF-D1). |
| FS-S10 | fixed | `6_1_solid.md` item 7 (lines 36–38) now carries "the rebuild digest equal to the running digest through a mid-run `imagine` and a burnout, and the mass property under mass loss (FS-S10; 6.0b's versions ran with no solid)". 6.1 is the first step where nodes lose mass and rows burn out. Two caveats filed separately: 6.1's exit-test block, which is meant to run items 7–9, was mangled by the amendment (NF-D4), and skin profiles aren't in the digest the test compares (NF-D5). |
| FS-S12 | open | §3.2's internal contradiction is gone: "one implicit solve over an object's nodes and the skins it touches, joined by the contact conductance" (lines 179–181, O218). Probe 1: conserving at every capacity (sum of C·ΔT 10⁻¹¹ to 10⁻⁹ J against 10⁴–10⁵ J exchanged, at most 4·ε·Σ(C·T₀) over 2,000 random chains) and bounded (every node inside [min T₀, max T₀], as an M-matrix must be), including C_s = 75 J/m²K at h = 75 and 1,000, and capacities down to 10⁻³. **Still open: the scheme contradicts the coupling contract's owner.** `sim_core.md` §5.1 (lines 142–145) still says contact's exchange with the solid is `contact_exchange`, "written by contact each tick it runs, read and reset by the solid law at its physics step". That is the flux-handed-across scheme O218 rejects. §7's placement keeps the solid (`core/solid.py`) and contact (`core/coupling.py`) as two layer-4 modules, and laws may not import each other, but one solve spans the solid's nodes and contact's skins. Nothing says which law runs it, what it writes, or what `contact_exchange` then holds. 6.0b, which builds O218 (plan item 2), has no object conduction (that is 6.1's §4.1), so it can't assemble "an object's nodes" into the solve as written. **Failure scenario:** 6.0b follows `sim_core.md` §5.1 and builds `coupling.py` as a law that computes the exchange and writes `contact_exchange`; 6.1's solid applies it at its step. That is the flux-once splitting: probe 2 gives 79.2 kJ/m² exchanged against 65.3–70.4 coupled for the 96 mm chain at first-node capacities of 75–1,400 J/m²K, so §6's coupling-frequency row sees a first-order splitting error the owner ruled out. |
| NF-1 | fixed | `9_save_v0.md` item 4 (lines 25–27) names `fire_solid.md` §5.5 and lists the tables and counter, `contact` rebuilt and never read, the `recipe_id` and `region_id` name maps, the offset, node-count and node-rule checks and conservation ("never sums to the recipe's mass"), each refusal tested. `checklists.md` "Step 9" (lines 513–514) adds the same hand-off. |
| NF-2 | fixed | §1.4's heading and first sentence now say "within the tick" and "inside the tick's one window", matching `simulation.py::_run`. The drain point is named (end of the record's batch). |
| NF-3, first half (n = 1) | open | §4.2 (line 211) states the n = 1 limit as its own branch, ρ·e^(−kΔt), and the log1p form is accurate near 1 (probe 4: n = 1 + 10⁻¹⁴ gives 7.40818220681713 against 7.408182206817131; n = 1 − 10⁻¹² matches to the last digit; n = 1.5 matches). **But the new formula drops the old form's max(0, ·), and it returns NaN past depletion for n < 1,** where the same bullet promises "exactly 0". Probe 4, as written in the text: ρ = 10⁻³, n = 0.5, kΔt = 25 (FS-S1's own case) gives NaN; ρ = 10, n = 0, kΔt = 20 gives NaN; the reference is 0.0 in both. The log1p argument goes below −1, and log1p is NaN there. So the amendment regressed FS-S1, which was fixed on the power form's clamp. **Failure scenario:** 6.1 transcribes the contract formula; a thin PMMA node at n < 1 depletes inside one step, its density becomes NaN, and the NaN spreads to the node's enthalpy, `removed_kg` and the inventory `bincount`. Each run is still bit-identical, NaN included. 6.1 item 7's positivity row would catch it, so the contract text is what's wrong. Fix direction, verified by probe 5: clamp the argument at −1. log1p(−1) = −inf gives exactly 0.0 for n = 0.5 and n = 0, and leaves n = 0 at kΔt = 5 (5.0) and n = 1.5 unchanged. |
| NF-3, second half (competing reactions) | open | Not deferred: no plan carries it. `6_1_solid.md` (items 1–11) and `checklists.md` say nothing about competing reactions or several reactions on one reactant. `amendment.md` says only that "the author proposes deferring it to 6.1's chemistry fixtures", and no fixture item exists. `chemistry.py` still keys reactions by name with no per-reactant uniqueness. **Failure scenario:** a cited set (two pine reactions on one component, say) loads. 6.1's builder applies each reaction's exact update one after another in key order, which makes the mass split depend on reaction order. Or the builder applies each from the same starting ρ, and two near-depletion updates together remove more than ρ. Neither is stated, so neither is tested. A real deferral needs a line in 6.1's plan or checklist ("Step 6") naming the composition rule as a test to write, with "a chemistry set with two reactions on one reactant" as the trigger, or a loader refusal until then. Still a NIT. |

**Counts:** fixed 4 (FS-B2, FS-S10, NF-1, NF-2), open 3 (FS-S12, NF-3 first half, NF-3 second half), deferred 0,
rejected 0. None of my BLOCKERs is open.

### New findings

**NF-D1 (SHOULD-FIX), `sim_core.md::§5.1`, `torch_pilot.md::§3`, `subcell_solids.md::§3.1, §4.3, §11.4`,
`checklists.md` lines 68, 277, 1021.** O216 removed `pending` from its owner, but four other documents still state
it. `sim_core.md` line 137: "keyed-table rows (`fire_solid.md` §1.4's `pending` and id counter, whose timing §1.4
owns)". `torch_pilot.md` line 98: candidates "as of the start of stage 2 (`pending` is excluded, `fire_solid.md`
§1.4)". `subcell_solids.md` line 91 carries `pending` into `ObjectStore`, line 114 counts limits "with `pending`",
line 172 has "the whole region enters at the drain", and §11.4 (line 463) **digests `pending`** for S1.
`checklists.md` line 277 asks 6.1b for a test that "`pending` [is] excluded", and line 1021 asks for one that leaves
"the tables, `pending` and" unchanged. **Failure scenario:** S1 builds `ObjectStore` from `subcell_solids.md` §11.4 and
adds a digested `pending` member, held between batches. Its drain point is the one FS-B2 found unnamed, which O216
retired. 6.1b, meanwhile, writes a test against a table that doesn't exist and never tests O216's actual promise, "a
`kindle` later in the same tick sees the object". The one-owner rule asks that these edits be made in this branch.

**NF-D2 (SHOULD-FIX), `fire_solid.md::§3.2` ("The scheme") and O218.** The unit of the solve is undefined, and the
choice changes the physics. §3.2 and O218's rule say "an object's nodes and the skins it touches", which is per
object. O218's title and 6.0b's item 2 say "per contact cluster", a term `fire_solid.md` never defines.
`subcell_solids.md` §5.1 defines islands as connected sets for object-to-object contact only. Skins are per cell face
(`world_model.md` §8), so two objects routinely share one: two planks 0.1 m apart on one 0.2 m face, or neighbouring
0.02 m strips of two slabs. Probe 1 (two 560 J/m²K objects at 700 and 400 K on one 1,400 J/m²K skin node at 300 K,
h = 1,000, 0.5 s): solved per object in order A then B gives B = 385.51 K, in order B then A gives 360.32 K, and one
cluster solve gives 385.14 K. **Failure scenario:** 6.0b reads §3.2 and solves per object in `object_id` order. The
same scene with its `fuel:` entries listed in the other order, or the same two `imagine`s from actors whose keys sort
the other way, gives a 25 K difference in one step. Which objects share a skin also changes with dx, so it adds a
cross-grid difference that isn't physics. Separately, within a cluster, node order changes the bits: probe 1 changed
the result's bits in 500 of 500 random 12-node clusters under a permutation (by up to 1.1×10⁻¹³ K). The assembly
order has to be stated (key order), as §5.4 states it for reductions, or the "offset and subset" row (§6) fails on
the first merge of two clusters by a mid-run `imagine`. A fix direction, unverified as text: define the cluster as
the connected component of objects and skins through contact rows, assembled in key order. Probe 1 shows that solve
is order-independent up to rounding.

**NF-D3 (SHOULD-FIX), `fire_solid.md::§1.3` (limits table), `§3.2`, `§6` (work-counter row); O217, O218.** The cost
of the amendment's two scheme changes is named but never quantified at the world limits. O217's "Cost, named: more
skin nodes" and O218's "a solve per contact cluster instead of per column" give no number. The 25 ms solid budget and
the 4.8×10⁵-node limit were derived per Arrhenius node (§1.3 line 102), not for a coupled sparse solve. No limit
bounds skin faces or skin nodes: contact rows are limited only per object. §6's work counters (line 443) count
node-steps, `exp` calls, contact rows, topology events and bytes copied, but not skin nodes or cluster sizes, so a
growth in either passes "any increase". §4.1's "hand-written Thomas solve" can't solve a cluster: a strip that
straddles two faces next to another that straddles the same two makes a cycle, and the matrix stops being
tridiagonal. The solver is unstated, and with it whether BLAS threads enter. Probe 3, 200 m² of 0.02 × 0.5 m strips on
a floor at 0.05 m (2.4×10⁵ object nodes, 2.4×10⁵ contact links), one generic SuperLU factor-and-solve per step:
**84 ms CPU with 1 skin node per face, 214 ms with 5, 555 ms with 20** (96 mm at 4.8 mm spacing), against the whole
solid's 25 ms. A solver that exploits the structure would be cheaper. How much is unmeasured, and that is the point:
nothing in the contract or the counters bounds it. **Failure scenario:** 6.0b builds O217's 96 mm skins and O218's
solve, the max-profile tile goes several times over the 0.5 s step's solid budget, and no counter rises to say so;
6.1's B5 measurement then meets limits that were derived without this term. Needed: a skin-node and cluster-size
counter in §6's row, and either a stated cost per step at the limits ("measured at step 6.0b" is allowed) or a world
limit on skin nodes.

**NF-D4 (SHOULD-FIX), `docs/plans/next_steps/6_1_solid.md::Exit test` (lines 86–92).** The amendment reflowed the
fenced script into prose lines. The first line, "```bash set -e test -f src/simcore/core/solid.py grep -rqn …", is now
the fence's info string. So `set -e` and the `solid.py` check are gone. Line 2 runs a command named `the` with the
`pytest` invocation as its arguments. The `tests/test_solid.py tests/fire/` run, which is what executes item 7
(FS-S10's tests among them), sits behind a `#` and never runs. **Failure scenario:** 6.1's session runs its exit test.
It can never pass (the last line exits 127, `among: command not found`), and the item-7 tests it exists to run are
never invoked, so the step's completion check certifies nothing. Restore the block from 82452e6.

**NF-D5 (SHOULD-FIX), `fire_solid.md::§5.4` and `§5.5` (with §3.2).** The skin profiles are evolving state, yet they
appear in neither the digest list nor the save list. §5.4 digests "every `FuelStore` table but `contact`, with the
counter", and §5.5 saves the same. The skins are "held in `world_model.md` §8's face table" (§3.2), not in the
`FuelStore`. `fields.py` has no face-table field, and no plan says 6.0b registers one as digested and saved. The gap
predates the amendment, but the amendment rewrote both lists and §3.2, and O217 makes the skin a 96 mm profile of many
nodes. **Failure scenario:** 6.0b keeps skins in an undeclared array. §6's "rebuild digest = running digest" (whose
stated reading is "the tables are the whole state") passes, because the digest doesn't hash skins, while a rebuild or
step 9's load restarts every skin at the cell mean. Each load then changes `contact_to_cells` for hundreds of seconds,
and no replay or rebuild check notices.

**NF-D6 (NIT), `amendment.md` (the author's measurements) and O218's "Why".** The evidence "842 K against the
object's 458 K at 75 J/m²K" can't be reproduced from what is stated. A single 75 J/m²K skin node takes the handed
79.2 kJ/m² to 1,357 K (probe 1). A uniform implicit 96 mm concrete chain with a 75 J/m²K first node reaches only
364 K, with no overshoot (probe 2). The overshoot depends on a skin node layout §3.2 doesn't give. O218 still stands
on conservation and the splitting error, both reproduced, so only the cited number needs its layout stated.
