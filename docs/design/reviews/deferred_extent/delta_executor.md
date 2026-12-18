# Delta round, Executor (E): the fold af7c00a..51f0861 (`validity_floor.md`, O194 R5 and linked edits)

**Summary:** new findings: 1 BLOCKER, 1 SHOULD-FIX, 3 NIT. Round 1's ten: 1 fixed, 2 open, 7 rejected (superseded
design). Most of the fold's factual claims about the code hold:
- `Reaction.rate_per_s` returns 0.0 below `t_cut_k` (chemistry.py L219–224). `_cuts_negligible` and `_truncated`
  compute Σ w^min(n,1)·k(T_cut)·t against `MAX_TRUNCATED_MASS` = 5×10⁻⁴ × 0.0574 = 2.87×10⁻⁵, and Σ|ΔH|/c̄ against
  `SURFACE_T_HALF_DIGIT_K` = 0.05 K. c̄ is taken at `lowest_cut_k` = T∞,max + δ, the window is
  `TRUNCATION_WINDOW_S` = 1,500, and both refuse `cutoff_truncates`.
- "k only grows with T" holds: the schema gives E ≥ 0 and A > 0, so k is non-decreasing, and the drop is ≤ k(T_valid)·t.
- `PMMA1`: 1.148×10⁻⁷ s⁻¹ at 20 °C, 97.3% a year.
- The commit's word counts are right: `validity_floor.md` 774, `fire_solid.md` 5,941 of main's 5,956. `fire_model.md`
  is byte-identical to origin/main.
- No live link to the deleted `deferred_extent.md` remains, apart from O194 R4's dated citation.

The fold's one real problem is that the design's own premise and its own bound can't both be met for its own
verification set.

Computations: `<scratchpad>/dx2/executor/floor.py`, run with the worktree venv.

## Round-1 status (read from the tree at 51f0861)

| Finding | Status | Reason |
|---|---|---|
| E1 BLOCKER, the regimes overlap | fixed | One temperature per reaction (§1): zero below T_valid, stepped at or above. Sleep entry is again `fire_model.md` §8.2's bitwise equilibrium, reached below every floor. |
| E2 SHOULD-FIX, "five orders" and quantum loss | rejected | Superseded: there are no quanta and no accumulator. |
| E3 SHOULD-FIX, per-reaction mass term, chains | rejected | Superseded: the wake threshold is gone. The floor's mass bound is the code's Σ over reactions with w from `Feeds.largest`, which already sums shared reactants and reads chain-fed shares. |
| E4 SHOULD-FIX, ε_m re-scaled per component | rejected | Superseded: §2 keeps O190 R2's per-object scale, which is the scale it was derived at. |
| E5 SHOULD-FIX, \|ΔH_r\| is not the heat at T | **open** | It still applies. §2's heat bound uses Σ\|ΔH\|, which is `abs(heat_of_reaction_j_kg)` at `heat_reference_k`. The heat the floor leaves out is ΔH at temperatures below T_valid, which O190 R4's Kirchhoff closure makes differ: 1.28–1.29× on the `pyrolysis_like` fixture. Fix as before (unverified): take the largest \|ΔH(T)\| over [T∞,max+δ, T_valid]. |
| E6 SHOULD-FIX, tests that can't fail | rejected | Superseded: the sleep, ledger and threshold tests are gone. New §5 issues are in DE3 below. |
| E7 NIT, §4.2's frozen-T update is in ρ without ρ_s0^(1−n), and n = 1 is singular | **open** | §4.2's update text is unchanged by the fold. It now predates the floor and is the only update. |
| E8 NIT, "three reactions" | rejected | Superseded: the Budget section is gone. |
| E9 NIT, m's int64 conversion | rejected | Superseded: no integer extent. |
| E10 NIT, retire list, stale text, gaps, commit | fixed, except one deferred item | §4 names `rate_per_s` and the rename. The note is marked superseded. Both gaps' `closes_at` are rewritten. `fire_model.md` is reset to main, which restores "derives Arrhenius A and E". Deferred: the stale comments in `fuel_fields.py` L33–35 and `fuel_catalogue.py`'s docstring are code, so the floor's build is the trigger. |

## New findings

### DE1 BLOCKER. validity_floor.md::§1 and §2: a cited floor for the design's own verification set is refused by its own bound

§1 says the floor is "where the authors' data stop being evidence, so it is cited, not chosen", and that `PMMA1`'s
fit comes "from data hundreds of kelvin hotter". O194 R5's premise is the same: "for real data T_valid sits above
where the deferred band would run". §2 then holds Σ w^min(n,1)·k(T_valid)·t ≤ 2.87×10⁻⁵ of the object.

With MaCFP's `pmma_25R1.fds` values (PMMA1: A 5.81×10⁵, E 71,300, n 1, w 0.035; PMMA2: A 4.05×10¹¹, E 168,000,
w 0.955):
- `PMMA1` alone passes only if T_valid ≤ 309.67 K (36.5 °C). With both reactions at one floor, the limit is the same
  309.67 K, because PMMA2's term is 10⁻¹¹ there.
- At 350 K PMMA1 drops 6.98×10⁻⁴, 24× the bound. At 400 K it drops 1.49×10⁻², 520×. At 500 K the linear bound
  exceeds the whole component.
- PMMA2 alone passes only up to 454.5 K.

**Failure scenario:**
1. 6.1's build authors the NIST PMMA set with each floor cited where the kinetics' data begin, as §1 requires. Those
   data start hundreds of kelvin above 310 K, by the design's own statement.
2. `FuelCatalogue` refuses the recipe `cutoff_truncates`, so §4.6's FDS verification set can't load and 6.1 can't
   be verified.

The only way to load the set is a floor at or below 309.7 K. That floor would need a provenance tag of `engineering`,
which §1's provenance list allows. Such a floor is chosen, not cited, and it puts back exactly what O194 R4 ruled
against: the fitted law extrapolated hundreds of kelvin below its data, between 298.15 K and the data range. At
30 °C `PMMA1` loses 2.6% of the component a day.

The design states neither outcome. The known gap `fire-s-cutoff-...-kinetics` says the opposite ("passes both bounds
at a 298.15 K cutoff"), which holds only for an uncited floor.

The round-1 consensus said the floor "can drop pyrolysis FDS verification grades". The fold bounds the drop, but the
bound turns that into refusing the set outright, so the contradiction remains. This is a contract question for the
owner, not a mechanism.

**Fix (unverified):** the design has to say which of the two gives way for real data:
- the citation rule: floors may be `engineering` at T∞,max + δ, and the gap stays open as validation; or
- the bound: the FDS comparison runs FDS with the same floor, so the two models agree below it; or
- something else.

Then add a §5 test with the `PMMA1` numbers that pins the chosen outcome.

### DE2 SHOULD-FIX. validity_floor.md::§3, known gap `cutoff-heat-bound-is-per-kilogram-of-the-object`: closing the gap answers validation, not the verification distance

The new `closes_at` says the gap closes on the build, "below a cited validity floor the model claims no reaction".
That retires the world-error reading. But §2 itself re-frames the bound as the distance to FDS over a graded run, and
that distance is still computed per kilogram of the object. §4.6 grades surface temperature, which is local to a
node. A graded run that includes extinction, with a depleted surface node cooling below its floor while FDS keeps
reacting there, puts the left-out heat on less mass than the bound assumes. That is the gap's original mechanism,
now on the verification side.

**Failure scenario:** a 1,500 s cone case with burn-out and decay (§4.6's longest window). The bound passes, while
the FDS-versus-model surface-T difference in the depleted node exceeds 0.05 K.

**Fix (unverified):** keep the gap open with the verification wording, or show that no graded window includes a
depleted node below its floor.

### DE3 NIT. validity_floor.md::§5: the refusal test reads "refused, at the bound and one quantum past it"

The code refuses only `> MAX_TRUNCATED_*`, so a recipe exactly at the bound is admitted. Read literally, the test
expects a refusal there. The test as written then fails against correct code, or it gets "fixed" to `>=` and
changes the contract.

**Fix (verified by reading `_truncated`):** "admitted at the bound, refused one quantum past it". Also make the rate
test probe `nextafter(T_valid, 0)` and T_valid exactly, so a `<=` slip turns it red.

### DE4 NIT. validity_floor.md::§4 "Code": the rename has more call sites than it names

These also carry the cutoff's name: `Refused(..., field="t_cut_k")` in `_truncated` (twice), and the range check at
chemistry.py L398–404. Also `Cutoff.lowest_cut_k`, which `first_node_m` and `_cuts_negligible` read; that one may stay,
since it is the ambient cap, but say so. Also `_V0_REFUSED`'s text, and v1's refusal reason that v2 needs.

None of this is wrong. The list just isn't complete, and a field name in a refusal is wire-visible
(`generated/refusals.md`).

### DE5 NIT. fire_solid.md::§4.2: "(`np.where`, never a gather)"

This adds a mechanism line to a contract section. Nothing else depends on it, so it belongs to 6.1's checklist
(CLAUDE.md, "A design document holds the contract"). The fold added it while cutting words elsewhere.

## What I checked

- **Diff:** the full fold, `git diff af7c00a..51f0861`, and its commit message, claim by claim.
- **Code:**
  - `chemistry.py`: the REACTION ranges (E ≥ 0, A > 0, n ∈ [0, 10]), `rate_per_s`, the cutoff check, `_V0_REFUSED`.
  - `fuel_catalogue.py`: the constants, `_cuts_negligible`, `_truncated`, `first_node_m`.
  - The shipped `chemistry.yaml` (empty, v1).
  - `inputs.py`, which pins the chemistry entry in the header.
- **Data:** `PMMA1`/`PMMA2`'s A, E and mass fractions from `_tools/macfp_pmma/pmma_25R1.fds`.
- **Recomputed:**
  - every floor threshold above;
  - k at 20 °C;
  - the word counts, with `wc -w`;
  - `fire_model.md` against origin/main, with no diff;
  - the remaining `deferred_extent.md` references.
- **Not checked:** the dates of the Aalto set and of the PMMA TGA data ranges. "Hundreds of kelvin hotter" is the
  design's own claim, and DE1 rests on it.
