# Delta round 1, Performance (reader F): the validity floor fold, af7c00a..51f0861

## Summary

Round 1: 6 findings (1 BLOCKER, 3 SHOULD-FIX, 2 NIT). Statuses from the tree: 0 fixed, 0 open, 1 deferred (F4's
remainder, which was there before deferred extent), 5 rejected (the design they were about is not built).
New findings on the fold: 1 BLOCKER (outside my lens, but checked by computing it), 0 SHOULD-FIX, 0 NIT.

On my lens, the commit message's claim holds. At run time the floor costs what today's cutoff costs:
- `fire_solid.md` §4.2 keeps main's `np.where` over the full array, never a gather, with T_valid as the threshold in
  place of T_cut.
- `validity_floor.md` §4 and the edits to `fire_solid.md` §5.4 and §5.5 take out every piece of deferred state: no
  accumulator, digest member, save field, ledger term or world limit is added.
- So the basis of the 4.8×10⁵-node limit (FS-S6: `where` plus `exp` over every node, 47–52 ns per node, 3 reactions)
  is unchanged.
- Sleep goes back to `fire_model.md` §8.2 as main states it. Below every floor the rate is exactly zero, so a cooled
  object reaches its bitwise fixed point, and nothing perturbs it after that.
- The load-time cost is unchanged. `TRUNCATION_WINDOW_S` = 1500 s already exists in `fuel_catalogue.py`, and
  `_cuts_negligible` / `_truncated` already evaluate `rate_per_s` at the threshold once per reaction, then loop over
  recipes × corners. The floor renames the threshold the loop reads. It adds no evaluations.

The new BLOCKER is not about cost. §2's bound, read on a floor that is actually cited, refuses the materials it is
meant to admit. Details are in DF1.

## Round-1 statuses (set by me, from the tree at 51f0861)

| Finding | Status | Reason |
|---|---|---|
| F1 BLOCKER, `math.fsum` per node per step | rejected | The design it applied to is superseded (O194 R5). No wake predicate or heat sum per node exists in `validity_floor.md`. The rate is `np.where` on a per-reaction scalar threshold. |
| F2 SHOULD-FIX, about 9 ms a step on the 25 ms budget, and the note's "negligible" | rejected | There is no quantise, accumulate, predicate or D rehash. The step is today's `where` plus `exp`, which is what FS-S6 measured. The note's wrong claim is still in `docs/plans/deferred_extent_note.md` §6, but the note is now marked superseded, so nothing depends on it. |
| F3 SHOULD-FIX, a wake perturbs T, so the object never re-sleeps | rejected | Below T_valid nothing is applied, so nothing perturbs T. `validity_floor.md` §1 states that a cooled object reaches the bitwise equilibrium, and `fire_model.md` is back to main's text. |
| F4 SHOULD-FIX, a limit on carried reactions | deferred (the remainder only) | The 2–3× multiplier per reaction came from deferral and D's digest, and it is gone. What remains was there before: `exp` scales with reactions, the node limit's basis was measured at 3 (`fire_solid.md` §1.3, FS-S6), and nothing caps the reactions a recipe carries (`MAX_ENTRIES` 256, and `_within_limits` checks nodes, segments and surface). It was the same on main. **Trigger:** 6.1, when it measures the solid step and the node limit. **Note:** no row in the tree records it today (a grep for "node-reaction", "reactions per recipe" or "carried reactions" finds only the round-1 reports). The author should give it a 6.1 checklist item or a known gap, or it is dropped. |
| F5 NIT, 11.5 MB counts D only | rejected | There is no D, D_m, w or m. |
| F6 NIT, int64 wrap in the s* search | rejected | There are no integer accumulators and no s* search. |

## New findings

### DF1 BLOCKER. validity_floor.md::§2 with §1: no real reaction can pass the bound with a floor that is actually cited

This is outside the Performance lens. I computed it and am raising it now, not leaving it to the Physics reader.

**Failure scenario.** §1 makes T_valid "the lowest temperature its kinetics are claimed for", cited and "not chosen".
§2 then requires Σ w^min(n,1)·k(T_valid)·1500 s ≤ 2.87×10⁻⁵. The two rules fight: because k is evaluated at the
floor, the higher (more honest) the cited floor, the larger k(T_valid) and the more the bound refuses. The known gap
says these fits come from data "far above room temperature", and O194 R5's own premise is that "for real data T_valid
sits above where the deferred band would run".

For `PMMA1` (A = 5.81×10⁵ s⁻¹ and E = 71.3 kJ/mol, from the known gap), as 3.5% of the sample (`floor.py`):

| T_valid | k (s⁻¹) | mass the floor leaves out over 1500 s | against 2.87×10⁻⁵ |
|---|---|---|---|
| 298.15 K | 1.87×10⁻⁷ | 9.8×10⁻⁶ | passes |
| 400 K | 2.84×10⁻⁴ | 1.5×10⁻² | 520× over |
| 500 K | 2.07×10⁻² | 1.09 (more than the whole component) | refused |

- At w = 0.035, the highest floor that passes is **309.7 K**.
- At w = 1 (a pure PMMA object), it is **276.2 K**, below the legal minimum of 298.15 K. A pure PMMA recipe is
  refused at every legal floor (chemistry v1 already had this through O190 R5's arithmetic).

So the catalogue either:
- refuses every recipe whose reactions cite the real lower limit of their data, or
- admits them only if the floors are written within about 10 K of ambient. That makes the floor a number chosen to
  pass the bound, not a citation, which is exactly what §1 says it is not.

The §4.6 FDS comparison is real: FDS runs the fit at every temperature. The design says what the floor leaves out is
bounded, and with honest floors that is false. A floor at 500 K would not leave out a negligible amount. It would
change ignition. The 6.1 build would hit this the first time a cited reaction is shipped.

**Fix.** Not mine to design. Two things need deciding:
- Whether §4.6's FDS runs should use the same floor (set FDS's kinetics to zero below T_valid, if FDS supports it;
  unverified), so the verification compares the same equations.
- Or whether the floor is bounded by verification and not by citation. That brings back O179's chosen cutoff.

**Verified:** the arithmetic, by running `floor.py`. **Not verified:** what floors real sources would cite. The
argument rests on the known gap's statement and on R5's premise.

## What I checked

- `git diff af7c00a..51f0861`, all 12 files. I also diffed `fire_solid.md` from main to 51f0861 to confirm that
  §4.2's `np.where` is main's wording and not new.
- `validity_floor.md` in full, O194 R5, the note's status, the two known gaps, and the roadmap rows.
- `src/simcore/core/chemistry.py::Reaction.rate_per_s` (scalar, zero below `t_cut_k`) and
  `src/simcore/core/fuel_catalogue.py` (`TRUNCATION_WINDOW_S` = 1500, `MAX_TRUNCATED_MASS` = 2.87×10⁻⁵,
  `_cuts_negligible` and `_truncated`, and c̄ at `lowest_cut_k` = T∞,max + δ, which is what the floor's text says).
- `fire_solid.md` §1.3's node-limit basis.
- Computed: the floor's admissible T_valid for `PMMA1` (`<scratchpad>/dx2/performance/floor.py`).
- Not run: no timing was repeated. The floor's run-time kernel is the one round 1 measured as "today" (5.1 ms at
  4.8×10⁵ × 3).
