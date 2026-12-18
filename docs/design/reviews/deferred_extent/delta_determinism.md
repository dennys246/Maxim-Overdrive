# Delta round, Determinism and replay (D): the fold af7c00a..51f0861 (`validity_floor.md`, O194 R5)

**Summary:** 0 BLOCKER, 1 SHOULD-FIX, 1 NIT. Round 1: 8 rejected (superseded), 1 fixed. The commit message's claims I
checked hold: no accumulator, digest member, save field or world limit remains in any design (grep of `docs/` outside
reviews and decisions finds `deferred_extent` / `T_cut` only in the superseded note, the spike's research records and
chemistry v1's closed plan); `fire_model.md` is byte-identical to `origin/main` (`diff` empty), so §8.2's sleep rule
("compact-support laws only, at bitwise equilibrium with zero forcing") is main's; fire_solid §5.4 and §6 (save) carry
no deferred state. The floor is sound for bits at its boundary: `t < T_valid` is an exact IEEE comparison, the same
in `np.where` and in `Reaction.rate_per_s`, and at T = T_valid and its neighbours `np.where` and the scalar path give
the same k bitwise, and over 10⁶ temperatures in [298, 2000] K the two paths agree on every value on arm64 (probe4.py). Chemistry v2's golden handling matches the v1 precedent (2f251dd: header fixture regenerated,
machine-free; `alley.log` re-recorded in ubuntu:26.04 linux/amd64 on the locked stack, O152 (4), O153 (2)). The one
real defect: "rate exactly zero" does not make §4.2's frozen-T update an identity (DF1).

Computed in `<scratchpad>/dx2/determinism/` (probe.py to probe4.py) with the worktree's venv (numpy 2.5.5,
arm64). Anything from memory is marked.

## Round-1 statuses (reviewer-set, read from the tree at 51f0861)

| Finding | Status | Why |
|---|---|---|
| D1 BLOCKER, digest hashes stale D and sleep records | rejected | Superseded: no D and no sleep records exist. `validity_floor.md` §4 "no new state, digest member, save field"; fire_solid §5.4's digested list is back to tables + `pending` + counter; fire_model §8.2 is main's. Sleep's bit identity rests again on bitwise equilibrium, which the floor serves (see DF1 for the one gap). |
| D2 SHOULD-FIX, int64 overflow of D_m and m | rejected | Superseded: no integers are formed; the floor is a float comparison. |
| D3 SHOULD-FIX, fsum vs vectorised sum | rejected | Superseded: no weighted predicate sum exists. |
| D4 SHOULD-FIX, add/test/apply order, catch-up count, m while asleep | rejected | Superseded: nothing is caught up at wake; a sleeping object's state equals its awake state by §8.2's equilibrium rule. |
| D5 SHOULD-FIX, wake triggers a list, not an invariant | rejected | Superseded: the list was deferred extent's §4; sleep and its wake rule are 6.2's under fire_model §8.2 (`validity_floor.md` §4). The invariant point belongs to 6.2's design, not this one. |
| D6 SHOULD-FIX, spent reaction keeps accruing m | rejected | Superseded: nothing accrues; a spent reaction above its floor updates 0 → 0 exactly (max(0, ·)). |
| D7 NIT, cross-machine wake shift claim | rejected | Superseded: the sentence and the wake are gone. Cross-machine, a node within an ulp of T_valid may step on one machine and not another; the step it takes is at most k(T_valid)·Δt, which §2's bound makes negligible, so the outcome-class promise holds. |
| D8 NIT, digest member and version bumps unnamed | rejected | Superseded: no member. Its version reading stands and the design matches it: chemistry v2 yes, intent-log format no, tick-digest scheme no. |
| D9 NIT, Δ(deferred heat) with no inventory term | fixed | The term is deleted from fire_solid §5.4's storage line. |

## New findings

### DF1 SHOULD-FIX. validity_floor.md::§1 "The floor" (and fire_solid.md::§4.2): a zero rate does not make the frozen-T update an identity, so a node's first step below its floor moves its mass by an ulp, up or down

§1 says below T_valid "its rate is exactly zero" and that a cooled object therefore "reaches the bitwise equilibrium
`fire_model.md` §8.2 asks of sleep". That needs the *step*, not the rate, to be an identity. §4.2's update with k = 0 is
ρ_new = max(0, ρ^(1−n))^(1/(1−n)), a `pow` round trip, which is not exact for n ≠ 1 (n = 1 is ρ·e⁰ = ρ, exact).

Measured over 10⁶ uniform ρ in [10⁻³, 1200] kg/m³ with k = 0 (probe.py, probe2.py):
- n = 0.5: 478,315 changed on the first step (239,330 up, 238,985 down); n = 1.5: 467,181; n = 2: 145,652; n = 3: 13.
  The same on φ ∈ (0, 1]: 470,764 at n = 0.5.
- It settles: zero changes from step 2 (n = 0.5, 2) or step 3 (n = 1.5; 7 nodes on step 2). Each change is one ulp.

**Failure scenario:** a crate with an n = 0.5 reaction burns, then cools through T_valid. On its first step below the
floor, about half its nodes lose an ulp of ρ and half gain one. A gain is negative consumption: §4.2's "heat sink comes
from the mass consumed" books a negative heat and `pyrolysate_out` a negative mass, so fire_solid §5.4's ledger sees
flows of the wrong sign and §6's positivity row ("rates exactly zero below T_valid") passes while the state still
moves; the equilibrium row passes only if it compares consecutive steps, not against the initial state. Sleep entry
(6.2) is delayed one or two steps, and because `pow` is libm/SIMD-dependent (from memory: numpy's f64 `power` dispatch
differs by CPU; unmeasured here), which nodes move differs across machines. Each machine repeats its own bits, so this
is not a replay break, but §1's "bitwise equilibrium" claim is false as written, and the delta-form equilibrium is
exactly what DP-S1 and fire_model §3.1 set the cutoff up to guarantee.

**Fix (verified for the identity, by construction and probe):** state in §1 (or §4.2) that a node whose rate is zero
keeps its ρ and consumes nothing: the update is applied as `np.where(k > 0, update(ρ), ρ)`, not only the rate. Add to
§5: an n = 0.5 and an n = 1.5 node with arbitrary ρ, held one step below its floor, keeps ρ bitwise and books zero
consumption and zero heat; proved by deleting the guard (the probe's 47% go red).

### DF2 NIT. validity_floor.md::§2 and §5 "at the bound and one quantum past it": the bound reads `math.exp`, so a recipe within an ulp of it loads on one platform and is refused on another

`Reaction.rate_per_s` evaluates k(T_valid) with `math.exp`, the platform libm (macOS libm and glibc are not both
correctly rounded; from memory). A shipped recipe whose Σw^min(n,1)·k(T_valid)·t lands within an ulp of 2.87×10⁻⁵ (or
its heat of 0.05 K) is admitted on one machine and refused `cutoff_truncates` on another, which is a different world,
not a different outcome class. This is carried over unchanged from chemistry v1's T_cut bound, and the existing tests
dodge it by pinning E = 0 (`tests/test_fuel_catalogue.py::_constant_rate`, where exp(−0) = 1 exactly), so §5's
"at the bound" test is machine-free only if it keeps E = 0. **Fix (unverified):** say in §5 that the boundary tests
use E = 0 fixtures, and record the shipped-data case as a known gap or require shipped recipes to clear the bound by a
stated relative margin (for example 10⁻¹², far above libm's few-ulp spread). Low severity: the shipped chemistry is
empty today.

## What I checked

- `git diff af7c00a..51f0861`, the commit message, `validity_floor.md` whole, O194's amended record and index row,
  fire_solid §4.2, §5.1, §5.4, §6, §8's rows; fire_model.md against `origin/main` (identical) and against dd2ff9d^.
- `chemistry.py` (`rate_per_s`: `t_k < t_cut_k` → 0.0, else `math.exp`), `fuel_catalogue.py`'s bound (`r.rate_per_s(r.t_cut_k)`),
  the shipped `data/materials/chemistry.yaml` (v1, reactions empty), `tests/fixtures/formats/v1/chemistry.yaml` (the
  v1 golden that stays), `alley.log` and `intent_log_header.json` (both carry the chemistry entry at v1), and
  2f251dd's and 748baf9's re-recording procedure, which §4's "re-records them in CI's Linux image" matches.
- Boundary probes: T = T_valid and its two neighbours give identical k from `np.where` and the scalar path; `np.where`
  over T far below the floor with A = 10⁴⁰, E = 10⁷ underflows to 0 silently under numpy's default `under='ignore'`
  (no warning to turn into an error; only an explicit `errstate(all='raise')` would raise, and no fuel code sets it).
- The frozen-T update at k = 0 (DF1) for n ∈ {0, 0.5, 1, 1.5, 2, 3} on ρ and φ, and its settling over 20 steps.
