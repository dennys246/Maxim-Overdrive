# Chemistry v1, delta round 1: Architecture

Reviewed the fold only, `git diff 8f0f176..b5b1a64` (31afc91, 75e598b, 4c0e158, b5b1a64), in `<worktree>`, against
the charter, CLAUDE.md, my round-1 report, the README's fold account, O190 and `records_layout.md` §4.

**Summary.** The split is along responsibilities this time: composition, thermal properties and the feed graph each
have their own module. Each sits in the core, is in both forbidden contracts and has its gate rows. The catalogue no
longer imports the solver. The Kirchhoff contract is stated once (fire_solid §5.1), matches the code, and the document
is 5,956 words against main's 5,957. Amending O190 R5 in place is allowed, because the record is not on main and
`records_layout` §4 compares with the base. It is also honest, because R5 states the reversal and why. But the
record's **title** still says "the heat bound is per residue", and the generated decisions index and the README's
summary carry that too. Once this merges, the record is frozen with a title that contradicts its own R5.
**Counts: round 1: 4 fixed, 1 fixed in part / deferred, 1 open. New: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.**

## Status of round-1 findings (reviewer-set)

| Id | Sev | Status | From the tree |
|---|---|---|---|
| A1 | SHOULD-FIX | **fixed** | `fuel_composition` holds `COMPOSITION`, `ATOMIC_WEIGHTS`, `fractions_sum`, `elemental` and `Composition`. `fuel_closure` holds only `Move` and the two balances. `SURFACE_T_HALF_DIGIT_K`, `AUTHORED_RELATIVE_ERROR` and `KELVIN` are in `fuel_fields`. `fuel_catalogue` imports `fuel_feeds` and `fuel_fields`, not `fuel_closure`. Leftover: `Element` and `ELEMENTS` stay in `fuel_fields`, and that module's docstring has drifted (DA3). |
| A2 | SHOULD-FIX | **fixed** | O190 R1–R3 record the ε derivation, the two bounds and the §0 cut. §4.2 cites "O190 R2, R5", and the derivation of 2.87×10⁻⁵ is kept at `fuel_catalogue.py::MAX_TRUNCATED_MASS`. |
| A3 | NIT | **fixed** | §5.1 now reads "retention caps (a skeleton that can become liquid; loadings as their least dense liquid)", which matches `_melts_retained` and `_liquid_density`. |
| A4 | NIT | **fixed in part; the rest deferred** | Part 1 is fixed: §4.2's c̄ is "its least c" (the object's, matching `_truncated`'s `w > 0` minimum), and §5.1's is "the least c any component has", matching `_balances_close`. Part 2 is deferred by me. Reason: the provenance string in `data/materials/chemistry.yaml` still says "the warmest a scene may have", which is false until 6.0b. Changing it moves the data digest that the replay goldens record (for example `tests/fixtures/replay/v0/alley.log` names chemistry), and §4.2 now says plainly "6.0b refuses a warmer scene". Trigger: 6.0b's scene refusal lands, which makes the string true. If 6.0b slips past this PR's merge, fix the string then. |
| A5 | NIT | **fixed (checklists); roadmap deferred** | `checklists.md` "Step 6" records chemistry v1 as built, with its review. The roadmap rows are not in the diff, and the author says they move at merge. Trigger: the PR is marked ready, when its number is known. The checklist does not list what the step leaves open (the 6.0b scene refusal, 6.2's sleep cap, the gaps' triggers). The known gaps and the 6.0b brief carry those, so I accept that. |
| A6 | NIT | **open** | `fuel_feeds` took the feed graph, but `fuel_catalogue.py` is back to 479 of 500 lines (476 at 31afc91, then `_Cut`, `_truncated`, `_liquid_density` and `DEPTH` were added). The docstring names no next split, and §1.2's node rule (`first_node_m`, `node_reach_m`, `DEPTH`) still lives here with 6.1 as its next caller. The failure scenario from round 1 still holds. It is a NIT, so the author may defer it with trigger 6.1, but the README's "A1/A6 (the module split)" overstates A6. |

## New findings

### DA1 SHOULD-FIX. docs/design/decisions/boundaries/O190-chemistry-v1-review-rulings.md::title (also docs/generated/decisions_index.md row O190 and docs/design/reviews/chemistry_v1/README.md line 32): the record's title still states the reversed ruling

The title reads "…heats close with Kirchhoff, the heat bound is per residue (owner, 2026-12-16 and 2026-12-17)".
R5 in the same record, amended in b5b1a64, says the bound "stays per kilogram of the object" and that per residue was
"Reversed the same day". The generated index shows the title verbatim, and so does `boundaries.md`'s log through the
first line. The README's round-1 summary also still says "P3's bound is per residue", while its fold account (line 46)
says per object.

The amendment itself is allowed and honest. `records_layout.md` §4 says "a decision file never changes", but it judges
that "compared with the base", and O190 is not on main. `lint_records` checks against the base, and R5 records the
first ruling, the false claim behind it and the reversal. The problem is that the amendment stopped at the body.

Failure scenario: after merge the file can never change (§4). A later session searching `decisions_index.md` (the
records rules make it the place to search) reads "per residue", which is the rule the owner rejected. It then either
rebuilds the per-remainder bound, which refuses MaCFP's `PMMA1` at every legal cutoff according to the gap's own
numbers, or decides that `_truncated` contradicts its decision. The correction can then only come from a new record
that `corrects` O190. That is a permanent extra record for a fix that costs one line now.

Fix (unverified): before merge, retitle O190 (for example "…heats close with Kirchhoff, the heat bound is per kilogram
of the object, reversed from per residue (owner, …)"), regenerate with `scripts/records.py index`, and fix README line
32. Commit 75e598b's subject keeps the old wording, but commits are history, so that is acceptable.

### DA2 NIT. docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md (body): the gap restates §4.2's bound in its pre-P2 form

The body writes the bound as "Σ w·k(T_cut)·t·|ΔH| over c̄". §4.2, the one owner, and `fuel_catalogue.py::_truncated`
use w^min(n,1) since P2. This is a second statement of the contract, and it is already stale in the same commit.
Failure scenario: 6.1's session, closing this gap with its §4.6 runs, compares FDS against the gap's formula and
gets the wrong value for n < 1. Fix (unverified): cite "fire_solid §4.2's heat bound" instead of restating it, and
keep the gap's numbers.

### DA3 NIT. src/simcore/core/fuel_fields.py (module docstring, ::Element, ::ELEMENTS, ::SURFACE_T_HALF_DIGIT_K): the docstring no longer says what the module holds

The docstring says this is "the field vocabulary fire's data files share… it holds no table of its own". It now also
holds §4.6's tolerance (`SURFACE_T_HALF_DIGIT_K`), the authored-precision constant and `KELVIN`, which recipes don't
read. It also holds the element vocabulary (`Element`, the 118-symbol `ELEMENTS`), which only `fuel_composition`
reads. `Element` probably stays here because `Amounts.key` is typed `Text | Element`. That is a reason worth stating,
not a split by responsibility. Failure scenario: as in A1, the next change to what an element is (molar masses for
zones) has to edit `fuel_fields` and `fuel_composition`, and a reader can't tell from the docstring which parts the
recipe file depends on. Fix (unverified): state the two extra roles in the docstring (the shared tolerances §4.2 and
the Hess solve read; the element converter `Amounts` keys on), or move `Element` and `ELEMENTS` to `fuel_composition`
and give `Amounts.key` a converter protocol.

### DA4 NIT. src/simcore/core/fuel_catalogue.py::FuelCatalogue.feeds: a cached property on the catalogue is read only inside its own validation

`feeds` is a `cached_property` read only by `_melts_retained` and `_cuts_negligible` during construction. It
therefore becomes public API of `FuelCatalogue`, which 6.1 takes from `WorldInputs` (checklists, A2 residual from 6c),
with the "no input" gate row it needed. That is defensible, because 6.1 may want the graph. But nothing on the
shipped path reads it after construction, and the class's public surface grows without a named reader. Fix
(unverified): leave it if 6.1 is meant to read it, and say so in the docstring. Otherwise build `Feeds.of` once in
the constructor's rule sequence and pass it to the two rules.

## What I checked

- **The split.** One job per module: `fuel_composition` (the field and its conversion), `fuel_thermal` (RAMP rows,
  `thermal_property`, quantity bounds, exact `integral`), `fuel_feeds` (pools, sources, Kahn order, reach, built once),
  `fuel_fields` (shared converters and tolerances; see DA3). Import direction: `fuel_feeds → chemistry →
  fuel_closure/fuel_composition/fuel_thermal → fuel_fields`, with no cycle and nothing above core. `pyproject.toml`
  adds all three new modules to both forbidden contracts (adapters/protocol/host, and SEM). `gate_rows.py` has
  `GATE_MODULES` and rows for every moved or new public name. `largest_fractions` is gone and `FuelCatalogue.feeds` is
  added. `tests/_imports.py` adds `numpy.linalg.norm` and `numpy.sum` to `_NAMES_CORE`, as the fold uses them.
  `schema.Field`'s docstring was redirected to `fuel_fields.PROVENANCE`. Lines: chemistry 476 → 423, catalogue 478
  → 479 (A6).
- **Kirchhoff contract.** Stated once, in fire_solid §5.1 (the move's temperature, h(T) carrying ∫c dT, species carry
  c, tolerance, the m-move cycle, κ·10⁻¹²·‖ΔH‖₂ only with a cycle). It matches `heats_close` (`_carried`, the
  `rank < moves` gate, `np.linalg.norm`) and `_balances_close` (least c over components at `lowest_cut_k` = T∞,max +
  δ). No other design restates it: fire_model §9.1 lists the refusal only, and O190 R4 records the ruling. The heading
  says "derived": "a cycle needs one `derived`" is an authoring consequence, not a code check, and it is phrased as one.
  `wc -w`: 5,956 on the branch against 5,957 on `origin/main` (local ref, not fetched), so it did not grow. Scope:
  `heat_reference_k` and species' `specific_heat` go beyond the brief, but O190 R4 rules them into v1.
- **§4.2.** Σw^min(n,1)·k·t ≤ 2.87×10⁻⁵, the heat over c̄ ≤ 0.05 K per kilogram of the object, citing O190 R2 and R5.
  This matches `_truncated`. The cut derivation is kept at `MAX_TRUNCATED_MASS`.
- **O190.** The id is unused on `origin/main` and on any local branch or remote ref I could grep. The amendment is
  allowed against the base (§4, `lint_records.py` "a decision never changes" against the base). The body is honest;
  the title is not (DA1).
- **Known gaps.** All three have a kind, a gate ("none", with its reason), a `closes_at` trigger and numbers. Load
  time: 0.16 s per worst-case recipe, 2.6 s chemistry, about 37 minutes at the 16 MiB budget, closes at step 8 (O190
  R6). Machine dependence: margins to its bounds, with its trigger. Per object: the fixture's 0.024 K against 0.06 K,
  PMMA1's 0.008 K against 0.23 K, closes at 6.1 (stale formula, DA2). I did not re-run any of these numbers.
- **Band-aids.** No TEMPORARY markers, swallows or loosened bars in the diff. The `LinAlgError` handler still
  re-raises as `Refused`. The conditioning check now running only with a cycle is a root-cause argument (P4), not a
  route around the check.
