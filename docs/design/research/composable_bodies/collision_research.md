# Composable bodies: can the collision shape come from the parts by physics? (research, 2026-12-17)

## Plain answer: is it Newtonian?

Partly. **The collision shape is not derived from Newton's laws.** It is geometry: the space the posed parts take up.
You get it from the part tree with forward kinematics (each part's transform is its parent's transform times its
socket offset) and then a set union (or a hull) of the part primitives. No force or mass is involved. **Newton comes in
at two other places:**
- **Mass properties.** Total mass, centre of mass and the inertia tensor follow exactly from the parts: sum the masses,
  take the mass-weighted mean of the centres, and apply the parallel axis theorem.
- **Collision response, or dynamics.** What happens on contact: forces, momentum, sliding, falling. That is Newtonian
  rigid-body or articulated-body dynamics.

This project's bodies are kinematic today. `docs/design/kinematics.md` §1.1 says there is no mass, force, friction or
pushing, and that bodies are never pushed. Dynamics is D32's open research line
(`docs/design/decisions/world_model.md` D32, D38). So "derive the shape from the parts" is cheap and fits the
contract. "Make it Newtonian" is the D32 research line, and it is much bigger.

## Findings

### 1. Geometry vs dynamics

- **Godot** splits these into two body kinds:
  - A CharacterBody "provides collision detection, but no physics… The physics engine will not move a character body."
  - A RigidBody is moved by forces, and "the physics engine calculates the resulting movement."
  - Either kind may "hold any number of Shape… objects as children". That is a compound shape: the shape is a list of
    geometry, separate from the motion model.
  - Source: https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html
- **Unity's** CharacterController is "simply a capsule shaped Collider" that "does not react to forces on its own".
  Physics-driven movement "is impractical and will feel wrong" for game characters.
  Source: https://docs.unity.com/en-us/engine/current/manual/physics-section/physics-overview/character-control-section/class-character-controller
- **What can be derived from parts:**
  - Geometry: always, by forward kinematics and union.
  - Mass properties: always, by Newtonian sums (§3).
  - Dynamics: only by running an articulated-body solver (§4).

### 2. Deriving a collision proxy from a part tree

- **Compound of primitives.**
  - Jolt's StaticCompoundShape "is constructed once and cannot be changed afterwards"; its children are "organized in a
    tree to speed up collision detection".
  - Jolt's MutableCompoundShape "can be constructed/changed at runtime" and trades speed for that.
  - Source: https://jrouwe.github.io/JoltPhysics/
  - Godot does the same with child shapes (above).
  - Karl Sims built every creature part as a box. He used bounding-box hierarchies to cut part-pair tests from O(N²),
    and clipped connected parts "halfway back from its point of attachment" so joints could swing (Sims 1994,
    https://www.karlsims.com/papers/siggraph94.pdf, physical simulation section).
- **Convex hull and convex decomposition.**
  - V-HACD voxelizes a mesh and splits it into convex pieces (Mamou et al. 2016; original HACD was Mamou and Ghorbel
    2009). Source: https://kmamou.blogspot.com/2012/11/v-hacd-hierarchical-approximate-convex.html
  - It is a tool for arbitrary meshes and relies on heuristics. It is unnecessary when the parts already are
    primitives, as here.
- **Single proxy for movement.**
  - Characters move with one capsule even when the mesh is complex. Jolt says characters are "usually… a simple
    capsule or tall box" (Jolt docs above). Unity's controller is a capsule (above).
  - Unreal's movement sweeps only the UpdatedComponent: "attached components will teleport to the end location
    ignoring collision". For a Character that is the root capsule.
    Source: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovementComponent
  - Why one shape (my synthesis, consistent with the above):
    - A sweep of one convex shape is cheap and well-behaved.
    - Many parts give many contacts, which cause snagging and jitter.
    - Navigation (§5) only understands radius and height anyway.
- **Determinism.** Every option above is pure geometry. In integer or fixed arithmetic it is bit-identical. Cost grows
  with the number of primitives per body times the cells tested.

### 3. Mass properties from parts, and what scaling does

- **Composition.**
  - Mass: M = Σmᵢ.
  - Centre of mass: c = Σmᵢcᵢ / M.
  - Inertia: J = Σ[Rᵢ Iᵢ Rᵢᵀ + mᵢ((dᵢ·dᵢ)E − dᵢ⊗dᵢ)], with dᵢ = cᵢ − c.
  - The tensor form of the parallel axis theorem is J = I + m[(R·R)E₃ − R⊗R].
    Source: https://en.wikipedia.org/wiki/Parallel_axis_theorem
  - This is exact for primitives with closed-form inertia (box, cylinder, capsule), so a closed-form test is easy to
    write.
- **The square-cube law.**
  - Mass ∝ L³ while strength ∝ cross-sectional area ∝ L². An 8× mass gets only 4× bone and muscle area.
    Source: https://en.wikipedia.org/wiki/Square%E2%80%93cube_law
  - Real mammals between 0.04 and 300 kg keep bone and muscle stress roughly constant. They do it by standing more
    upright, with effective mechanical advantage (EMA) ∝ W^0.25. Above 300 kg they show "more pronounced skeletal
    allometry and reduced locomotor ability". Source: Biewener 2005, J Exp Biol 208:1665, doi:10.1242/jeb.01520.
- **Heat, derived for this project** (mass ∝ L³, area ∝ L²):
  - Area per unit heat store ∝ 1/L, so the warming time constant ∝ L.
  - Take `human` with 245 kJ/K over 1.9 m² (`docs/design/tile_and_client.md` §2.1) and scale it 2.5× in length. That
    is about a 4.5 m boss. It gets 15.6× the heat store and 6.25× the area, so it warms 2.5× slower under the same flux.
  - A creator scaling parts without scaling the heat store would break this. So the heat store, area and radiation
    projected area should be derived from the parts, not authored.
- **Speed.**
  - Dynamic similarity holds at equal Froude number Fr = v²/(gL_leg) (Alexander and Jayes 1983). Walking turns into
    running at Fr ≈ 0.4–0.6. Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC6224478,
    https://www.sfu.ca/locomotionlab/assets/dynsimwalk1997.pdf
  - Donelan and Kram found Fr "necessary but not sufficient".
  - Human walking at 1.4 m/s with a leg of about 0.9 m (*leg length from memory*) is Fr ≈ 0.22.
  - Holding Fr fixed, a 2.5 m-leg boss walks at about 2.3 m/s, and a 0.05 m-leg rat walks at about 0.33 m/s (derived).
  - Fr gives a creator-facing check for a plausible speed that follows from part size.

### 4. Articulated-body dynamics, if they went Newtonian

- **The algorithm.** Featherstone's articulated-body algorithm is O(n) in joints and uses reduced coordinates.
  - Reduced coordinates have no joint drift.
  - Maximal coordinates handle contacts, loops and extra forces more easily, but need constraint stabilisation.
  - Sources: https://en.wikipedia.org/wiki/Featherstone%27s_algorithm and RedMax (Wang et al. 2019,
    https://people.engr.tamu.edu/sueda/projects/redmax/WWBHKS2019.pdf)
- **PhysX articulations.**
  - They are reduced-coordinate with "zero joint error by design".
  - They "must have a tree structure".
  - Their cost is "proportional to the number of degrees of freedom".
  - Large angular velocities may need "velocity clamps or damping" to stay stable.
  - Source: https://nvidia-omniverse.github.io/PhysX/physx/5.4.1/docs/Articulations.html
- **Determinism.**
  - Jolt is deterministic when "the same binary code is used". Crossing platforms needs CROSS_PLATFORM_DETERMINISTIC
    (about 8% slower), precise floating-point mode, no FP contraction and Jolt's own trig (Jolt docs above).
  - Godot's built-in physics is reported not deterministic. Sources (community, not official):
    https://www.gdquest.com/library/glossary/deterministic_simulation and
    https://forum.godotengine.org/t/making-physics-fully-deterministic/22575
  - Fixed-point physics (SG Physics 2D, Klotho) is the usual cross-machine route (same sources).
  - This project promises bit-identical results on one machine and only the outcome class across machines. A Python
    articulated solver with a fixed operation order could meet that on one machine, but contact against cells is
    where the outcome class would drift across grids (§6).
- **Precedent: Sims 1994.**
  - Featherstone dynamics, RK-Fehlberg integration with an adaptive step, and box parts.
  - Contact used impulses at high speed and penalty springs at low speed.
  - Sims warned: "Any bugs that allow energy leaks… or even round-off errors, will inevitably be discovered and
    exploited by the evolving creatures." Creatures whose parts persistently interpenetrated were discarded.
  - Source: https://www.karlsims.com/papers/siggraph94.pdf
- **Precedent: Spore** (Hecker et al. 2008, ACM TOG 27(3):27,
  https://chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies).
  - The commercial composable-creature game did not use dynamics for locomotion. It used a particle IK solver, plus
    procedural gaits from duty factor and step trigger.
  - Its constraint "mass values have no physical meaning".
  - Footless creatures "crawl… an inch-worm-like gait".
  - "We also completely ignore intra-character collision because it was too difficult… for arbitrary morphologies".

### 5. Navigation for varied body sizes

- **One navmesh per agent type.**
  - Godot: "each type requires its own navigation map and navigation mesh baked with an appropriated agent radius and
    height". Agents "are exclusively defined by a radius and height value".
    Source: https://docs.godotengine.org/en/4.7/tutorials/navigation/navigation_different_actor_types.html
  - Recast bakes the agent radius (walkableRadius) into the mesh. A Recast answer suggests grouping radii into a few
    size classes, one mesh each (search summary: https://groups.google.com/g/recastnavigation/c/XIjvm79w0U4).
  - Unreal's "Supported Agents" works the same way (forum).
- **Why per agent.** Erosion by the radius is done once at bake time, so each query is a point query.
- **Bosses.** They are commonly given hand-authored arenas or their own coarse navigation. *From memory, not
  verified with a source.*
- **This project already erodes the walk grid by the body.** A node is free iff the blocked predicate is false at its
  centre (`docs/design/tile_and_client.md` §2.3). But `docs/design/bodies.md` §2 keys walk grids on posture height
  alone, because only `human`'s radius exists. **With varied radii the key must become (radius, height)**, or a size
  class. That is a contract change.

### 6. Grid interaction: the current predicate and what breaks

**The current contract** (`docs/design/tile_and_client.md` §2.3, `docs/design/bodies.md` §3.2):
- An upright cylinder overlaps a solid truth cell in [feet + 0.05 m, feet + the posture's height]. The test is a
  disc against a square in integer mm.
- Sliding: try the full step, then the x part, then the y part.
- Each tick's step is less than the radius, so the body can't tunnel. The loader refuses any other step.
- The walk grid is 2-D at 0.1 m.

**General points:**
- **The swept volume can replace the step < radius rule.** A disc translated along a segment sweeps a 2-D capsule (a
  stadium). A sphere sweeps a capsule. Testing the swept shape against cells removes the speed cap. Voxel traversal
  is in Amanatides and Woo 1987, https://www.eecs.yorku.ca/~amana/research/grid.pdf. Shape–box overlap tests are
  *from memory*: Ericson, *Real-Time Collision Detection*, 2005.
- **Rotation breaks the current bound.** A long part turning by ω moves its tip ωL per tick. The no-tunnelling bound
  must be on every point's displacement, not the root's translation. Today facing changes have no collision effect,
  because the cylinder is rotation-symmetric.
- **Thin parts.** A collision part under 0.4 m is below the thin rule. Whether it fits through a gap is a binary
  outcome decided against cells that represent the authored geometry differently at 0.2, 0.1 and 0.05 m. So it needs
  `docs/design/world_model.md` §3's band gate and an outcome margin. Felt volumes under two coarse cells are already a
  Known gap (`docs/design/tile_and_client.md` §2.1, receptor volumes); every small creature inherits it.

**(a) Worm, a horizontal capsule chain.**
- The disc–square test doesn't apply. The predicate becomes 3-D capsule against box, in integers.
- Planning: plan for the head's disc, and have the segments trail along the head's recorded path, the
  follow-the-leader rule. Spore's crawl is the same idea.
- Chords between path samples can cut corners, so segments need their own check.
- A radius of 0.1 m caps the step at under 100 mm per tick (1.0 m/s at 10 Hz) under the current rule.

**(b) Quadruped.**
- An upright cylinder must bound the body's length, so it blocks doors the animal visibly fits.
- An oriented stadium footprint fixes that, but it makes the predicate depend on facing. Turning becomes a
  collision event, and planning needs heading: (x, y, θ), or a turn-in-place check at waypoints.
- Legs are best left out of world collision, as Spore did. Their clearance becomes the z interval under the torso.

**(c) Boss, 3–5 m.**
- Fits the cylinder model directly: a radius of 1–2.5 m trivially satisfies step < radius.
- It needs its own (radius, height) walk grid. A 2.5 m radius erodes most of a 16×10 m tile, which in practice means
  arena-sized scenes.
- Its exchange volume, reach and heat store must scale (§3).
- K1 doors never push bodies (`docs/design/kinematics.md` §1.1). A large body in a door's swept box blocks more
  shifts. That is a gameplay consequence, not a bug.

## Options for this project, ranked

**1 (recommended). Composed geometry and Newtonian mass properties, kinematic movement through one derived upright
cylinder per posture.**
- What it does:
  - Each part is a primitive (capsule, sphere or box) at a socket.
  - Each posture fixes the poses (no animation state, per `docs/design/bodies.md` §3.1).
  - The loader derives, per posture, the smallest enclosing upright cylinder of the posed union. That becomes the
    movement proxy.
  - It also derives mass, centre of mass, inertia, heat store and area from the parts.
- Contract changes:
  - The archetype format gains primitives and sockets.
  - Walk grids are keyed on (radius, height).
  - The radius moves per posture or stays per archetype.
  - Heat-store fields become derived, not authored.
- Tests the verification rule demands:
  - Closed-form tests of the composed mass, centre of mass and inertia against analytic composites.
  - The enclosing cylinder against a hand-computed pose.
  - Cross-grid blocked outcomes with an outcome margin.
  - The existing step property test.
- Determinism risk: low. Integer µm and mm; derived once at load.
- Weakness: elongated bodies are over-bounded (the quadruped and door problem).

**2. Option 1 plus per-part or footprint collision for elongated bodies.**
- What it adds:
  - An oriented stadium footprint (quadrupeds) or a capsule chain (worms) as the movement proxy.
  - Facing-dependent blocking.
  - Swept tests or a per-point displacement bound replace step < radius.
  - Follow-the-leader or (x, y, θ) planning.
- Cost:
  - The blocked predicate is rewritten from a 2-D disc to 3-D capsule-against-box. That is a contract change in tile
    §2.3.
  - The walk grid gains heading or a trailing rule.
  - New cross-grid tests are needed for turning and for squeezing through gaps, each with band gates.
- Determinism risk: low if integer, but each tick costs parts × cells.
- When: only once a non-upright creature is actually authored.

**3 (defer). Newtonian articulated dynamics on the server (Featherstone).**
- This is D32. It needs:
  - Closed-form tests (pendulum, free rotation, energy conservation).
  - Contact against stair-stepped cells, whose normals and outcomes vary with grid spacing.
  - A locomotion controller. Sims evolved his; Spore avoided dynamics entirely.
  - A float operation order fixed for same-machine bit identity.
- Sims's warning applies: agents that learn, like Maxim NPCs, exploit integration error.
- This is the largest cost and the least precedent for creator-built creatures.

## Claims I could not verify

- Bosses use arenas or bespoke navigation: from memory.
- Ericson's capsule–box tests: from memory, not fetched.
- PhysX's same-platform determinism wording: search snippets only.
- Unreal's capsule-only movement: verified only through the MovementComponent API note, not a guide page.
- Human leg length of 0.9 m: from memory.
- Godot's physics nondeterminism: community sources, not official documentation.
- The V-HACD date: sources conflict between 2009 and 2016.
