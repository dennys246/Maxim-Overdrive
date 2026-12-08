# Slice 3 plan review: plan and scope, delta round 1 (2026-12-07)

Lens: plan and scope (sequencing and cost). Under review: the round-1 fold, `git diff 04ae842..c9aef60`
(`docs/plans/slice3.md` and the author's fold record `docs/design/reviews/slice3/fold.md`). My round-1 report:
`plan_scope.md` in this folder. The owner's three rulings of 2026-12-07 (needs bite through fast-forwarded rests,
nothing scaled; air waits for K1; slice 2's brief fixed on its own branch) are decisions, not findings. Below I
review only how the plan applies them.

Evidence read: the diff; `fold.md`; `CLAUDE.md`; `docs/code_review.md`; `docs/roadmap.md` (Phase 1 rows 10, K1/K2,
the next-steps table); `docs/design/kinematics.md` §7.1; O113 to O118; `docs/plans/next_steps/slice2.md`,
`5b_bodies_design.md`; `docs/plans/slice2.md`. Commands run: `git diff 04ae842..c9aef60 --stat` (two files, both
docs); `git log origin/main --oneline -15`; `gh pr list --state all --limit 15` (#113 is this draft, #114 is 6.0a,
open); `git branch -a` (no `phase1/slice2`, no `phase1/bodies-design`, no 6c or content-identity branch); `ls
spikes` (no `slice2/`); word counts with `len(text.split())`, whole file and per section.

**Word counts.** Plan: **2,490 of 2,500** (fold record's claim checked). Fold record: **1,724** (within the 3,000
for a review report). This report: about 2,100.

**Lane discipline.** The fold touches only the plan and its fold record. No `src/`, records, roadmap or `data/`
change, and it takes no id: S3-1's id and slice 3's ids are left to the owner (O116). That holds.

## Status of round 1's findings

Statuses are set from the tree at `c9aef60`, not from `fold.md`.

| Id | Status | Evidence |
|---|---|---|
| S1 | fixed | The chain has inputs besides Overdrive. Liver glycogen `L` drains at about 45 W regardless (§3.2), and `D` rises by about 0.1 L/h of resting loss (§3.3), both over rests (§3.8). An unexposed need is *untested*, never null (§2 N0). Entry still waits for slice 2's verdict (§1 S3-2). |
| S2 | fixed | Owner ruling 2. The room is entered after K1 (§1 S3-2, §3.5), the fire is kindled there, the burn-through is gone, and the R3 miscitation is gone (citation key in the header). |
| S3 | open | §1 now says "the third planning session (O118) briefs slice 3, and the owner assigns the records' ids (O116)". But S3-1, an owner ruling, is still filed only in a draft plan. O118 (1) lists what that session briefs (the SEM 5a half, 5b's code, step 7, K1), and slice 3 isn't on the list. Nothing on `main` tells that session otherwise: no row, by A5's own choice. "The owner assigns" names no moment. This is the O117 pattern: a ruling said to be filed and never filed. |
| S4 | fixed | "One variable" is dropped. §1 lists what changes and says N3 is confounded. N3 counts played minutes only (§2). The list is incomplete, though: see D1 below. |
| S5 | fixed | `D` now counts the refill the body supplies, 0.36 L/h, which is 0.1 g/s (§3.3). Scales are gone (S3-4), and N5 is replaced. Week 1's exit no longer depends on scales chosen in week 3. |
| S6 | fixed | Four weeks: tunables are frozen by a scripted shift in week 3, and the counted sessions are in week 4 (§4). Leftovers are in D4. |
| S7 | fixed | Warmth is on the floor, so night stays with it. The floor names the stall. Air is settled by K1 (§7). |
| S8 | open | The plan sits at 2,490 words, 10 of headroom, and this round's folds need sentences. §9 still runs to 108 words, with line citations at Maxim `1bdae2467`. Under ruling 2, slice 3 starts after K1, so those lines will be months stale on the first day of code (D2). |
| S9 | open | §3.9 says "step 5b's design reads nothing from this slice". That settles one direction only. Under ruling 2, 5b's *code* merges before slice 3 starts (K1 waits for 5b). My suggestion's other half, that slice 3 reads 5b's body if merged rather than inventing one, is now decisive, and the plan doesn't address it (D3). |

## New findings (text the fold added or changed)

### D1 SHOULD-FIX, `docs/plans/slice3.md::§1` ("What changes from slice 2"), `§4`: the K1 door is a scene change, missing from the list and from the schedule

Ruling 2 makes the door the reason slice 3 waits. But slice 2 is briefed and played with the door cut, and "the
room's air loses heat through the fan alone" (`next_steps/slice2.md`). So slice 3's scene adds an openable door, and
with it several more things:
- the room's heat and air books exchange through the door (§3.5 "the fan and the open door");
- a new player act, K1's `shift` (vocabulary v2, `kinematics.md` §10);
- a hazard that needs "the door shut" (§3.5). The plan doesn't say who shuts it, or whether that is a new act for
  the AI's tree;
- the room becomes a place the player stands, kindles and rests, and a new vending source (§3.1).

The list "stated because N3 is confounded by it" leaves all of this out, and none of it appears in §4's week-1 or
week-2 builds. Spike code can't add the door: O115 and ruling R2 put moving a region in `src/`. So the spike must
consume K1's `src/` API.

Failure scenario: N3 compares slice 3's Overdrive with slice 2's door-cut sessions. Entering the room, standing next
to the rack and the fire, and venting heat through the door all change heat use. The verdict then attributes a
door effect to the needs. Separately, week 1 overruns wiring `shift`, the door and the room zone's door exchange
into a copied server, and the time-box cuts the intake products and the third drill for a build item the schedule
never listed.

Suggestion (unverified): add the door and the room's accessibility to "what changes". Name the door's operators.
Put "consume K1's door and its exchange" in week 1's builds.

### D2 SHOULD-FIX, `docs/plans/slice3.md::§1 S3-2, §6, §3.8`: the start is undated and months out, and the plan has no re-entry check or port cost for that gap

S3-2 now waits for K1. K1 waits for 5b's code (`kinematics.md` §7.1). 5b's code waits for 6c and the SEM 5a half
(`5b_bodies_design.md`). 6c waits for 6.0a (#114, open) and the content-identity review (O118 (2)). The third
planning session starts only when 6c merges, and it briefs 5b's code and K1 (O118 (1)). That is at least five
sequential steps, none started except 6.0a, each with review rounds. `kinematics.md` says plainly that "K1 has no
date yet". Slice 2 hasn't started building either (no branch, no `spikes/slice2/`).

The fold adds things that this gap breaks:
1. **§6, "a copy of slice 2's spike".** Slice 2's server will be written against the pre-6c `src/`. By slice 3's start,
   `src/` carries 6c's intent log, 5b's vocabulary v1 and bodies, and K1's v2. Slice 1 needed a dedicated port onto
   5a's `Simulation` (#68). Week 1 has no port line.
2. **§3.8's "about 1 ms per tick (measured on slice 1's simulation)".** It is measured on a `src/` from before 5b's
   bodies and K1's kinematics law. Week 1 re-measures it, which is right, but N6 and the rest's wall time depend on
   it.
3. **§9's Maxim line citations** and the fold record's `Sim._effective` (W6) are pinned to today's trees.

Failure scenario: K1 merges in, say, three months. Slice 3's session copies a slice 2 spike that no longer runs on
`main`'s `src/`. It spends week 1 porting, and the time-box (S3-7, "never extend") forces cuts before the question
gets its scene. Or it builds from a plan whose cited mechanisms moved, with no review round to catch them.

Suggestion (unverified): add to S3-2 that, at the start, the plan is rechecked in one delta round against slice 2's
verdict, `bodies.md`, K1 and Maxim's `main` at that time before code begins. Add "port the copy onto `main`'s
`src/`" to week 1, or say the time-box starts after the port.

### D3 SHOULD-FIX, `docs/plans/slice3.md::§3.9, §3.2, §3.4`: by its own start condition, slice 3 builds a second body beside 5b's merged one

§3.9 lists divergences from `sem_stimuli.md` §3.1 and says step 5b reads nothing from the slice. Under ruling 2,
5b's code (bodies, the actor table, and whatever `bodies.md` freezes for the core node and body radiation, which the
5b brief's input 5 names) is merged before slice 3 starts. The spike then runs on a `src/` that has a body, and adds
its own held core, skin and hand nodes and glycogen stores on top. The divergence list compares against the wrong
owner: by then the owner of the body contract is `bodies.md`.

Failure scenario: the slice's skin and hand nodes conflict with 5b's core node and radiation closed forms, for
example over which node fire radiation lands on. The verdict's "what Phase 5's body should take" (§8) is then
measured on a model that neither 5b nor Phase 5 will run, and the week-1 closed forms duplicate tests 5b already
ships.

Suggestion (unverified): say in §3.9 that slice 3 reads 5b's merged body where it covers a need, and lists its
divergences from `bodies.md` as well as `sem_stimuli.md` §3.1. Leave the decision to the re-entry check (D2).

### D4 SHOULD-FIX, `docs/plans/slice3.md::§3.8, §5, §4 week 1`: hours-long rests make every full-shift test minutes long, and the gate cost isn't stated

§3.8: an hour of world takes about 36 s of wall time. Water bites at rest only after about 8 h (0.8 L at about
0.1 L/h, §3.3). `L` lasts "about half a day" (§3.2). So a meaningful rest is several hours, and a three-rest shift
covers about a day of world time: 24 × 36 s ≈ 14 minutes of unpaced stepping. This is arithmetic on the plan's own
figures; I didn't run anything. §5 requires "a shift's log replays bit-identically" and "a replay under two hash
seeds agrees". Week 1's exit is "a scripted shift" plus a replay. Only week 2's fixture says "on test data". On the
plan's numbers, each full-shift test costs on the order of 15 minutes. The spike's tests sit in `main`'s gate (§6),
the gate on the mini runs in about two minutes, and CLAUDE.md requires anything over a few seconds to be marked
`slow` behind a tier variable.

In playtests, the same figure adds about 15 minutes of resting screens per counted session in week 4. N6 measures
that but has no bar for it.

Failure scenario: week 1's replay tests make the gate tens of minutes slower for every session on the repo until
the spike is deleted. Or they're marked slow and never run in the default gate, so the replay guarantee is checked
only at the hand-off.

Suggestion (unverified): state in §5 that gate tests use test data with short rests (as week 2 already does), and
that the full-length shift replay runs in a slow tier. Give N6 the rest's wall time as a number the owner accepts
before week 4.

### D5 NIT, `docs/plans/slice3.md::§4 week 4`: "a fresh player in at least one (ruling R7)" miscites R7, and a shortfall rule is missing

R7 rules that the first fresh player plays *slice 2*. It says nothing about slice 3. Cite O112 (fresh players once
an objective exists), or the owner's answer to §10 Q1. The week-4 row also doesn't say that a missing fresh player
or a missing session is reported as a shortfall, never filled by owner sessions without a ruling. Booking a fresh
player is the one lead time a single week can't absorb. Trigger: the next fold.

### D6 NIT, `docs/plans/slice3.md::§3.2, §7`: fatigue is likely unexposed at faithful size, yet `M` isn't on the cut list

`M` holds about 6.8 MJ. At 1.2 kW, emptying it takes about 94 minutes of continuous Overdrive, or about 54 strikes
at 126 kJ each. Slice 1's highest free-play rate was 13.1 s per minute, and `M` refills from `L` during rests.
Fatigue will probably score *untested* under N0. It still costs a store, the "wall", refusals with reasons, and a
week-1 exit ("Overdrive empties `M`"). The cut list offers four cuts and not this one, which is likely among the
cheapest with the least evidence at stake. This is arithmetic only; the warning band isn't stated, so it's
unverified. Trigger: the next fold, or week 3's scripted shift.

## Counts

Round 1 status: 5 fixed (S1, S2, S4, S5, S6), 3 open (S3, S8, S9), 0 deferred, 0 rejected.
New: **0 BLOCKER, 4 SHOULD-FIX (D1 to D4), 2 NIT (D5, D6).**

S8 and D1 to D4 each need words in a plan with 10 to spare. The fold that answers them has to cut first. §9 is the
obvious source (S8).
