# Delta round 1: Wire integrity (W)

**Under review:** the fold `git diff af7c00a..51f0861` (validity floor in place of deferred extent, O194 R5).

## Summary

Round 1's 16 findings: **5 fixed, 11 rejected, 0 open, 0 deferred**. Most of the rejected ones were about deferred
extent's state (digest, save, world limit, budget, writers), and none of that state exists in the floor design.

**New on the fold: 1 BLOCKER, 4 SHOULD-FIX, 2 NIT.** The BLOCKER is the contract's own consistency. §1 asks each
reaction for a T_valid that is cited "where the authors' data stop". §2 then refuses any recipe whose floor leaves out
more than 2.87×10⁻⁵ of the object over 1,500 s. For `PMMA1`, the largest T_valid that §2 admits is 309.7 K (36.5 °C).
An honest floor sits hundreds of kelvin above that, so the consumer, `FuelCatalogue`, refuses what the format asks
the producer to write. The commit's premise, "T_valid sits above where deferral would run", depends on exactly such
a high floor.

The commit message's claims check out: fire_solid is 5,941 words against main's 5,956, fire_model is byte-equal to
main, the floor design is 774 words, §6's two rows read T_valid, §5.4/§5.5 lost the deferred state, and both known
gaps point at the floor.

### Contract table

| Contract (owner) | Producers before → after | Consumers before → after | What each consumer gets |
|---|---|---|---|
| Chemistry format (`chemistry.py::CHEMISTRY`; fire_solid §5.1 row → `validity_floor.md` §4) | v1 `t_cut_k` → v2 `t_valid_k`, v1 refused by version | `load_chemistry`, `inputs.build`, `FuelCatalogue`, `schemas.txt`, `tests/fixtures/fire/chemistry.yaml`, `tests/fixtures/formats/v1/chemistry.yaml` (kept), `data/materials/chemistry.yaml` | The key rename is named. Whether `cutoff:`, `Cutoff` and `lowest_cut_k` keep their names is not (DW4). Provenance admits an uncited floor (DW5) |
| Intent-log header chemistry entry (boundaries §6.3) | version 1 → 2 | `tests/fixtures/replay/v0/alley.log`, `tests/fixtures/formats/v0/intent_log_header.json` | Named: re-recorded in CI's Linux image at the build (§4). Fixed (W3) |
| `Reaction.rate_per_s` (gate row `gate_rows.py`, `_FUEL`, "no input") | 0 below `t_cut_k` → 0 below `t_valid_k` | the catalogue bounds, the 6.1 solid | Named in §4. The row's symbol keeps its name, and the docstring changes at the build |
| Catalogue bounds (`fuel_catalogue.py`; owner `validity_floor.md` §2, restated in fire_solid §4.2) | k(T_cut)·t → k(T_valid)·t, constants renamed | `FuelCatalogue` load, `test_chemistry`/`test_fuel_catalogue` (import `TRUNCATION_WINDOW_S`, `MAX_TRUNCATED_*`, assert `field == "t_cut_k"`) | Unsatisfiable together with §1 for real kinetics (DW1). Stated in two places (DW3) |
| `cutoff_truncates` (`refusals.py`, built) | same producer, name kept | `test_refusals` producer check, `generated/refusals.md` | Still has a producer: fine |
| fire_solid §6 rows (equilibrium, floor and positivity) | T_cut − δ → below every T_valid | 6.1's tests | Fixed (W1) |
| fire_solid §5.4 digest and ledger, §5.5 save | deferred state added → removed | digest, step 9 | Back to main's shape |
| Known gaps (2) | closes_at → the Floor build or the citations | `records.py`, 6.1 | One closure hides a verification distance (DW6) |
| Roadmap Floor row, 6.1 dependency | Extent → Floor; 6.1 after the Floor's build | 6.1's session, through its brief | The brief's precondition is stale (DW2) |

## Round-1 status (set from the tree at 51f0861)

| Finding | Status | Reason |
|---|---|---|
| W1 BLOCKER §6 rows | fixed | Rows read "T∞ below every T_valid" and "Rates exactly zero below T_valid" |
| W2 brief vs build scope | rejected | Its subject was the sleep scope, and sleep stays 6.2's (validity_floor §4), so the brief's "runs awake" now agrees. The brief's stale *precondition* is a new finding (DW2) |
| W3 v2 breaks header goldens | fixed | §4 names the shipped file, both header goldens, the CI image (O152, O153) and the owning build (the roadmap's Floor row). The unnamed residue is DW7 |
| W4 store layout | rejected | No new state (§4: "no new state, digest member, save field") |
| W5 D_m width | rejected | No thresholds |
| W6 save checks | rejected | §5.5's deferred member removed |
| W7 ledger term | fixed | "Δ(deferred heat)" removed from §5.4 |
| W8 `cutoff_truncates` unproduced | rejected | The code keeps its producer and its name (§2) |
| W9 world limit | rejected | None added |
| W10 budget | rejected | No per-node state |
| W11 forced-wake writer | rejected | No wake |
| W12 known gaps | fixed (bullets 1–2); rejected (bullet 3) | Both closes_at now name the floor. The room-temperature gap now asks for citations. The hess gap's "truncation bounds read LAPACK's SVD" stays true because the bounds survive, renamed. DW6 disputes the per-kg gap's closure |
| W13 two meanings of T_valid > T_cut | fixed | One temperature per reaction (§1) |
| N1 W fixed or current | rejected | No W |
| N2 note's stale text | fixed | Status reads "superseded", and it is kept as a record |
| N3 `rate_per_s` not listed | fixed | §4 "Code" names it |
| N4 third counter list | rejected | No counters added |

## New findings

### DW1 BLOCKER. docs/design/validity_floor.md::§1 against §2: no honest floor for real kinetics passes the catalogue

§1 says T_valid is "the lowest temperature its kinetics are claimed for … where the authors' data stop being evidence,
so it is cited, not chosen". §2 refuses a recipe when Σ w^min(n,1)·k(T_valid)·1,500 s > 2.87×10⁻⁵. I used the
known gap's own `PMMA1` values (A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, w 0.035, n 1). At 298.15 K the dropped fraction is
9.84×10⁻⁶, which passes and matches the gap. The largest admissible T_valid is **309.7 K**. At 350 K the fraction is
6.98×10⁻⁴; at 400 K, 1.49×10⁻²; at 500 K, 1.09, all refused. I computed these in
`<scratchpad>/dx2/wire_integrity/floor.py`. The fits come from gasification and TGA data "far above room
temperature" (the known gap).

**Failure scenario:** the build ships v2, and the first real reaction is cited at the bottom of its data. Its recipe
loads as `cutoff_truncates`, so the format's two clauses can't both be met by real data. Or the author writes about
298 K with an `engineering` tag. Then the "cited floor" is O179's chosen cutoff under a new key, and §1's claim
("cited, not chosen") and §3's ("stable below its floor") are false for it. Both readings also undercut R5's
premise that the deferred band is empty for real data. That premise holds only if T_valid sits well above ambient,
and §2 forbids that.

**Fix (unverified):** an owner question, not a reviewer's design. Either the floor is a stability citation near
ambient, and §1's "where the data stop" goes, or §2's per-object FDS bound is re-derived for floors far above
ambient, for example by grading FDS runs with the same floor applied. Then §4.6's oracle changes.

### DW2 SHOULD-FIX. docs/plans/next_steps/6_1_solid.md::preamble, items 2 and 7: 6.1's start condition omits the Floor build

The roadmap's 6.1 row now waits on "the Floor's build", and O194 R5 says "R3 stands: 6.1's code waits until it is
built". The brief still says "Start when 6.0b and chemistry v1 have both merged … the owner's D2 ruling on §4.2's
cutoff. If either hasn't, stop". Item 7 builds "the cutoff" test.

**Failure scenario:** a 6.1 session checks its brief's two preconditions, finds both met, and writes the rate law
against `t_cut_k` before the floor exists, breaking R3. The fold didn't touch the brief, so the one document that
session reads is wrong.

**Fix (unverified):** add the Floor build to the brief's start condition, and rename "the cutoff" in items 2 and 7.

### DW3 SHOULD-FIX. docs/design/fire_solid.md::§4.2 against validity_floor.md::§1–§2: one contract, two statements

§4.2 restates both of §2's bounds with their numbers (2.87×10⁻⁵, 0.05 K, 1,500 s, "half the last digit") and the
rate-zero rule, then says "`validity_floor.md` owns both". validity_floor's header says O179 R1's cap and margin
"stay where §4.2 states them", yet §1 restates "T_valid ≥ T∞,max + δ … refused otherwise". §5.1's refusal list
points at "§4.2's bounds", which is the copy.

**Failure scenario:** DW1 forces one of these to change (a bound re-derived or a window changed). An edit to
validity_floor §2 leaves §4.2 stating the old number, and a builder who reads §4.2 (6.1 builds "§4.2's rate law")
gets it. This is the stale-copy case the one-owner rule (B36) exists for.

**Fix (unverified):** §4.2 keeps one link sentence, §5.1 points at validity_floor §2, and validity_floor §1 links
§4.2 for the cap.

### DW4 SHOULD-FIX. validity_floor.md::§4 "Chemistry v2": v2's key set isn't fully stated

§4 renames only `t_cut_k`. v1 also has the top-level `cutoff:` block (`ambient_cap_c`, `margin_k`; class `Cutoff`),
whose `lowest_cut_k` is a gate row (`gate_rows.py`, `Cutoff.lowest_cut_k`) and is read by `_cuts_clear`,
`_balances_close` and the catalogue's c̄. "The catalogue's bounds and constants are renamed to the floor" doesn't
say whether the format's `cutoff:` key moves. The two choices give different `schemas.txt`, different v2 goldens
and different gate rows.

**Failure scenario:** the build renames the block, which §4 doesn't name, so the format changes beyond its contract.
Or it keeps a `cutoff:` key in a format with no cutoff. Either way, a second reader of v2 can't be written from the
design.

**Fix (unverified):** list v2's full delta from v1: keys, the provenance field name, and whether `cutoff:` stays.

### DW5 SHOULD-FIX. validity_floor.md::§1 "with a closed provenance record (… `engineering`)": a floor that must be cited admits no citation

§1 says the floor "is cited, not chosen", and §4 says its provenance is "now a citation of the kinetics' range".
The schema change is a key rename with the same `PROVENANCE` record, and that record accepts `engineering`. Both
committed fixtures carry `t_cut_k: {tag: engineering, …}`.

**Failure scenario:** v1 files migrate by renaming the key. Every reaction keeps an `engineering` floor at 298.15 K
or 400 K and loads clean. The known gap `fire-s-cutoff-rests-…` closes "when each shipped reaction cites its
validity floor", which can be read as met by `engineering` tags. The validation claim of §3 then rests on no source,
and nothing refuses that.

**Fix (unverified):** state whether `engineering` is legal for `t_valid_k`. If it isn't, name the refusal. If it
is, the gap's closes_at must exclude it.

### DW6 SHOULD-FIX. docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md::closes_at: closure hides a verification distance §2 keeps

The new closes_at reads "below a cited validity floor the model claims no reaction, so the burnt-out case is no
error". But validity_floor §2 justifies the same per-object bound as "the distance between two models over a graded
run": FDS runs the fitted law below T_valid. The gap measures that the per-object heat bound understates a burnt-out
node, giving 0.23 K on a pure-`PMMA1` remainder against 0.05 K, and 0.06 K on the char fixture. §4.6 grades
surface temperature per sample.

**Failure scenario:** the build lands and the gap is closed. A graded run in which a surface node burns out and cools
below its floor within 1,500 s still differs from FDS by more than §2's 0.05 K, and no gap records it. Validation
moved, but verification didn't, and the gap's own numbers are verification.

**Fix (unverified):** keep the gap open as a verification distance against §4.6, or show that no graded node can
cool below its floor in the window.

### DW7 NIT. fire_solid.md::§5.1 table and the roadmap's Floor row: v2 stated as built; the build's file list has no home

§5.1 sits under "Built in 6.0a" and now shows chemistry v2, while the code is v1 and v2 is unbuilt. The Floor row
points only at the design, so there is no brief or checklist. The build must also change `schemas.txt`,
`tests/fixtures/fire/chemistry.yaml`, the tests that import the renamed constants or assert `field == "t_cut_k"`
(`test_chemistry.py`, `test_fuel_catalogue.py`), and possibly the `Cutoff.lowest_cut_k` gate row. None of these is
named anywhere.

**Fix (unverified):** mark §5.1's row "v1; v2 at the Floor build", and give the Floor row a checklist entry.

### DW8 NIT. fire_model.md:103 "Without a written cutoff": the term retired by §4.2

fire_model was reset to main, and its link sentence still says "written cutoff", while §4.2's title is now "a cited
floor". The meaning holds, but the term is stale.

## What I checked

- The full fold diff and the commit message's claims (word counts by `wc -w`, fire_model equal to main, the §6 rows,
  the §5.4 and §5.5 removals, the known-gap fields, the roadmap rows, O194 R5).
- Every `t_cut`, `cutoff` and `lowest_cut_k` reader in `src`, `scripts` and `tests`. The `CHEMISTRY` schema and its
  `CUTOFF` block. `gate_rows.py`'s chemistry rows. The header entries in both goldens (chemistry v1). `schemas.txt`.
  Both chemistry fixtures' provenance tags. `refusals.py`'s `CUTOFF_TRUNCATES`. The SEM `cutoff_floors` header slot,
  which is unrelated, a name only.
- The 6.1 brief, the hess known gap and fire_model's references.
- Computed the admissible `PMMA1` floor (`<scratchpad>/dx2/wire_integrity/floor.py`). It reproduces the gap's
  9.8×10⁻⁶ at 298.15 K.
