# Bio-faithful integration: the owner sections for 5b's code (05c434f, O201)

Read-only review of `git diff origin/main...05c434f`, with `bodies.md` §8, §11, §12, `sem_stimuli.md` §1–§5, §11.1,
checklist "Step 5b" and "The SEM stimulus laws", `sim_core.md` §9, `npcs_and_sem.md` §6.6, brief `5b_code.md`,
`9_save_v0.md` and `reviews/bodies/physics.md` P-S11. Maxim was not fetched: no finding depends on what Maxim does.

**Summary.** The split itself holds: the world keeps the plant, the stores and the physics, the controller is still a
marked ANALOG stand-in owned by `sem_stimuli.md` §3.1 and tracked by M20, OD-C12 and T17, and the lifecycle ranks
change nothing an agent can perceive. But a one-node skin built in 5b does set a contract that the three-layer
column will have to break, and nothing states it: the skin node's depth sets the core's capacity. Separately, the
§11.1 edit drops more than the commit says it does, and the stand-in's tests stay in a section 5b's brief doesn't
own. No BLOCKER. Four SHOULD-FIX, two NIT.

## SHOULD-FIX

### BF-1. The 5b skin node's depth isn't contract, and it sets the core's capacity
`sem_stimuli.md::§3.1` ("the tile's 245 kJ/K store, less its skin columns', is the core node"), `bodies.md::§8.2`,
§11; O201 R1.

**Defect.** The core node's capacity is whatever is left after the skin. O201 has 5b build one skin node per point,
but no owner section says how deep that node is or what capacity it has. §11's illustrative body (skin 13.3 kJ/K)
works out to a node about 1.8–2.0 mm deep over 1.8 m² (ρc 3.7–4.0 MJ/m³·K). The column that follows puts nodes at
0.1, 2 and 10 mm (checklist "Tissue"), which comes to about 67–72 kJ/K. P-S11 found the same 2 mm versus 10 mm gap
(+13.3 versus +66.5 kJ/K) before this split. Under O201 the gap becomes a change between two shipped laws.

**Failure scenario.** 5b ships a 2 mm node, so the core is about 231.7 kJ/K. `phase1/agents` then binds
`core_temperature` (§11.1 puts its rows before the column). When the column lands, the core drops to about
173–178 kJ/K. Under §11's lumped parameters (20 W/K perfusion, 30 W/K surface) the slow time constant moves from
about 19,500 s to about 15,500 s, and the fast one from 264 s to about 1,340 s. That is *derived* from a lumped
two-node model with a 72 kJ/K skin, which is only a rough proxy for a column. Every NPC's core then cools and warms
at different rates than it did when its controller was built. §5 refuses the old lane key, so replay catches the
change, but the physics break was never recorded as one. The opposite choice, a 10 mm lumped node, avoids the
capacity jump but makes the surface sluggish: convection and radiation would act on a node 5× heavier than the
surface it stands in for.

**Fix (unverified).** State it in §3.1, the owner: the 5b skin node spans the column's declared depths, so its
capacity is area × deepest declared depth × ρc, and the core is 245 kJ/K less that. The column then splits the same
volume and the core keeps its capacity. Better still, build the 5b node as the column's degenerate case (one node
over the declared depths), so the column is a change in node count and not a field reshape. That also keeps §11's
one-skin-node bar testing shipped code once the column lands.

### BF-2. §11.1's `tissue_temperature` row drops more than O201 moves
`sem_stimuli.md::§11.1`; the commit message.

**Defect.** The old row read "the laws, in the checklist's order (B28 first), the thermoregulatory plant and
stand-in among them". The new row lists only "the three-layer column, contact, occlusion and refresh (B28 first)".
The commit says only the plant and stand-in moved. In fact sinks over `gas.at`, immersion and plume (PH2-S3),
accuracy (error-controlled substeps), flux and damage (Ω at the basal layer) are no longer named anywhere in §11.1.
The checklist section still lists them, so the work isn't lost, but the design's own table now contradicts the
checklist. Damage and immersion are what make a burn perceptible.

**Failure scenario.** A planner reads §11.1 as an exhaustive list. The column PR ships without damage or plume.
§2.3's "per point, never a mean before a non-linear law" for damage then has no landing step in the design.

**Fix (verified by reading both texts):** "the remaining laws, in the checklist's order (B28 first): the three-layer
column, contact, …". Alternatively, name all of them.

### BF-3. The stand-in's tests aren't in 5b's checklist
`docs/plans/checklists.md::Step 5b` and `::The SEM stimulus laws` ("The core and thermoregulation"); `5b_code.md`
("The items are checklist 'Step 5b', its one owner").

**Defect.** O201 moves the stand-in to 5b with a parenthetical on the laws bullet. That bullet's tests stay under
the `tissue_temperature` heading, and Step 5b has no item for them:
- the idle steady state with the stand-in on;
- the `bodies` ledger closing over one world hour;
- the cross-tier test of the plant at three grids;
- validation against published two-node data, a Known gap if it misses;
- the drop-the-metabolic-source plant for the regulated case.

The 5b row in §11.1 also lost "closed-form steady state". The checklist's laws section keeps "with effectors fixed,
the two-node steady state", but its parenthetical doesn't say whether that test now belongs to 5b.

**Failure scenario.** PR (4) of O201 R3 ships the controller that sets every body's effectors, and so drives its
core, against Step 5b's items alone. Its only test is the fixed-effector transient. A stand-in with a sign error in
shivering passes, which breaks "every behaviour change ships with its tests".

**Fix (unverified):** move these test lines into Step 5b's "The core node" item, and leave a pointer behind.

### BF-4. Saved body state: §5 and §11.1 now disagree, and save v0 will hold a skin that the column reshapes
`sem_stimuli.md::§5` ("the save's body state (the first law)") against `::§11.1` (the `tissue_temperature` row
keeps "the save's body state"); `sim_core.md::§9` member 8; `9_save_v0.md` scope 1.

**Defect.** The first body law is now 5b's. By §5, the save's body-state format belongs to 5b, while §11.1 still
gives it to the column. Step 9 serializes "every member `sim_core.md` §9 lists at your base", which includes member
8, the one-node skin and the core. The column reshapes member 8 from one node per point to three. There is no exact
migration from one node to three (re-solving the steady profile is lossy), and nothing schedules the version bump
or the migration.

**Failure scenario.** A save v0 written after step 9 is loaded once the column has landed. The reader either refuses
it as an unknown body-state shape, with no migration written, or silently re-initializes the skin, which is the
"never rebuilt from a coarser state" rule of §2.3 broken at load.

**Fix (unverified):** one owner. §5 names the body-state version as 5b's (step 9's), and §11.1 says the column
bumps it with a named, lossy migration recorded as a break (`sim_core.md` §12).

## NIT

### BF-5. The stand-in reads a quantity no row will deliver
`bodies.md::§8.2` ("reads tissue's skin temperatures"); `sem_stimuli.md::§3.1`, §3.2.

The stand-in is labelled to move into Maxim (M20). An NPC's controller will only see `tissue_temperature` at
declared depths, pooled by area mean for `thermo_skin`. In 5b the stand-in reads a lumped node, and when the column
lands its input changes meaning (surface node versus mean). Gagge's set points then sit on a different quantity, and
T17 would compare a Maxim controller against a stand-in that read something the NPC can't sense. Suggested
(unverified): declare the stand-in's reads as row equivalents (`core_temperature`, and the area-mean skin
temperature at a named depth), so the move into Maxim lifts the controller unchanged.

### BF-6. Lifecycle ranks: nothing perceptible changes, but two edges are unstated
`boundaries.md::§6.2`.

`agent_ready` and `agent_failed` don't change world state: the body goes on, frames are built and digested, and
delivery alone stops (§4.5, `npcs_and_sem.md` §6.6). Ranking them at 2 and 3, before intents at 20 and 30, means a
failure takes effect before the dead worker's same-tick intents, which is the faithful order.

Two things are unstated. The key uses `actor_id`, but the text says the lines carry `body_key`. Who stamps
`actor_id` (the host, from its membership map?), and is a lifecycle line that names a body whose `leave` applied
earlier in the same tick (rank 1 before rank 2) refused or a no-op? This mostly belongs to the Wire lens. Neither
case changes what an agent senses.

## What holds
- §11's core-node bar (one skin node, two-node closed form, (Δt/2)·∫|T″| dt) is now exactly what 5b ships, which is
  better than before. It stays meaningful after the column only under BF-1's degenerate-case fix.
- The world/Maxim line: the effectors stay contract, `regulate` is refused `no_regulation` with no agent regulation,
  and the stand-in is ANALOG in §3.1 and tracked by M20, OD-C12 and T17. T17 correctly stays with the membrane (no
  membrane in 5b).
