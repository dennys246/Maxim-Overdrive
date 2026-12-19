# Step 6.1: the 1D solid, verified and graded (`phase1/solid`)

`fire_solid.md`'s third piece: the 1D solid per part, verified against FDS and graded against cone data (R0 PMMA, R1
pine), §4 and §6. **Start when 6.0b, chemistry v1 and the validity floor's build have merged, and the owner's ruling on
`world_model.md`'s round-1 BLOCKERs is recorded (O203; "world_model before 6.1", owner)** (§0: "6.1 follows 6.0b";
chemistry v1, O125, holds the transitions, RAMPs and thermal properties the solid reads; the floor, `validity_floor.md`,
O197, is §4.2's lower limit). If any hasn't, stop and tell the owner. S1 runs beside you (O156
(6)); step 7 may too. 6.1b follows you. Follow [`rules.md`](rules.md).

**Your one job:** each fuel part's solid conducts, absorbs, reacts, regresses, flashes and goes out as §4 writes it,
our numerics agree with FDS within a tolerance set from FDS's own spread before our solver runs, and the cone
grading is reported honestly, held out.

## Scope

1. **Conduction and absorption** (§4.1): backward Euler in delta form, a hand-written Thomas solve, in-depth
   absorption as FDS's Technical Reference Guide defines it, back faces per dataset.
2. **Kinetics** (§4.2) below and above each reaction's cited floor (`validity_floor.md` §1), with the frozen-T update in
   §4.2's log1p form, exact for any n and tested at n = 1 and 1 ± 10⁻¹² (the power form divides by zero at n = 1), 0
   where ρ = 0 or x ≤ −1, masked before log1p as §4.2 states (a clamp at −1 raises), tested two steps past depletion at
   n = 0 and 0.5. **Two reactions on one reactant** (deferred here, Determinism NF-3): state the composition rule
   (independent of reaction order, never removing more than ρ) and test it, or have the loader refuse such a set until
   it's stated.
3. **Regression and the step** (§4.3): once per 0.5 s physics step, independent of dx.
4. **Ignition, flame flux and extinction in a cone** (§4.4), with the loader refusing m''_ext ≥ m''_flash and the
   exposing test proven by setting m''_ext above m''_flash. q''_fl is absorbed in depth with the heater's κ (O220).
   **Two gates** (P-B3, deferred here from delta 1): §6's flame-path row, inert, against the Beer–Lambert closed form
   superposed and shifted, red with the flux put at the surface; and the **energy check**, inert, re-radiation off (ε =
   0) and the back face insulated (Executor 3: else re-radiation and the reaction's sink hide the defect), a constant h
   before the flash, after which the stored-energy gain equals the absorbed input, red with convection left on while
   flaming (Physics measured 1.000000 against 0.880 with that defect planted; the flame-path row alone can't see it,
   since losses off make h zero). Both bars derived before measurement (item 7).
5. **Verification** (§4.6): FDS 6.11.1 on MaCFP's gasification inputs, in the configuration we implement; the
   tolerance written before our solver's first run, from FDS's spread. FDS's outputs committed as fixtures are listed
   with source and licence first (B8). Each set runs with its cited floor, and every graded feature stays within
   tolerance (`validity_floor.md` §2, O197 R6). Ask the owner where the reference install is; never write inside
   `.worktrees/_tools` (`rules.md`).
6. **Validation and the fit** (§4.5): the pre-registered fitter (objective, bounds, seeds) committed before it runs;
   held-out grading for R0 and R1; a miss ships as a Known gap with its numbers (CLAUDE.md's three kinds of bar), and
   nothing is tuned to pass.
7. **§6's tests that belong to 6.1** (the closed forms, equilibrium, the floor and positivity with a zero-rate node
   keeping its densities bit for bit for n = 0.5 and 1.5 (`validity_floor.md` §1, §5), dt halving, nodes halved, flash
   at two steps, the non-uniform heater (EX-B4, P-B2, deferred here from delta 1: a gate. Its gradient along the strips'
   length makes indexing and area transfer turn it red. Centre sampling differs from the exact average by the profile's
   curvature times ℓ²/12, 0.04% for a 0.3 m quadratic, so choose a profile with structure at the segment's scale whose
   centre error, computed before the run, exceeds the bar, or drop centre sampling from the row and test each segment's
   average against ∫q over it directly. Include a remainder segment and an index permutation. The bar comes from segment
   quantisation, about ℓ·|dt_ig/dx| at each quantile, NF-D3), the coupling frequency, the rebuild digest equal to the
   running digest through a mid-run `imagine` and a burnout, and the mass property under mass loss (FS-S10; 6.0b's
   versions ran with no solid), the work counters, offset and subset at 1 and N threads), each with the failure §6
   names. §6's bars that predate the 2026-11-21 rule (within 1 K, > 10%, max(0.5 s, 3%), max(1 s, 5%), and §4.5's
   1.1·m''_ext margin), and the nodes-halved, heater, flame-path and energy-check bars §6 leaves unset, are derived
   before measurement from the scheme's error at the spacing, never wider than today's number without the owner's
   ruling; one left underived goes on B30 in your commit.
8. **The convergence study** (CLAUDE.md's verification rule; `tests/test_heat.py`'s pattern), only against references
   exact in the continuum limit of the discretised equations: the thick-slab t_ig and §6's erfc profile at 60 s, with
   the slab deep enough that its back face stays at T₀ within the window, and for a finite slab the constant-flux
   finite-slab series (Carslaw and Jaeger), never the lumped form. Through `simcore.verify`, node spacing refined at a
   dt fine enough that time error is a tenth of the spatial error or less, and dt refined (0.5, 0.25, 0.125 s) at the
   finest node spacing; the observed order in each (1 in time for backward Euler; in space, the order the node scheme
   claims) and the error at the shipped spacing and step gated, each bar derived before the measurement. §6's lumped
   thin-slab t_ig is a model check, not a convergence reference: its bar is derived from the surface's lead over the
   mean, q″L/(3k), at the test's L and k (refinement converges to the conducting slab, not to the lumped answer).
9. **The cross-grid test** (CLAUDE.md; `world_model.md` §3): a slab on concrete under a heater at 0.2, 0.1 and 0.05 m,
   flash and out classes agreeing, each beat time within a band derived from e_dt and the contact bound
   (`torch_pilot.md` §9.2's rule, one step early), the heater's flux held off the critical flux by the measured band,
   and the run's cap past the latest `t_out` by §9.2's margin, so "out" can't flip on the cap.
10. **6c's Architecture A2 residual:** 6.1, the catalogue's first reader, takes `FuelCatalogue` from `WorldInputs`
   rather than judging it again.
11. **6.1 runs awake** (D1-S2): no sleeping objects; whether quiescence later allows sleep is 6.2's.

**Not yours:** the torch's pilot (6.1b, `torch_pilot.md`); flames as objects, radiation between objects, crib physics
(`fire_solid.md` §7's owners); the `ignite` red gates (6.1b).

## Files you may touch

`src/simcore/core/` (a new `solid.py` law, and `fuel.py`, `coupling.py`, `physics.py`, `fields.py`, `work.py`,
`inputs.py`, `fuel_catalogue.py`, `chemistry.py`, `refusals.py`), `src/simcore/adapters/loaders.py` (item 4's refusal is
a gate: its code in `refusals.py` and `docs/generated/refusals.md`, a gate row), `scripts/lint_gates.py`,
`scripts/gate_rows.py`, `data/materials/`, `pyproject.toml` (the laws-independent contract), `tests/`, `tests/fire/`
(the cone harness), `tests/fixtures/fire/`, `tests/fixtures/replay/` (a re-record if a golden scene holds fuel),
`docs/generated/` (`fields.md`, `refusals.md`), `docs/known_gaps/` (graded misses), `docs/standards_backlog/` (B30's
row), `docs/design/fire_solid.md` §4 and §6 (in place, measured numbers only where it says "measured at 6.1"),
`docs/plans/checklists.md` ("Step 6", as state), `docs/roadmap.md` (the step 6 row and this step's), and
`docs/design/reviews/solid/`.

## Review

Executor, Architecture, Physics and resolution, Determinism and replay, Performance (§6's counters and B5). One round,
one delta, then stop ([`rules.md`](rules.md)). The fitter's pre-registration is read by the Physics reviewer before it
runs, as a design review.

## Ids

For each id you need, mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
test -f src/simcore/core/solid.py
grep -rqn 'solid' pyproject.toml                                   # the law is in the laws-independent contract
.venv/bin/pytest -q tests/test_laws.py tests/test_cross_tier.py tests/test_replay.py
test -f tests/test_solid.py; git cat-file -e origin/main:tests/test_solid.py 2>/dev/null && exit 1   # new with this step
MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest -q tests/test_solid.py tests/fire/   # items 7 to 9 among them, by name in the PR
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The FDS tolerance's commit precedes the first solver result's commit (show both shas in the PR). Then
`prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
