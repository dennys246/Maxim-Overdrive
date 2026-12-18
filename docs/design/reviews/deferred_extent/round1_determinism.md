# Round 1, Determinism and replay (D): `deferred_extent.md` at dd2ff9d

**Summary:** 1 BLOCKER, 5 SHOULD-FIX, 3 NIT. The design's core move is sound for bits: integer accumulation of a fixed
per-step m makes "N steps = N·m" exact, the predicate is monotone in each D (correctly rounded int→float, multiply and
fsum are all monotone), and a least-s search on a monotone integer predicate is exact. What is not sound is the claim
that sleep on against sleep off gives identical bits "by construction": §6 digests the very state that differs between
the two (D1), and the contract leaves open several things the claim depends on: the int64 range (D2), the expression
that must be one code path (D3), the order inside a step and the catch-up count (D4), and the wake triggers (D5).

Computed in `<scratchpad>/dx1/determinism/probe.py` with the worktree's venv (numpy 2.5.5, arm64). Anything from
memory is marked so.

### D1 BLOCKER. deferred_extent.md::§6 "Digest" and §4 "The test": the digest hashes stale D and the sleep records, so sleep on and sleep off digest differently on every physics tick an object sleeps

§6 digests "D, the fixed thresholds and the sleep records". While asleep, §4 leaves D at its entry value and catches it
up only at wake ("each D becomes D + m·(steps asleep)"). Under sleep off, the same node's D rises by m every physics
step and there are no sleep records.

**Failure scenario:** a cold crate sleeps at tick 100 with s* = 307. In the sleep-on run the fuel member's bytes at
ticks 105…1630 hold D_entry, an entry step and s*; in the sleep-off run they hold D_entry + m·s and no sleep record. The
per-tick digests (sim_core §9, bar 4) differ on every one of those ticks, so fire_model §6's "sleep on against sleep
off, with identical bits" and world_model §1's "results are bit-identical with sleeping on or off" fail by
construction at the level every other determinism test reads. Two consequences follow:
- the §8 test can only pass by comparing something narrower than the tick digest (state after a forced wake), which
  is not what fire_model §6 or world_model promise;
- sleep becomes an input to the digest. If sleep is the budget lever world_model §1 describes (a host may turn it on or
  off), replay must reproduce the setting, yet neither `SimConfig`, the header (boundaries §6.3) nor the log records it,
  so a replay with the other setting reports a first difference at the first sleeping tick. A save taken under one
  setting and loaded under the other also changes the bits.

world_model's sleep rule rested on "a step there changes nothing". Deferred extent breaks that premise (D changes every
step), so the contract has to say which representation the digest and the save hold.

**Fix (unverified):** make sleep a pure cost device, like `contact`, which is derived and never digested. The digest
and the save hold the logical D = D_entry + m·(physics steps since entry), and neither holds the entry step or s*. A load
starts every object awake, and an object re-enters sleep when it is eligible. Bits can't move, because sleeping changes
none. The cost is forming the logical D for sleeping nodes once per physics step for the hash: integer multiply-adds
over at most 1.44×10⁶ values, small next to the solid's 21–23 ns per node (fire_model §8.3). The sentence in §6 "a load
re-derives nothing a sleeping object scheduled" then goes. The alternative is to put the sleep switch in `SimConfig`, so
it is hashed into the header, and to restate fire_model §6's test as something weaker than identical bits. That is a
contract change the owner would have to rule on.

### D2 SHOULD-FIX. deferred_extent.md::§2 "Capacity", §3 "Mass": D_m and m can exceed int64 before any predicate runs, and numpy's out-of-range cast differs by CPU

§2's capacity wake keeps D below 2⁶², but two other integers the contract defines are formed by casting a float that
can pass 2⁶³:
- **D_m = ⌈ε_m·φ^(1−n)/q⌉.** At n = 10 (chemistry's cap) it passes 2⁶³ once φ < 0.34 (computed: 8.7×10¹⁸ at φ = 0.34,
  1.14×10¹⁹ at 0.33, 5.3×10⁴¹ at 10⁻³). §2 says that integer "grows past any width" and answers with the capacity term,
  but D_m is itself stored as an integer (§6, "fixed thresholds").
- **m = round_half_even(k·Δt/q).** In the deferred band k is bounded only by k(T_cut). The schema admits A up to 10⁴⁰,
  E from 0 and t_cut_k up to 10⁴ K. A PMMA-like set (A = 8.5×10¹², E = 188 kJ/mol) with T_cut at 1,000 K gives
  k·Δt/q = 1.19×10²², and A = 10⁴⁰ with E = 0 gives 9.2×10⁵⁸. §2's "a single step whose m would pass 2⁶² applies at
  once" is right in intent, but as written it compares m, which can't be formed.

Casting a float at or above 2⁶³, inf or NaN to int64 is undefined in C. Measured here on arm64, numpy saturates to
2⁶³−1 (and NaN gives 0). On x86-64 it yields INT64_MIN (from memory: cvttsd2si's "integer indefinite").

**Failure scenario:** a node with an n = 3 reaction burns down to φ = 10⁻³. On x86, D_m becomes −2⁶³, the mass term
D ≥ D_m holds on every step, and the node applies every step and never sleeps. On arm64, D_m saturates, the mass term
never fires, and only the capacity term wakes it. Each machine repeats its own bits, but the cross-machine outcome
class (§7) now differs in sleeping and wake cadence for a reason §7 doesn't cover. A negative m on x86 would also make D
fall, which breaks the monotonicity §3 and §4 rely on.

**Fix (unverified):** state both clamps as float comparisons before any cast: D_m = 2⁶² when ε_m·φ^(1−n)/q ≥ 2⁶²
(including inf), and "k·Δt ≥ 2⁻² applies at once" compared in float. Then add both to §8's tests, each proved by
deleting the clamp.

### D3 SHOULD-FIX. deferred_extent.md::§3 "Heat": `math.fsum` per node can't run on the shipped path, so the build will need a second expression, and the sleep search must not diverge from it

`math.fsum` is scalar Python. Measured over 4.8×10⁵ nodes × 3 reactions, it takes **0.36 s per physics step** (the
physics step is 0.5 s of world time, and the server already runs about 0.7 s per 0.5 s step, fire_model §8.3). A
vectorised fixed-order sum, (w₀D₀ + w₁D₁) + w₂D₂, takes 7 ms. **The two differ in the last bit on 91,594 of 480,000
nodes.**

**Failure scenario:** 6.1 vectorises the awake check as a numpy sum, and the sleep search calls `math.fsum` as §3 and
§4 literally say ("the expression an awake object evaluates"). The sum is within an ulp of W on about one node in five.
On those nodes the sleeping object's s* lands a step away from the awake object's application, and the sleep-on/off test
goes red on a code path the contract mandated.

A second ordering hazard sits in the same sentence. "In reaction order" is undefined: `reactions` is a name-keyed mapping
(chemistry.py, `MapOf`), its c14n digest sorts keys, and Python iterates it in file order. Two chemistry files that
differ only in YAML order have the same header digest but different iteration orders. That changes a left-to-right sum's
bits and the D columns' byte order in the tick digest (fsum's value is order-free, but its column layout is not).

**Fix (unverified):** name a vectorisable, monotone, fixed-order expression: products in float64, then added left to
right in reaction-name order. Each correctly rounded step is monotone, so §3's monotonicity argument holds. Require the
sleep search to call that same function on the sleeping rows. Fix D's columns to reaction-name order too.

### D4 SHOULD-FIX. deferred_extent.md::§3 "Applying" and §4 "Wake": the order inside a step, the catch-up count and m's source are unstated, and "by construction" depends on all three

Sleep-on/off identity needs the sleeping object to reproduce the awake sequence exactly. The contract doesn't fix that
sequence:
- **Add, test, apply.** Does a cold step add its m to D first, then test the predicate, then apply D (leaving D = 0)?
  Or does it test the D of earlier steps and apply it, then add this step's m (leaving D = m)? Both are deterministic,
  and they differ in every D after the first application. s* ("predicate on D + m·s first holds") matches only the
  first.
- **The catch-up count.** At a forced wake on a physics tick, the action applies in step 1 of the tick and physics runs
  in step 6 (sim_core §3). Then "D + m·(steps asleep)" has to count the physics steps completed before this tick. If it
  counts this tick's step too, the tick's m is added twice, once by the catch-up and once by the solid.
- **Where a wake is applied.** A woken object has to rejoin the solid's single table pass in key order (fire_solid §5.4:
  bincount, full table). If a separate wake routine applies it, `pyrolysate_out` and the enthalpy are summed in a
  different order, and the bits differ. The design doesn't say this, nor how ties among objects waking on one step are
  ordered (object_id).
- **m while asleep.** §4 says each D grows "by its m". If that m is recomputed at wake or at load from T by another path
  (scalar `math.exp` against vectorised `np.exp`; on x86 AVX-512 numpy's f64 exp is its own implementation, from memory
  and unmeasured), it can differ in its last unit. Measured on arm64: contiguous, strided, one-element and `math.exp`
  paths all agree over 2×10⁶ values. So this can't be shown here, which is also why it needs stating.
- **W.** §3 says the weights are fixed "when its φ last changed", but W is "at its current mass and T" with c(T) a RAMP.
  An awake cold node whose T drifts by conduction while φ holds has no defined W.

**Failure scenario:** each of these is an off-by-one m, or one summation order, between the sleeping and awake paths.
The §8 test would catch it at build time, but the contract says the property "holds by construction", and the
scheduler, the save and the ledger all depend on the convention.

**Fix (unverified):** state in §3 the order add → evaluate → apply, and that D = 0 after application. In §4, say that
steps asleep counts the physics steps completed before the wake's tick, that a woken object runs the same table pass in
key order on the step it wakes, and that the m used while asleep is the m the entry step computed, stored with the
sleep record and never recomputed. Say whether W is refixed every step or only with φ.

### D5 SHOULD-FIX. deferred_extent.md::§4 "Entry" and "Wake": the wake triggers are an open list, not an invariant

"Contact, flux, an `imagine` or an action touching it" is a list. Bit identity needs an invariant: an object stays
asleep only while every input its awake step reads is bitwise what it was at entry. That covers its nodes' T, every
contact cell's T, the ambient the open-air loss reads, incident flux, any pilot, and the chemistry regime. The check
belongs at the start of the solid's own step, in the same physics step the input changed.

**Failure scenario:** a heat-law substep changes a contact cell's T by one ulp (no action, no flux record). The awake
object's surface node takes that ulp this step. The sleeping object, waiting for a "touch", doesn't, so its T differs
from then on and the two runs diverge with no event to point at. The same happens if detection reads the cell field one
law later in the tuple than the solid does.

**Fix (unverified):** replace the list with the invariant, stated as "the inputs the solid's step reads for this object,
compared bitwise against their values at entry". Test it by planting a one-ulp change in each input kind.

### D6 SHOULD-FIX. deferred_extent.md::§3 "Mass" and §4: a reaction whose reactant is spent keeps accruing m, and for n < 1 it wakes every step

§4.2's exact update gives φ = 0 exactly past depletion. A spent reaction is still "carried" (§6, fixed at insertion),
and its m = k(T)·Δt/q stays positive. For n < 1, D_m = ⌈ε_m·0^(1−n)/q⌉ = 0, so the mass term holds every step and the
node can never sleep. For n = 1, D_m stays ε_m/q, so a burnt-out PMMA-like node wakes every ≈307 steps (2.6 min at
25 °C, computed: m = 1.72×10¹², D_m = 5.29×10¹⁴) forever, to apply an extent to nothing. That defeats sleep for exactly
the burnt-out objects §3 says the design now handles. It is deterministic, so it isn't a bit defect, but it is a sleep
defect, and the cost lands on every world with ash in it.

**Fix (unverified):** a reaction with φ = 0 contributes m = 0 (it has nothing to progress), stated in §2. Test it with a
spent n = 0.5 node that must sleep.

### D7 NIT. deferred_extent.md::§7: "a wake may land a step apart … bounded by one step's extent" is false for small m, and the function it names is the wrong one

If m differs by one quantum across machines, s* moves by about s*/m = D_m/m² steps. That exceeds one step when
m < √D_m ≈ 2.3×10⁷ (k·Δt below about 1.2×10⁻¹²), and there s* is already beyond 2.3×10⁷ steps, about 133 days at 0.5 s.
The pending-extent difference at a given step is s·Δm·q, which grows with s and is not bounded by one step's extent.
D_m also reads `pow`, which is platform-dependent. The outcome class is unaffected at these scales, so only the claim is
wrong. The solid will also compute k with `np.exp` (vectorised), not `math.exp`. Its bit entries, `cpu_features` and
`os`, are already in `intent_log.BIT_ENTRIES`. Reword: across machines m and D_m may differ in their last unit, and a
wake moves by about s*/m steps.

### D8 NIT. deferred_extent.md::§6 "Digest" and "Budget": the digest member, the version bumps and the cost aren't named

sim_core §9 owns the member list. The tick digest is at `sha256/raw-1` in code and has no fuel member yet, so 6.0b adds
one. §6 should say whether D and its thresholds are columns of 6.0b's `nodes` member, which would make 6.1 a scheme bump
recorded per sim_core §12, or a member of their own.

My reading of the version question: chemistry v2, yes (stated). Tick-digest scheme, yes, at 6.1 unless 6.0b carries D.
Intent-log format, no: there are no new record kinds, and t_valid_k reaches the header through the chemistry digest. The
header changes too only if D1 is resolved by putting the sleep switch in `SimConfig`.

D changes every physics step for every cold awake node, so its column is rehashed every physics step. Hashing 11.5 MB
took 5.3 ms here, against sim_core §9's 1.6 ms for all cell fields at 0.1 m. The 11.5 MB budget also leaves out the
per-reaction D_m and w and the per-node W, about 27 MB more at the same counts. Both are for the Performance reader.

### D9 NIT. fire_solid.md::§5.4 (as amended): "Δ(deferred heat)" as a storage term has no matching inventory term

While a node only accrues D, nothing else changes: sensible heat, inventory and flows are all untouched. Booking pending
heat as a store that grows therefore leaves storage ≠ input − output on every cold step. On application the mass leaves
and the heat lands in one step, which balances by the reference-enthalpy terms without a pending store. Either drop the
term or pair it with a pending-inventory term. Raised for the Physics reader, because "the ledger balances every step"
is one of §8's tests and has to hold equally with sleep on and off.

## What I checked

- The design, the note, O194, the fire_solid and fire_model diff and the three commit messages. The commit's word
  counts and the 11.5 MB, 2.7×10⁻²⁰, 2.7×10⁻¹¹, 0.5-of-extent and 16-year figures recompute correctly.
- boundaries §6.2–§6.3, sim_core §3, §8–§12 and §14, `test_replay.py`'s docstrings, `intent_log.BIT_ENTRIES` and
  `environment.capture`, world_model §1's sleep rule, and the known gaps `hess-admission…` and
  `replay-across-environments…`.
- `chemistry.py` (schema ranges: A ≤ 10⁴⁰, E ≥ 0, n ≤ 10, t_cut_k ≤ 10⁴; reactions name-keyed) and `fuel_catalogue.py`'s
  truncation code that is to retire.
- Monotonicity: int64 to float64 rounding, the float product with w ≥ 0, and correctly rounded sums are each monotone,
  so §3's claim holds for fsum and for a fixed-order sum. A least-s search on [0, ⌈(2⁶² − D)/m⌉] never overflows,
  because the capacity term brackets it. The contract should name that bracket; folded into D2 and D4.
- Rounding: Δt formed as 500000·10⁻⁶ or 500000/10⁶ is exactly 0.5. Multiplying by 2⁶⁴ is exact. `np.rint` and Python
  `round` are both half-even under the default FP mode. For PMMA at 25 °C, m = 1.72×10¹² < 2⁵³, so rounding is real but
  exact.
- Probes (arm64): `np.exp` contiguous, strided and one-element, and `math.exp`, agree bitwise over 2×10⁶ values; numpy
  saturates out-of-range casts; fsum per node costs 0.36 s per step against 7 ms vectorised, and they differ on 19% of
  nodes; SHA-256 of 11.5 MB takes 5.3 ms. x86 (AVX-512 exp and the cast's INT64_MIN) is from memory, not measured.
- No wall time, set or dict order appears in the design apart from "reaction order" (D3) and the wake tie order (D4).
