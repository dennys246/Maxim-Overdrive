# Round 1, Architecture (A): deferred extent (O194), at dd2ff9d

**Summary.** 2 BLOCKER, 7 SHOULD-FIX, 3 NIT.

Deferred extent fixes the root cause the note names: the error was a per-window, per-object truncation, and
the design replaces it with a per-node bound that does not grow with time. It is not a band-aid. Word budgets hold:
fire_solid 5,917 of main's 5,956, fire_model 5,416 of 5,417, the new design 1,867 of 6,000, the note 1,354 of
2,500, and O194 246 of 400. Most findings are about ownership. Sleep moves into 6.1 although no ruling moves it. The
regime split is undefined when T_valid ≥ T_cut. Contracts are removed from their owners, or added outside them,
while code and other documents still cite the old text. The retirement list leaves out code that exists.

### A1 BLOCKER. deferred_extent.md::header, §4, §8: sleep moves into 6.1 without a ruling, and the documents that put it in 6.2 are unchanged
The header says "Built in 6.1". §8, "Tests the build owes (6.1)", includes "sleep on against sleep off … wake at
s* exactly". Three documents on this tree say otherwise:
- `fire_solid.md` §7 assigns D1-S2 ("6.1 runs awake") to "The 6.2 design".
- `docs/plans/next_steps/6_1_solid.md` item 11 says "6.1 runs awake (D1-S2): no sleeping objects; whether
  quiescence later allows sleep is 6.2's."
- O194 R1–R4 rule the accumulator and the thresholds. None of them moves sleep to 6.1. The note's §6 scopes 6.1 as
  "the accumulator in the solid".

**Failure scenario:** the 6.1 session follows its brief, builds no sleep, and §8's sleep test is never written. Or
it follows the design and builds sleep, against a recorded assignment to 6.2 that the owner never revisited.
Either way one owner contradicts another.

**Fix (unverified):** ask the owner whether 6.1 builds sleep (§4) or only the accumulator and wake (§2–§3).
- If 6.1 builds it, update `6_1_solid.md` item 11 and `fire_solid.md` §7's D1-S2 row in this branch.
- If not, mark §4 as built in 6.2 and move §8's sleep test there. The awake test that shows identical bits for a
  one-step and an N-step accumulation then stands in for it in 6.1.

### A2 BLOCKER. deferred_extent.md::§1: the regimes are undefined when T_valid ≥ T_cut, and the T_valid default is the author's, not R4's
§1 says "Inert (T < T_valid)" and "Stepped (T ≥ T_cut)". When T_valid > T_cut these two overlap on [T_cut, T_valid).
The only text that covers that case is "A reaction with T_valid ≥ T_cut has no deferred regime". It never says
whether the overlap steps or is inert, and §6 makes "any value" of `t_valid_k` legal.

§1 also sets T_valid to "the bottom of the fitting range when no lower evidence is read". O194 R4 says only "the
lowest temperature its kinetics are claimed for, with provenance". The default is the author's addition, and it is
the case that decides everything in practice. I computed `PMMA1`'s k(T) (A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, R
8.314462618; script in `<scratchpad>/dx1/architecture/`):

| T (K) | k (s⁻¹) |
|---|---|
| 298 | 1.9×10⁻⁷ |
| 350 | 1.3×10⁻⁵ |
| 400 | 2.8×10⁻⁴ |
| 450 | 3.1×10⁻³ |
| 500 | 2.1×10⁻² |

The design says the fit comes from "gasification data hundreds of kelvin hotter". From memory, not checked: TGA
and gasification fits like this start around 500 K or above.

**Failure scenario:** a fit-bottom T_valid of about 500 K, read as inert, zeroes a rate up to about 2×10⁻² s⁻¹
during a slab's preheat. That is a far larger truncation than O179's cutoff, and nothing bounds it, because §1
declares that "nothing below it is an error to bound". FDS (`fire_solid.md` §4.6) has no such floor, so 6.1's
verification runs a different law from its oracle. If the overlap is read as stepped instead, the inert regime does
nothing for `PMMA1` at 20 °C either way. Two builders can read the contract two ways and get different bits.

The record also contradicts itself. R1 says progress below T_cut is "never dropped", and R4 drops it below T_valid.
§1's "within the cited range nothing is set to zero" is true only because the cited range is defined to exclude
what is dropped. It is not recorded honestly as a truncation the owner accepted.

**Fix (unverified):**
- State the partition for every ordering of T_valid and T_cut. For example, require T_valid ≤ T_cut and refuse a
  reaction that breaks it, or say which regime takes precedence.
- Take the fit-bottom default to the owner as a question. Name its consequence for §4.6's verification
  configuration (T_valid disabled for FDS runs, or FDS's own inputs).
- Amend R1's "never dropped" to say "above T_valid".

### A3 SHOULD-FIX. fire_solid.md::§4.2, §5.1: the truncation bounds lose their owner while code still enforces them
dd2ff9d deletes the bound's statement, Σw^min(n,1)·k(T_cut)·t ≤ 2.87×10⁻⁵ and its ≤ 0.05 K heat bound, from §4.2.
It also removes "§4.2's bounds" from §5.1's catalogue list. The design says "until then nothing here runs", so the
bounds stay live until 6.1:
- `fuel_catalogue._cuts_negligible` and `_truncated` still refuse with `cutoff_truncates`.
- Their docstrings cite "fire_solid §4.2's bounds", and so do `chemistry.py:10`, `fuel_feeds.py:6` and
  `fuel_fields.py:34`.
- Both known gaps still say "fire_solid §4.2 holds the heat … (its bound … is stated there)". Their `gate:` fields
  cite fire_solid §4.2.

**Failure scenario:** after merge, a recipe is refused `cutoff_truncates` by a rule that no design section states.
A reader who follows the citation finds §4.2 saying progress is "deferred, never dropped". This is one-owner-per-
contract broken in time.

**Fix (unverified):** keep one interim line in §4.2, or in deferred_extent §5, stating that `FuelCatalogue` keeps
O190 R2/R5's bounds until 6.1 retires them. Repoint the two gaps' text and `gate:` at that line.

### A4 SHOULD-FIX. deferred_extent.md::§6: four contracts are stated outside their owners
- **The chemistry format.** `fire_model.md` §9.1 says the files and their versions are fire_solid §5.1's. §5.1's row
  still says `chemistry.yaml` v1 and does not list a validity floor; its provenance bullet lists "kinetics, cutoffs"
  but not T_valid. deferred_extent §6 declares v2 with `t_valid_k`. That is two owners, and the owner's copy is
  stale.
- **The node table.** `fire_solid.md` §1.1's `nodes` and `objects` rows own the columns. They do not list D, the
  fixed thresholds, the wake bookkeeping or the sleep records that §6 says "the fuel node table gains".
- **A new world limit.** §6 adds "a world limit on reactions carried per recipe" to "the world limits file". §1.3
  owns that list and `limits.yaml` (v0). §6 does not say this is a limits format bump, with v0 refused by version.
- **The replay header.** Chemistry is a header document (`chemistry_v1.md` item 7), so v2 changes the replay
  golden's header. §6 does not say so.

**Failure scenario:** 6.1 implements the §1.1 columns and §5.1's v1. Or it bumps limits.yaml in place without a
version and its fixture. Either way the digest, the save and the format checks follow a stale owner.

**Fix (unverified):** amend §5.1's chemistry row (v2, `t_valid_k` with provenance), §1.1's rows and §1.3's limit list
so that each links deferred_extent §6, inside fire_solid's 39 spare words. Alternatively, have deferred_extent own
them explicitly and the owner sections link it. Say "limits v1" and "re-record the replay header".

### A5 SHOULD-FIX. deferred_extent.md::§5: the retirement list does not match the code
§5 names `_truncated`, `_cuts_negligible`, `TRUNCATION_WINDOW_S`, `MAX_TRUNCATED_MASS` and
`MAX_TRUNCATED_TEMPERATURE_K`. All five exist (`fuel_catalogue.py:51–55, 433, 459`). The list leaves out:
- **`Reaction.rate_per_s` (`chemistry.py:219`).** It returns exactly 0 below `t_cut_k`, so the cutoff itself lives
  there. Its docstring says it returns "the largest rate the cutoff ever zeroes, which the truncation bound reads".
  Under deferral the stepped and deferred regimes need k(T) below T_cut, and the inert regime needs T_valid.
- **`Feeds.largest` (`fuel_feeds.py:53`).** Its only caller is `fuel_catalogue.py:446`, the truncation check, so it
  becomes dead code.
- **`_Cut` (`fuel_catalogue.py:450`).**
- **`MASS_LOST_AT_300_S` (`fuel_catalogue.py:52`).** ε_m now derives from it (§3). The design does not say where it
  moves once the catalogue's truncation constants go.
- **The known gap `cutoff-heat-bound-is-per-kilogram-of-the-object`.** §3 says deferred extent closes it, but §5 does
  not list it as retiring.
- **The truncation clause of `hess-admission-near-its-bounds-depends-on-the-machine`.** It says "the truncation
  bounds read `math.exp`", and §7 relies on this gap.

**Failure scenario:** 6.1 retires the named five and leaves `rate_per_s` zeroing below T_cut. The accumulator then
reads k = 0 and defers nothing. Or 6.1 leaves `Feeds.largest` uncalled.

**Fix (unverified):** add these items to §5.

### A6 SHOULD-FIX. deferred_extent.md::§5: "stays in the enum and nothing produces it" has no state in the refusal registry
`refusals.CLASSES` classes each code as `BUILT` or as a planned producer step, and `cutoff_truncates` is `BUILT`.
`tests/test_refusals.py::test_a_built_code_has_a_producer_in_src_and_a_planned_one_has_none` asserts that a `BUILT`
code has a producer in `src/`. No class exists for "retired", and grep finds no precedent.

**Failure scenario:** 6.1 deletes the producer. The test goes red. The builder then either reclasses the code with a
fictitious planned producer or invents a third class. That class changes `docs/generated/refusals.md`, which owns the
`refusal.codes` contract, without any design.

**Fix (unverified):** state that the registry gains a retired class (its rendering and its test), or say who owns
that decision.

### A7 SHOULD-FIX. fire_solid.md::§6: test rows still state the cutoff's old law
The row "Rates exactly zero at T_cut − δ … | cutoff, positivity" is stale. Under deferral the rate below T_cut is
not zero. It is accumulated, and it is zero only below T_valid. The row "Delta-form equilibrium, 200 steps at
T∞ ≤ T_cut − δ | no drift" is true only for the temperature field, while D drifts by design.

**Failure scenario:** 6.1 writes the zero-rate test as the table states it. The test then holds the retired law in
place, or contradicts deferred_extent §8.

**Fix (unverified):** reword both rows, or point them at deferred_extent §8.

### A8 SHOULD-FIX. docs/known_gaps::fire-s-cutoff-rests…, cutoff-heat-bound…: `closes_at` and the bodies are stale within the branch
- The room-temperature gap's `closes_at` is "the owner's ruling on deferred_extent.md §9". That ruling is O194 R4,
  recorded in 4453b17 on this same branch.
- Its body says "§9 lists the options", but §9 now records the choice. deferred_extent §5 says the gap "now asks for
  each T_valid's citation", but the gap never says so.
- The per-kg gap's `closes_at` says "until it is ruled", and it has been ruled.

**Failure scenario:** after merge the generated `known_gaps.md` shows a gap waiting on a ruling that exists, with no
trigger that can still fire.

**Fix (unverified):**
- Room-temperature gap: `closes_at` becomes "each reaction cites T_valid (O194 R4), checked at 6.1", and the body
  says so.
- Per-kg gap: `closes_at` becomes "6.1 builds deferred_extent §3".

### A9 SHOULD-FIX. docs/plans/next_steps/6_1_solid.md: the brief does not reflect O194
The roadmap row now gates 6.1 on "the Extent ruling", but the brief has not caught up:
- Its start condition still names only 6.0b and chemistry v1.
- Item 2 says "Kinetics (§4.2) as the owner's D2 ruling left it".
- Its scope has no accumulator, no wake, no chemistry v2 bump, no catalogue retirement and no known-gap closures.
- Its file list does not include `fuel_feeds.py`, `fuel_fields.py`, `docs/known_gaps/` closures or
  `tests/fixtures/formats/`.

The note's §6 says "6.1's brief should wait on this design's ruling". Waiting is fine. Left as it is, the brief is a
stale copy of the scope.

**Fix (unverified):** add O194 and deferred_extent to the start condition and to item 2 now, and fill in the scope
once the design is ruled.

### A10 NIT. deferred_extent.md::§4, §8, §9: mechanism and decision narrative inside a contract document
- §4's search for s* ("an estimate from the linear terms is refined …") is mechanism. Only the rule that it
  evaluates the same predicate is contract.
- §8 is a test list for the build step's checklist.
- §9 is the rationale for R4 and its alternatives, which belongs in O194 or the note. The document's own header says
  it "holds only the contract".

**Fix (unverified):** move §8 to 6.1's checklist and §9 to the note. Keep §4's one-line rule.

### A11 NIT. docs/plans/deferred_extent_note.md: the status says "ruled", but the body contradicts the contract
- §3 item 5 says "The chemistry format does not change"; the design bumps it to v2.
- §2 retires both known gaps; the design keeps the room-temperature gap.
- O194's title also leaves out R4.

**Fix (unverified):** mark the superseded passages, or add one line saying that where the note and the design differ,
the design governs. Add T_valid to the title.

### A12 NIT. fire_model.md::§3.1: a budget cut removes content and the commit does not mention it
dd2ff9d deletes "derives Arrhenius A and E" from the REFERENCE_TEMPERATURE sentence. This saves one word against
the 5,417-word budget. The commit message reports the word counts but not this cut.

**Fix (unverified):** say so in the commit, or cut the text somewhere else.

## What I checked
- Read `deferred_extent.md`, the note, O194, and the full diff from origin/main to dd2ff9d (fire_solid, fire_model,
  known gaps, roadmap), against fire_solid §1.1, §1.3, §4.2, §5.1, §5.3–§5.5, §6, §7 and fire_model §3.1, §6.2, §8.2,
  §9.1.
- Word counts with `wc -w`, against `git show origin/main:<file>`.
- Grepped `docs/`, `src/` and `tests/` for "truncat", the five retired symbols, `cutoff_truncates`, "sleep cap",
  "awake", "1,500 s" and `largest(`.
- Read `chemistry.rate_per_s`, `fuel_catalogue` lines 51–55 and 433–480, `fuel_feeds.Feeds.largest`, the refusal
  registry and its built/planned test, and `schema.Format`'s repo-only rule. Chemistry v2 refusing v1 by version,
  with the v1 golden kept, is consistent with that rule and with `test_the_committed_v0_chemistry_is_refused_…`'s
  precedent.
- Computed `PMMA1`'s k(T) from 293 to 550 K, the 11.5 MB budget (4.8×10⁵ × 3 × 8 B), the rounding loss over 10⁹
  steps (2.7×10⁻¹¹), the accumulator's capacity (0.5 of extent; 2⁶² is 0.25) and ε_m (2.87×10⁻⁵). All match the
  design's figures.
- Fidelity to the rulings: R1–R3 are faithfully reflected. R4 is extended by the fit-bottom default (A2).
