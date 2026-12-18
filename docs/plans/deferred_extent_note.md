# Deferred extent: replacing the cutoff's truncation (a note, on paper)

**Status:** ruled (O194, R1–R4); the contract is `docs/design/deferred_extent.md`. Written as a proposal for the owner
and a design review (CLAUDE.md, "A design that changes the architecture is reviewed before code"), not a contract.
Nothing here changes code. It answers the owner's ruling of 2026-12-17 after chemistry v1: close the known gap
`cutoff-heat-bound-is-per-kilogram-of-the-object` now rather than bound it, because the error grows with world size
and sleep length.

## 1. The problem

`fire_solid.md` §4.2 (O179) zeroes each reaction below its cutoff T_cut ≥ T∞,max + δ, so a cooled object reaches
bitwise equilibrium and can sleep (`fire_model.md` §3.1, DP-S1: without a cutoff Arrhenius removes 18 ulp per step
even at 20 °C; §8.2: sleep only "at bitwise equilibrium with zero forcing"; §6: "sleep on against sleep off, with
identical bits"). What the cutoff drops is lost: over a window t a cut reaction loses at most k(T_cut)·t of its
component, and O190 R2 and R5 bound that over §4.6's 1,500 s, per kilogram of the object.

Three facts make the bound a poor fit for the game:
- **It grows with t.** k·t has no limit; 6.2's sleep cap, which sets the game's t, is unset. At T_cut 25 °C `PMMA1`
  passes 100% of its mass after about 62 days (planning_3 question 1).
- **It is judged at the wrong scale.** Per kilogram of the object, a burnt-out node holding a remainder sees more (the
  known gap's 0.024 against 0.06 K on the fixture). Judged per remainder, it refuses `PMMA1` at every legal cutoff
  (0.23 K at 298.15 K; O190 R5). No tolerance fixes both.
- **It turns physics into a refusal.** A real data set is refused because of a performance device.

## 2. The proposal: defer, don't drop

Below T_cut a reaction is not set to zero; its progress is **deferred**: recorded exactly, applied later.

- **The rate law is separable.** §4.2's r = A·(ρ_s/ρ_s0)^n·ρ_s0·e^(−E/RT) is k(T) times a function of density, so over
  any temperature history with the density held, ρ^(1−n) falls by (1−n)·ρ_s0^(1−n)·X (for n = 1, ln ρ falls by X), where
  X = ∫k(T) dt. The frozen-T update §4.2 already uses is this with X = k·Δt. So progress below T_cut is one number per
  node per reaction, X, and applying it is the same exact update, whatever the temperature did meanwhile.
- **X is an integer count of quanta.** Each physics step a node below T_cut adds m = ⌊k(T)·Δt / q⌉ to an integer
  accumulator, computed from T's bits, with q a fixed quantum of extent. Integers add exactly, so N steps at one
  temperature add N·m, bit for bit, and a sleeping object fast-forwards its accumulator by multiplication. Sleep on and
  sleep off give identical bits (§6's test keeps its meaning); a node's state between applications is "T constant,
  accumulator rising by a known integer", the equilibrium §8.2 asks for, generalised.
- **A wake threshold bounds what is pending.** When a node's pending extent would change its mass by ε_m of the
  component, or its temperature by ε_T through |ΔH| over the node's own heat capacity (its current mass, not the
  object's), the extent is applied: mass by the exact update, heat into the node in the same step. A sleeping object
  computes at sleep entry the tick its accumulator crosses the threshold and schedules a wake there, as game engines
  wake sleeping bodies on timers.
- **Nothing is lost.** Mass and energy are conserved exactly; only their timing moves, by at most the threshold. The
  error is bounded per node at every moment, independent of t, of world size and of the sleep cap, and judged at the
  scale P3 asked for (what remains in the node).

**What this removes:**
- §4.2's truncation bounds in mass and heat, `fuel_catalogue._truncated`, the catalogue's `cutoff_truncates` check,
  `TRUNCATION_WINDOW_S` and the two known gaps it owns (the per-object heat bound, and the cutoff's room-temperature
  validation becomes moot for loss, though not for the kinetics themselves). The code `cutoff_truncates` stays in
  the enum (append-only) and is no longer produced.
- 6.2's sleep cap as an accuracy device; it may still exist for cost.

**What stays:** O179 R1's declared ambient cap and margin, and T_cut ≥ T∞,max + δ: T_cut becomes the boundary between
stepped and deferred progress, and a cooling surface still crosses it.

## 3. The contract a design must settle

Each of these is a value another module reads, so it belongs in the owner section (`fire_solid.md` §4.2), not in
code:

1. **The quantum q,** and the accumulator's width. At 25 °C `PMMA1`'s k is 1.87×10⁻⁷ s⁻¹, 9.4×10⁻⁸ of extent per
   0.5 s physics step; q must
   resolve the slowest admitted rate at T∞,max + δ to the authored precision (5×10⁻⁶ relative), and the accumulator
   must hold a threshold's worth (ε_m / q) without overflow. A 64-bit integer with q = 2⁻⁶⁴ of extent holds about
   5×10⁻¹ of extent; whether that suffices is the design's to show, as a derived number.
2. **The rounding** of k(T)·Δt to quanta: round half to even from the float's bits, so the same T gives the same m on
   one machine; across machines only the outcome class is promised (the machine-rounding known gap applies).
3. **The thresholds** ε_m and ε_T, derived from §4.6's spreads as O190 R2's were, but now per node and per pending
   extent, never over a window.
4. **When a wake applies the extent** within the tick: before or after conduction, and in which law's write window,
   so the field registry declares the writer (sim_core §5.1).
5. **State and formats:** the accumulators are node state, so they enter the tick digest, the checkpoint and save v0's
   requirements (§5.5), and the solid's work counters. The chemistry format does not change.
6. **Heat-driven wake:** a node warmed above T_cut by a neighbour applies its pending extent before stepping, so the
   two regimes never hold progress for one reaction at once.

## 4. Alternatives weighed

- **(a) Keep the cutoff and its bounds** (today, O179, O190). Cheapest; the gap stays and grows with t; real data can
  be refused.
- **(b) Exact catch-up at wake, in floating point:** fast-forward a sleeping object by the closed form. Conserves mass;
  but N float additions are not one multiplication, so sleep on and off differ in their bits, which §6 forbids, and
  the heat's timing has no bound without a threshold. This note is (b) made exact by the integer accumulator and
  bounded by the threshold.
- **(c) Never cut, step everything:** exact, but nothing ever sleeps (DP-S1); the cost the cutoff exists to avoid.

## 5. Bio-faithful integration

Nothing an NPC senses changes in kind: a fire's state reaches NPCs through cells and reductions (`sem_stimuli.md`),
and a deferred extent moves a node by at most ε_T and ε_m before it applies, below any sensor's resolution if the
thresholds are derived as §3 asks. A smouldering object that later flares is now possible where the cutoff made it
impossible; that is the physics, not a regression.

## 6. Sequencing and cost

- **Before 6.1's code.** 6.1 builds §4.2's rate law into the solid; building the cutoff into it and replacing it later
  is the refactor the owner asked to avoid. 6.1's brief (`next_steps/6_1_solid.md`) should wait on this design's
  ruling.
- **Scope:** one design change to `fire_solid.md` §4.2 (and fire_model §8.2's sleep rule, which this amends), a design
  review with Physics, Determinism and replay, Architecture and Bio-faithful integration, then code in 6.1 (the
  accumulator in the solid) and a small catalogue change (removing the truncation checks), with chemistry v1's tests
  for them retired.
- **Cost at run time:** one integer add per cold node per reaction per tick while awake; one multiplication and one
  threshold division per sleep entry. Against §8.3's 47–52 ns per Arrhenius node, negligible.

## 7. Questions for the owner

1. Adopt deferred extent (§2) in place of the cutoff's truncation bounds, as the design to review?
2. Derive the thresholds per node from §4.6's spreads (§3.3), as O190 R2 derived the bounds?
3. Hold 6.1's code until this design is ruled (§6)?
