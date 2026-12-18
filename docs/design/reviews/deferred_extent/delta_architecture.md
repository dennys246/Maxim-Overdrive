# Delta round, Architecture (A): the validity floor fold (af7c00a..51f0861)

**Summary.** Round 1: 12 findings. 8 fixed, 2 rejected (the design they were about is gone), 2 open (A8 in part,
A9); 0 deferred. New on the fold: 1 BLOCKER, 3 SHOULD-FIX, 2 NIT.

The headline: the floor is **O179's cutoff renamed, with a citation requirement its own bound makes impossible to meet
honestly**. Mechanically nothing changes against main: the same exact zero below one temperature per reaction, the
same `≥ T∞,max + δ` refusal, the same two O190 bounds over the same 1,500 s, the same `cutoff_truncates` code. Only two
things change: the floor's provenance must cite "the lowest temperature its kinetics are claimed for", and O179 R2's
game window (6.2's sleep cap) is dropped on the strength of that citation (§3: "no truncation error to grow with
t"). For `PMMA1` the bound admits floors only in **[298.15, 309.67] K**. A citation of where data hundreds of kelvin
hotter stop is refused by orders of magnitude (DA1). So the only floor that loads is the old cutoff, and the
"citation" is either missing or the same room-temperature extrapolation the known gap says is unvalidated. The
fold's own record (R5) says real T_valid sits above T_cut, which is exactly the case the bound refuses.

Word budgets (vs `git show origin/main:`): fire_solid 5,941 of 5,956; fire_model 5,417 of 5,417; validity_floor 774 of 6,000; O194 376 of 400; the note
1,331 of 2,500. All within budget.

## Round-1 status

| Id | Sev | Status | Reason, read from the tree |
|---|---|---|---|
| A1 | BLOCKER | fixed | validity_floor §4: "6.1 still runs awake (D1-S2); sleep stays 6.2's"; fire_model §8.2 is back to main's text. |
| A2 | BLOCKER | fixed | There is one temperature per reaction, so the regimes no longer overlap. The fit-bottom default is gone. R1's "never dropped" is superseded by R5. The floor now carries a bound (§2). Its consequence comes back as DA1. |
| A3 | SHOULD-FIX | fixed | validity_floor §2 states the bounds, and fire_solid §5.1 lists "§4.2's bounds" again. The bounds now appear twice, which is DA2. |
| A4 | SHOULD-FIX | fixed / rejected | The chemistry v2 row in §5.1 links validity_floor §4, which also says to re-record the header and replay goldens: fixed. The node table, world limit and save items no longer apply, because the floor adds no state. |
| A5 | SHOULD-FIX | fixed | §4 names `Reaction.rate_per_s` reading T_valid and the bounds being renamed. `Feeds.largest`, `_Cut` and `MASS_LOST_AT_300_S` keep their callers, because the bounds stay. The per-kg gap's closure is in §3. |
| A6 | SHOULD-FIX | rejected | No longer applies: `cutoff_truncates` keeps its producer (§2), so no retired class is needed. |
| A7 | SHOULD-FIX | fixed | The §6 rows read "below every T_valid" and "Rates exactly zero below T_valid … floor, positivity". |
| A8 | SHOULD-FIX | open (bodies) | Both `closes_at` fields are fixed. The bodies are still stale. The room-temperature gap still says "Over a game window longer than 1,500 s the bound grows as k·t, and 6.2's sleep cap, which sets that window, is still open", which validity_floor §3 contradicts. The per-kg gap still says "fire_solid §4.2 holds the heat … (its bound … is stated there)", and both `gate:` fields cite fire_solid §4.2, although validity_floor §2 claims to own the bound. |
| A9 | SHOULD-FIX | open | `6_1_solid.md` is untouched. It still says "Start when 6.0b and chemistry v1 have both merged", and item 2 still says "as the owner's D2 ruling left it". The roadmap now gates 6.1 on "the Floor's build" (DA4). |
| A10 | NIT | open (in part) | §4 and §9's mechanism and rationale are gone with deferred_extent.md. validity_floor §5, "Tests the build owes", is still a build checklist inside a design. |
| A11 | NIT | fixed | The note's status line says "superseded … kept as the record of the alternative". |
| A12 | NIT | fixed | fire_model §3.1 is back to main's sentence. |

## New findings

### DA1 BLOCKER. validity_floor.md::§1, §2, §3: a cited floor cannot pass the floor's own bound, so the "cited fact" is the old cutoff renamed and the game-window bound is dropped by definition

§1 defines T_valid as "the lowest temperature its kinetics are claimed for … cited, not chosen". §2 holds every
recipe to Σw^min(n,1)·k(T_valid)·t ≤ 2.87×10⁻⁵. §3 then drops O179 R2's game window ("no truncation error to grow
with t … or with a sleep cap"). It also closes the per-kg gap, on the grounds that below the floor "the model no
longer claims" a reaction.

I computed `PMMA1` (A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, w 0.035, t 1,500 s; `<scratchpad>/dx2/architecture/k.py`). The
result at 298.15 K, 9.84×10⁻⁶, matches the known gap's 9.8×10⁻⁶.

| T_valid (K) | dropped / object | × the bound |
|---|---|---|
| 298.15 | 9.8×10⁻⁶ | 0.34 |
| 309.67 | 2.87×10⁻⁵ | 1.00 (largest legal) |
| 350 | 7.0×10⁻⁴ | 24 |
| 400 | 1.5×10⁻² | 520 |
| 450 | 0.16 | 5,600 |

The legal window is [T∞,max + δ, 309.67 K], 11.5 K just above room temperature. Physics P1 of round 1 put the fit's
data at about 400–450 K and up (from that report, which I did not recheck). O194 R5 says "for real data T_valid sits
above where the deferred band would run", which means above T_cut ≥ 298.15 K.

**Failure scenario:** the build step cites PMMA1's real range, for example 400 K. The catalogue refuses the recipe
`cutoff_truncates` at 520× the bound, and the shipped reference set can't load. To ship, the author writes a T_valid
of about 300 K, which the bound chose and no source states. That is O179's cutoff, now labelled "cited". The
room-temperature gap's `closes_at` ("each shipped reaction cites its validity floor") then closes on a citation that
claims kinetics valid at about 300 K. That is the very extrapolation the gap says is unvalidated. With the gap closed,
O179 R2's game window (k·t over the sleep cap) disappears, and so does the per-kg gap's burnt-out case. Neither got a
bound or a check: both are removed by renaming. It hides a symptom by redefinition (CLAUDE.md, "No band-aids").

What honestly differs from main: the floor is a validation claim, and if it is true, §3 holds. The design never
states what happens when the cited range and the bound's window don't overlap, and for its only named material they
don't.

**Fix (unverified; the owner's call):** state the case where the cited floor fails §2: the recipe is refused, or the
floor is set at the bound and recorded as uncited, with the gap left open. Keep O179 R2's game-window clause (and the
sleep cap) live until a floor is actually cited inside the window. Show one real reaction whose cited range starts
inside [cap+δ, its bound] before claiming the gap closes.

### DA2 SHOULD-FIX. fire_solid.md::§4.2 vs validity_floor.md::§1, §2: the floor and both bounds are stated in two owners

validity_floor's header says it owns the floor and "what that floor may leave out", and that "O179 R1's ambient cap and
margin stay where §4.2 states them". On the tree, fire_solid §4.2 states every one of them in full. It has the exact
zero below T_valid, T_valid ≥ T∞,max + δ, the 1,500 s window, Σw^min(n,1)·k(T_valid)·t ≤ 2.87×10⁻⁵, Σ|ΔH|/c̄ ≤ 0.05 K
and "half the last digit of §4.6's spreads", and then says "`validity_floor.md` owns both". validity_floor §1
restates the cap-plus-margin refusal, and §2 restates both bounds with their numbers. The two known gaps' `gate:` fields
cite fire_solid §4.2 as the owner.

**Failure scenario:** the build re-derives ε against a new §4.6 spread and edits validity_floor §2. fire_solid §4.2
and both gaps' gate text keep 2.87×10⁻⁵, which is the stale-copy failure that "One owner per contract" exists to
prevent.

**Fix (unverified):** have §4.2 say "below each reaction's cited floor the rate is exactly zero (`np.where`);
`validity_floor.md` §1–§2 owns the floor and its bounds", with no numbers. Either keep the cap-plus-margin in §4.2 and
have validity_floor link it, or move it. Point the gaps' `gate:` fields at validity_floor §2.

### DA3 SHOULD-FIX. decisions/boundaries/O194::frontmatter, R4, R5: amended in place without `amends`; R4 half-stale; the bold lead contradicts the title

Changing O194 in place is allowed. records_layout §4 forbids changing a decision file only against the base, and O194
isn't on main. The changes are also honest about R1 and R2. Three defects remain:
- **O179 R2 and O190 R2 are reinterpreted, but O194 doesn't say so.** O179 R2 says "for the game, it [t] is the sleep
  cap 6.2 sets". O190 R2 bounds "the mass the cutoffs may drop" as an error. validity_floor §2–§3 recast that bound as
  a distance between two models and drop the game window. O194 carries no `amends: [O179, O190]`. The derived status
  of both stays plain "live", and `chemistry_v1.md` item 1 and the gap bodies keep stating the sleep-cap window.
- **R4 still rules the deferred band.** It says "between T_valid and T_cut its progress is deferred", and R5 supersedes
  only R1 and R2. Read literally, R4 is still live and contradicts R5.
- **The bold lead and the slug still read "Deferred extent replaces the cutoff's truncation bounds"**, while the title
  says the opposite. records_layout §4 says the title is the ruling's bold lead.

**Failure scenario:** a 6.2 session reads O179 (live, unamended) and sets the sleep cap to bound k·t. Or it reads R4
and builds a deferred band.

**Fix (unverified):** add `amends: [O179, O190]`, with one clause each saying what changes. Say that R5 also
supersedes R4's deferral clause. Rewrite the bold lead to match the title. The slug can stay.

### DA4 SHOULD-FIX. docs/plans/next_steps/6_1_solid.md::start condition: the brief starts 6.1 before the Floor's build that the roadmap requires

The roadmap's 6.1 row now reads "after 6.0b, chemistry v1 and the Floor's build", and O194 R3 says 6.1's code waits.
The brief still starts "when 6.0b and chemistry v1 have both merged". Items 2 and 7 still say "as the owner's D2 ruling
left it" and "the cutoff".

**Failure scenario:** a 6.1 session follows its brief, as it is told to, and builds §4.2 on `t_cut_k` and chemistry
v1. Then the Floor's v2 bump lands under it.

**Fix (unverified):** add "the Floor's build (`validity_floor.md`, O194 R5)" to the start condition, and point item 2
at it.

### DA5 NIT. validity_floor.md::§2: t = 1,500 s is unsourced in the text
§2 uses "§4.6's longest graded window" but doesn't say that t is defined by §4.6. A future longer graded run would leave
1,500 s stale. **Fix (unverified):** define t as §4.6's longest window, not a number.

### DA6 NIT. fire_model.md::§3.1 and docs/generated/refusals.md: the old vocabulary will survive the build

fire_model §3.1 still says "Without a written cutoff …". The code `cutoff_truncates` is kept by name (§2), which is
fine. But §4 doesn't list fire_model §3.1's wording, the refusal's generated description, or `chemistry_v1.md`'s
historical brief as text the build updates or leaves on purpose.

**Fix (unverified):** add one line to §4 that lists them.

## What I checked

- Read `git diff af7c00a..51f0861` in full: validity_floor.md, O194, fire_solid §4.2, §5.1, §5.4, §5.5 and §6,
  fire_model, both gaps, the note and the roadmap. I checked them against main's fire_solid §4.2, O179, O190,
  records_layout §4 (what may change, the title rule, `amends`) and §6 (the 400-word decision budget).
- Grepped `docs/` for "deferred_extent", "deferred extent", "T_cut", "cutoff" and "sleep cap", outside the reviews.
  No live link to the deleted deferred_extent.md remains. The stale text is in the 6.1 brief, the gap bodies, O179 R2
  and O194 R4.
- Computed PMMA1's legal floor window and the dropped mass at each T_valid (script above). It reproduces the gap's
  9.8×10⁻⁶.
- Word counts against `git show origin/main:` and the merge base (6e48771). They agree for every file here.
- Not checked: PMMA1's actual fitting range (400–450 K is round 1 Physics's estimate).
