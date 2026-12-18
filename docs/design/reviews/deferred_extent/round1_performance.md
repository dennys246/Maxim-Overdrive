# Round 1, Performance (reader F): deferred extent (O194), at dd2ff9d

## Summary

1 BLOCKER, 3 SHOULD-FIX, 2 NIT.

The design's run-time cost isn't negligible, and §6 states no time cost at all. The plan says "one integer add per cold
node per reaction per tick … negligible" (note §6). That claim is false at the world's limits. The heat term's
`math.fsum`, as the contract words it, can't be vectorised, and on its own it costs 7–25× the whole 25 ms solid
budget. With a vectorised predicate instead, deferral still adds about 4 ms of compute per step. The per-tick digest
then rehashes D every tick (5 ms), so the total is roughly a third of a budget that the 3-reaction Arrhenius step
already fills. There is a second problem: at the rates the design exists to keep, a wake perturbs the object's
temperature, and the object needs 10⁴–10⁵ steps to return to bitwise equilibrium, so it can wake again before it
ever falls back asleep. The "world limit on carried reactions" is needed. Its value at today's node limit is 3, the
basis the node limit was measured on.

**Machine and load:** all timings are from the owner's M2 (8 cores) with numpy 2.5.5, through the worktree's
`.venv`. Other sessions were running, with 1-minute load averages of 6.1–8.7 (15-minute 17). Figures are the best
and median of 15–21 repeats. Under that load they are upper-leaning, so take them as an order of magnitude and a
ratio, not as budget numbers. The probes are in `<scratchpad>/dx1/performance/` (`probe.py`, `probe2.py`,
`resleep.py`).

## Findings

### F1 BLOCKER. deferred_extent.md::§3 (Heat): `math.fsum` per node per step costs 7–25× the solid budget

**Failure scenario.** §3 fixes the heat term as "Σ over the node's reactions of w_r·D_r ≥ W, summed by `math.fsum` in
reaction order". §4 requires sleeping objects to evaluate "the expression an awake object evaluates, never a second
formula". `math.fsum` is a scalar Python call and has no numpy counterpart. A build that follows the contract
therefore loops over every awake node in Python every step. I measured it at 4.8×10⁵ nodes and 3 reactions (20,000
nodes timed, then scaled):
- with lists prepared outside the timed loop: **181 ms per step**;
- over numpy rows (`math.fsum(w[i]*D[i])`): **626 ms per step**.

The solid's whole budget is 25 ms per 0.5 s step (`fire_solid.md` §1.3). The same predicate vectorised, with the
heat term as a fixed-order column sum (`h = w[0]*D[0]; h += w[r]*D[r]` for r in order), takes **1.8 ms** in total,
mass and capacity terms included (`probe2.py`).

A builder has two ways out, and neither is in the contract. One is a vectorised exact sum, such as Shewchuk
expansions in numpy: not measured, and several times the plain sum at best. The other is a different expression,
which §4 forbids.

**Fix (unverified as a design choice; the timing is verified):**
- State the heat term as a fixed-order float sum over the reaction columns, in reaction order, elementwise over
  nodes. On one machine that is bit-deterministic, which is all the determinism rule promises (`CLAUDE.md`,
  "Determinism"; §7 already concedes cross-machine differences).
- It also keeps the predicate monotone in every D, which §3 and §4 rely on. IEEE round-to-nearest multiplication by
  a non-negative weight, and addition of non-negative terms, are monotone non-decreasing. That is an argument from
  the IEEE standard, not a test I ran. 6.1 should test it.
- Correctly rounded summation buys nothing the predicate needs: it is a threshold compare with a margin of ε_T.

### F2 SHOULD-FIX. deferred_extent.md::§6 (Budget) and deferred_extent_note.md::§6 ("negligible"): deferral adds about 9 ms a step to a 25 ms budget that is already full

**Failure scenario.** The node limit, 4.8×10⁵ padded nodes, is exactly "a 25 ms solid budget per 0.5 s step at 47–52
ns per Arrhenius node" (`fire_solid.md` §1.3). That basis was measured with 3 reactions, `where` plus `exp` over
all nodes (FS-S6, `reviews/fire_solid/determinism_performance.md`). Deferral adds per-step work on every awake node
in the deferred regime. I measured it at 4.8×10⁵ nodes and 3 reactions, with a reaction-major, contiguous, in-place
layout (`probe2.py`, best/median in ms):

| Kernel | ms |
|---|---|
| k = A·exp(−E/RT), 3×N, in place | 4.11 / 4.28 |
| today: the same k, then zeroed below T_cut | 5.13 / 5.42 |
| regime mask | 0.15 / 0.16 |
| m = rint(k·Δt/q), cast to int64 | 1.00 / 1.08 |
| masked int64 add into D | 1.09 / 1.13 |
| wake predicate (mass and capacity as one compare per reaction, heat fixed-order) | 1.76 / 1.85 |
| sha256 of D (11.5 MB), per tick (`probe.py`) | 5.08 / 5.11 |
| copy of D on first write in the window | 0.32 / 0.34 |

What this answers in the brief:
- **`exp` for cold nodes is not a new cost.** `np.where` evaluates both branches, so today's cutoff already computes
  `exp` for every node: 5.1 ms with the cutoff against 4.1 ms without it. Deferral may even drop the `where`.
- **What is new:**
  - quantise, add and predicate: about 4 ms, roughly 8.5 ns per padded node at 3 reactions;
  - D's rehash in the tick digest: about 5 ms. The digest rehashes a member whenever its key moves
    (`tick_digest.py`, `sim_core.md` §9), and D moves every tick while any node in the world is awake and deferring;
  - the window copy: 0.3 ms.
- **Total:** about 9–10 ms per step, roughly +38% on the 25 ms budget. The node limit's basis, 47–52 ns per node,
  becomes about 66–72 ns per node.
- **Layout matters.** A naive node-major version (`probe.py`: `np.where` on (N, 3) arrays with temporaries, plus a
  Python-level column loop) took 28 ms for exp + deferral against 12.5 ms for today's cutoff. That is +16 ms, not +4
  ms.

The note's "Against §8.3's 47–52 ns per Arrhenius node, negligible" is wrong by these numbers. §6 states only a
memory figure, so nothing in the contract would flag this cost.

**Fix (unverified):**
- Correct the note's claim.
- Give §6 a time row: per node-reaction compute and per-tick digest bytes, "measured at 6.1" with these probe numbers
  as the expectation.
- Re-derive the provisional node limit at 6.1 from the solid step including deferral and D's digest, or say that the
  25 ms budget now carries them.
- FS-S7's work counters should include `exp` evaluations and quantised node-reactions per step, not only "deferred
  steps".

### F3 SHOULD-FIX. deferred_extent.md::§4 (Sleep): a wake perturbs T, so a cold object at a deferring rate may never get back to sleep

**Failure scenario.** Sleep entry needs a temperature field unchanged "in the last step, bit for bit". Each wake
applies heat to the node (§3, "Applying"), which moves T off its fixed point. The object must then conduct back to a
bitwise fixed point before it can sleep again.

I measured the return time with a 12-node backward-Euler slab in delta form with a Thomas solve, the form
`fire_solid.md` §4.1 specifies (`resleep.py`). Assumptions:
- PMMA, with k 0.19 W/(m·K) and ρ 1,190 kg/m³ from memory, and c 2,130 J/(kg·K) from the known gap;
- h 10 W/(m²·K) on each face, convective only;
- a uniform perturbation of 0.0008 K (`PMMA1` as 3.5% of the sample) to 0.018 K (near a pure node's 0.023 K at the
  mass threshold).

| Thickness | Steps to a bitwise fixed point |
|---|---|
| 2 mm | 9,400–11,000 |
| 6 mm | 27,000–32,000 |
| 10 mm | 44,000–52,000 |
| 25 mm | 114,000–137,000 |

Adding linearised radiation would shorten these by about 1.6×.

Compare the wake period. Take `PMMA1` deferring at 20 °C, which is legal whenever its cited T_valid is at or below
20 °C ("any value is legal", §6). The mass wake comes at X = ε_m = 2.87×10⁻⁵, after 2.87×10⁻⁵ / 1.15×10⁻⁷ s⁻¹ = 250 s,
which is **500 steps**.

So the object wakes 20–270 times faster than it can re-sleep. It never sleeps, and it pays the full awake step
(conduction, `exp`, deferral, digest) indefinitely. A warehouse of stored fuel at the world limits is then a world
whose fuel never sleeps.

The object returns to sleep only when the wake period is much longer than the re-sleep time. That needs roughly
k < ε_m / (Δt × re-sleep steps): about 6×10⁻⁹ s⁻¹ for 2 mm and 4×10⁻¹⁰ s⁻¹ for 25 mm.

§4 states the sleep mechanism and §8 its bit-identity test, but neither states this duty cycle or its cost. The
cutoff never had the problem: a zero rate never perturbs.

The world limits already assume every node awake, so the 25 ms budget isn't broken by this. What breaks is sleep as
a cost device (`fire_model.md` §8.2), which §5 keeps "for cost".

**Fix (unverified):**
- State the condition under which a deferring object returns to sleep, and its cost when it doesn't.
- Count awake-deferring node-steps and the sleep fraction as work counters, and run them on a cold-storage scene at
  the world limits.
- Owner question: whether R4's T_valid citations are expected to leave the deferred regime empty for cited sets (the
  room-temperature gap suggests the fits' ranges sit hundreds of kelvin above ambient). If so, say what the regime
  costs when a set does populate it.

This review doesn't design the remedy.

### F4 SHOULD-FIX. deferred_extent.md::§6 (Budget): the limit on carried reactions is needed now, and today's node limit implies 3

**Failure scenario.**
- **What the format allows.** A chemistry file holds up to `MAX_ENTRIES` = 256 reactions (`fuel_fields.py`,
  `chemistry.py`). A recipe carries every reaction whose reactant it can hold (§6, `Feeds`).
- **What 256 costs at 4.8×10⁵ nodes** (`probe.py`):
  - D alone is **983 MB**; with D_m, w and a stored m it is 3.9 GB;
  - copying D on first write takes 30–59 ms per step;
  - sha256 of D takes **451 ms per tick**.
- **What 16 costs:** 61 MB for D, 2.2 ms per copy and 28 ms per digest. That is already over the whole solid budget
  before any physics.
- **Per extra reaction:** about 2.9 ns of `exp`, 2.8 ns of deferral and 3.5 ns of digest per node, so about 4.5 ms per
  step at the node limit. The node limit's own basis was measured at 3 reactions (FS-S6).

So the node limit is really a limit on node-reactions: 4.8×10⁵ × 3 = 1.44×10⁶. A recipe with a fourth reaction
breaks the budget at the limit. That is partly pre-existing, since today's `exp` already scales with reactions, but
deferral and D's digest make the per-reaction cost 2–3× larger.

§6 puts the value off "when 6.0b and 6.1 enter them, measured at 6.1". Until then nothing refuses a 256-reaction
recipe, and the catalogue's `_within_limits` checks nodes, segments and surface only.

**Fix (unverified):**
- State the limit as padded nodes × carried reactions, checked where nodes are (scene build, `place`), or as a
  per-recipe reaction cap of 3 beside the node limit.
- Record either as provisional with its basis (FS-S6's 3-reaction measurement).
- The catalogue can refuse a recipe whose carried reactions exceed it at load.

### F5 NIT. deferred_extent.md::§6 (Budget): 11.5 MB counts D only

**Failure scenario.** §3 fixes per node part and per reaction both D_m (an integer, so int64) and w_r (a float), and
per node W. A sleeping object fast-forwards by m, so m must be kept or recomputed from T's bits. That gives 24–32
bytes per node-reaction plus 8 per node: **38–46 MB at the limits and 3 reactions, not 11.5 MB**. Each of these
arrays is also a digested member (§6, "Digest"). D_m and w change only when an extent is applied, so they rehash
rarely, but they are bytes in the save and the checkpoint.

**Fix (unverified):** list every per-node-reaction column with its width, and give the sum.

### F6 NIT. deferred_extent.md::§4 (Asleep): an s* search can silently wrap int64

**Failure scenario.** §4 refines s* "by evaluating that same predicate" on D + m·s. In numpy, int64 array arithmetic
wraps without a warning. I checked: `D=2⁶²`, `m=2⁶¹`, `s=3` gives −6.9×10¹⁸ with `-W error`. A bracketing or
doubling search that overshoots the capacity step therefore evaluates a negative D. Its compares come out false,
and with the monotonicity the search assumes, it returns a wrong s*.

Separately, casting a k·Δt/q at or above 2⁶³ to int64 raises "invalid value encountered in cast", which is an error
under the repository's warnings-as-errors. §2's "a single step whose m would pass 2⁶² applies at once" must
therefore be decided on the float before the cast.

**Fix (unverified):** bound every s* evaluation by the capacity step ⌈(2⁶² − D)/m⌉, which can't overflow, and compare
k·Δt/q against 2⁶²·q in float before quantising.

## What I checked

- **Sources read:**
  - `deferred_extent.md`, the note, and O194;
  - the branch diff to `fire_solid.md` and `fire_model.md`;
  - `fire_solid.md` §1.1–§1.3 and §4.1–§4.3, and `fire_model.md` §8.2–§8.3;
  - B5;
  - FS-S6 and FS-S7 in `reviews/fire_solid/determinism_performance.md`;
  - the two cutoff known gaps (for `PMMA1`'s A, E, ΔH and c);
  - `chemistry.py` and `fuel_fields.py` (`MAX_ENTRIES` 256), `fuel_catalogue.py`, `data/world/limits.yaml`,
    `fuel_feeds.Feeds`;
  - `tick_digest.py` and `sim_core.md` §9 (per-tick rehash on key move);
  - the three commit messages.
- **Measured:** `exp`, quantise, accumulate and predicate over 4.8×10⁵ × 3; scalar `fsum`; copy and sha256 of D at 3,
  16 and 256 reactions; the time to re-sleep after a wake; numpy int64 wrap and cast behaviour.
- **Not checked:** GPU and client costs (none change); Shewchuk-in-numpy cost; the real per-recipe node counts once
  6.0b's recipes exist; radiation's effect on re-sleep (estimated, not run).
