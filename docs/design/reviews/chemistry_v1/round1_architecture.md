# Chemistry v1, round 1: Architecture

Reviewed `git diff origin/main...HEAD` (3d1f59f..6d2edec, 26 files) and the six commit messages in `<worktree>`, against
CLAUDE.md, `docs/architecture.md`, the roadmap, the brief `docs/plans/next_steps/chemistry_v1.md`, fire_solid §0, §1.2,
§4.2, §5.1, §6 and fire_model §2.3, §9.1, and O179's record. The root causes are addressed rather than patched: the
10⁻⁹ s⁻¹ floor is replaced by O179's cap-plus-bound rule, not left beside it; v0 is refused by version; the closure is
one module run as Chemistry's last rule; each new refusal has its own code, a gate row and a mutation-proved test.
Layering holds (both new modules are in both forbidden contracts and the gate registry; only `loaders`, `inputs` and
`data.py` import the chemistry types, as before). Contract ownership mostly holds: the closure rule is stated once in
fire_solid §5.1 and §9.1 links to it. **Counts: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

### A1 SHOULD-FIX. src/simcore/core/fuel_closure.py::COMPOSITION (with fuel_fields.py::ATOMIC_WEIGHTS, ::Element, fuel_closure.py::SURFACE_T_HALF_DIGIT_K): the composition concern is split across two modules, and the split was chosen to fit the line count

Commit 2ee92c7 says it outright: "The composition schema and its sum live in fuel_closure (chemistry.py stays at 476
lines)". CLAUDE.md's size rule says code at a limit "is split along a responsibility, never cut at the line count".
What landed:
- `fuel_fields` presents itself as "the field vocabulary both fuel files share", but `Element`, `ELEMENTS` and
  `ATOMIC_WEIGHTS` are read only by compositions, which only the chemistry file has. No recipe field reads an element
  (grep: the only users are `fuel_closure` and tests).
- `fuel_closure` presents itself as "fire_model §9.1's closure checks", but it also owns a format field of the chemistry
  file (`COMPOSITION`, the tagged formula/mass_fractions/solved schema) and a constructor rule (`fractions_sum`).
- `SURFACE_T_HALF_DIGIT_K` is a fire_solid §4.2/§4.6 bound. It lives in the closure module, and `fuel_catalogue`
  imports `fuel_closure` only to get it (`MAX_TRUNCATED_TEMPERATURE_K = SURFACE_T_HALF_DIGIT_K`), so the catalogue
  now depends on the Hess solve's module for one number.

Failure scenario: the next change to what a composition is (species molar masses for Phase 2's zones, or the materials
v1 file the brief's item 5 mentions taking compositions) has to edit both `fuel_fields` (the element vocabulary) and
`fuel_closure` (the schema and `elemental`), and a reader of `fuel_fields` can't tell which of its parts the recipe file
depends on. With `chemistry.py` at 476 and `fuel_catalogue.py` at 478 of 500 lines, the next addition will be placed by
the same pressure, and the modules' docstrings will drift further from what they hold.

Fix (unverified): put the composition concern in one module, for example `fuel_composition.py` holding `Element`,
`ELEMENTS`, `ATOMIC_WEIGHTS`, `COMPOSITION`, `fractions_sum` and `elemental`. Then `fuel_closure` holds only the two
balances, and `fuel_fields` holds only what both files read. Move `SURFACE_T_HALF_DIGIT_K` to a module both
`chemistry` and `fuel_catalogue` may import without reaching the solver (`fuel_fields`, or a small module for §4.2's
bounds next to `TRUNCATION_WINDOW_S` and `MAX_TRUNCATED_MASS`). Classify any new module in both import contracts and
the gate registry, as commit 2 did.

### A2 SHOULD-FIX. docs/design/decisions/ (missing record), fuel_catalogue.py::MAX_TRUNCATED_MASS, ::MAX_TRUNCATED_TEMPERATURE_K: owner rulings cited only in commit messages, and an unrecorded departure from O179 R2

Commit 42a0bc6 cites "owner ruling, 2026-12-16, relayed by the coordinating session and confirmed in this window" for
how ε is derived. It also cites an owner ruling for cutting fire_solid §0's "at 396ae10" table ("outside this brief").
No record under `docs/design/decisions/` carries either: grep finds no 2026-12-16 boundaries record and no "2.87" or
"1/50" in any decision. The brief's "Ids" section expected only D2's record. A ruling made later still has to be
recorded ("Disagree ... then do what the owner decides, and record the decision"; one record per id).

There is also a substantive gap. O179 R2 says the truncation is "weighted per reaction (mass fraction and |ΔH|),
against one tolerance ε". The code ships two bounds with two tolerances: Σw·k·t ≤ 2.87×10⁻⁵ of the mass, and
Σw·|ΔH|·k·t/c̄ ≤ 0.05 K. That is a reasonable reading, since |ΔH| needs a heat-to-temperature scale to share an ε with
mass. But it departs from the record's letter, and only fire_solid §4.2's prose and a commit message say so.

Failure scenario: 6.1 or 6.2, re-deriving t for the game's sleep cap, reads O179 (the record), finds "one tolerance ε",
and rebuilds a single weighted bound. That drops the 0.05 K temperature bound, or questions §4.2 against its own
decision. The commit-message rulings are also lost to the records index the next sessions search.

Fix (unverified): add one decision record (the next free id, checked against main and the open branches, per
`rules.md`, "Records") holding the owner's 2026-12-16 rulings: ε derived from §4.6's half digit (mass, 1/50 of 2.5%
at 5.74% lost), the second, temperature-form bound at 0.05 K, and the §0 cut. Cite it from fire_solid §4.2 in place
of the bare "(O179)". If the ruling was only on ε, say that the two-bound split is the author's reading and ask the
owner.

### A3 NIT. fire_solid.md §5.1 (FuelCatalogue bullet) vs fuel_catalogue.py::_melts_retained: "a skeleton component that melts is refused" is a contract no design states

fire_model §2.3 states the cap only for loadings ("cap = void fraction × ρ_L, joint across all loadings"). fire_solid
§5.1's bullet says only "retention caps". `_melts_retained` adds a second authoring rule: no skeleton component may
have a melt at all. Content authors, 6.0b's fuel objects and the creator-content work depend on that rule. Failure
scenario: an author writes a candle-like recipe whose skeleton is wax, reads §5.1, and finds no stated reason for the
`retention_cap` refusal; or a later session reads "retention caps" as loadings only and removes the skeleton branch
as unspecified. Fix (unverified): in place, without growth, change §5.1's "retention caps" to "retention caps (a
melting skeleton, or loadings past the void once melted; fire_model §2.3)".

### A4 NIT. fire_solid.md §4.2 and §5.1 "Closure"; data/materials/chemistry.yaml cutoff provenance: two different c̄, and a provenance that isn't true yet

- §4.2 defines c̄ as "the least c at T∞,max + δ". The code (`_cuts_negligible`) takes it over the components the
  object can reach (w > 0), per recipe. §5.1's Closure bullet uses "any component's least c" over the whole file
  (`_balances_close`). Those are two different minima stated in nearly the same words. A reader of §4.2 alone can't
  tell which one the bound uses. Fix (unverified): in §4.2, write "the least c, at T∞,max + δ, of any component the
  object can hold".
- `ambient_cap_c`'s provenance reads "the warmest a scene may have". Until 6.0b's scene refusal lands (O179's "Who
  builds it"; 6.0b brief line 52), `scene.py` admits `ambient_c` up to `MAX_AMBIENT_C = 3000.0`, so the cited claim is
  false on main after this merge. No shipped reaction reads it yet (the shipped chemistry is empty), so nothing
  breaks today. Fix (unverified): "the scene's default ambient_c; scenes warmer than it are refused from 6.0b (O179
  R1)".

### A5 NIT. docs/roadmap.md (row 6, the Chem v1 next-steps row), docs/plans/checklists.md ("Step 6"): state not updated

The brief allows edits to `docs/plans/checklists.md` ("Step 6", as state) and to the roadmap's rows for this step.
Neither file is in the diff. Checklists line 413 still reads "Open, before 6.1: chemistry v1 (transitions, ...)", and
roadmap row 6 and its next-steps row still list chemistry v1 as future work. Failure scenario: once this merges, 6.1's
session reads checklists "Step 6" as chemistry v1 still open, and the entry check against "after 6.0b and chemistry v1"
can't be read from the state files. Fix (unverified): mark the row done when the PR is ready (the PR number is known
then), as other steps do, and list what it leaves open: the scene refusal (6.0b), the sleep-cap window (6.2), and the
validation Known gap's trigger (6.1).

### A6 NIT. fuel_catalogue.py (478 lines) and chemistry.py (476 lines): one addition from the limit, with no split line named

`fuel_catalogue` now holds the recipe format, the cross-table checks, §1.2's node sizing (`first_node_m`, which the
docstring says "the solid sizes its nodes from") and §4.2's reachability graph (`largest_fractions`, `_fed_first`).
Each is defensible as "judging a recipe", and `first_node_m` correctly gives 6.1 the very function the catalogue judged
with. But 6.1 is the next caller, and its needs (node layout, padding) will land in this module unless a responsibility
line is named first. Failure scenario: 6.1 adds about 25 lines and has to split under pressure, which repeats A1.
Fix (unverified): split now, or say in the docstring which split comes next (for example, §1.2's node rule and §4.2's
truncation bound into a module for the solid's bounds, which `FuelCatalogue` calls).

Related, outside the hunks' code: the brief's exit test runs `pytest -q tests/test_chemistry.py` for "items 1 to 4, at
least one test each". Item 4 (node count) has no test in `tests/test_chemistry.py`: they are in
`tests/test_fuel_catalogue.py`, as is item 1's cap and mass-bound test (item 1's temperature bound is in
test_chemistry.py). The tests sit with their module, which is reasonable, but the PR body has to name them, or the
exit test's letter is unmet.

## What I checked

- The brief's scope, items 1 to 7, against the diff. Item 1: §4.2 is rewritten in place, the §6 rows are restated,
  the cooled-profile test is `test_a_cooled_profile_reacts_not_at_all...`, the validation line is a Known gap with
  PMMA1's numbers, and the scene refusal is correctly left to 6.0b (its brief carries it; 6.0b hasn't merged).
  Items 2, 3, 4 and 7 are covered. Item 5's N3/N4 are not touched, which fits "if they touch chemistry". Item 6: the
  shipped data is still empty.
- Files outside "Files you may touch": `fuel_fields.py` and `fuel_closure.py` (new modules, justified by the split),
  `pyproject.toml` (contract classification only), `tests/_imports.py` (allowlist), fire_solid §0 and §1.2 (an owner
  ruling is cited for §0, with no record: A2; §1.2 is needed for item 4) and `docs/known_gaps.md` (generated).
- Import-linter: both new core modules are forbidden to adapters/protocol/host and to SEM. The importers of chemistry
  and the catalogue are unchanged. The new external names (`math.exp`, numpy SVD and friends) are in `_NAMES_CORE`.
- One owner per contract: the §9.1 list links to §5.1 for the heat and conditioning rule. §1.2 states the node rule
  once, and §5.1 points to it. §4.2 states the truncation bounds once; the 0.05 K figure is cited, not restated, in
  §5.1. Word counts by `wc -w`: fire_solid 5,957 → 5,931 and fire_model 5,426 → 5,417, so neither grew. The
  commits' numbers come from another counter and differ, but the direction holds.
- Tolerances: `ATOM_TOLERANCE` (3 × the sum tolerance, with its derivation), `MAX_TRUNCATED_MASS` and the 0.05 K figure
  (half the last digit of §4.6's quoted spreads), the Hess tolerance (0.05 K × least c), the conditioning bound
  (κ·1e-12·max|ΔH|) and `AUTHORED_RELATIVE_ERROR` (unchanged). Each is derived from a named source's error, not a round
  number. The SVD rank cutoff reuses the 1e-12 yield exactness, which is consistent with the conditioning argument.
- Band-aids: there are no TEMPORARY markers, swallows or loosened bars. The `LinAlgError` catch re-raises as
  `Refused`. v0 is refused by version, not migrated, with a test.
- Refusal codes are appended at the end of the enum and registered in `CLASSES` and `docs/generated/refusals.md`.
