# Slice 3 plan review: plan and scope (round 1, 2026-12-07)

Lens: plan and scope (sequencing and cost), a slice-review lens, not a charter lens. Under review:
`docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`: that one file, 201 lines added).

Evidence read: `CLAUDE.md`; `docs/code_review.md`; `docs/roadmap.md` (premise, Phase 1 row 10, "The next steps after
`v0.1.0`", Phase 5); `docs/plans/next_steps/rules.md`, `slice2.md`, `5b_bodies_design.md`; O112, O115 to O118
(`docs/design/decisions/boundaries/`); `docs/plans/slice2.md` (unfolded, still "draft for review");
`docs/design/reviews/slice2/physics.md` (C7, R1 to R6), `rulings.md`, `plan_scope.md`; `docs/plans/vertical_slice.md`
(VS3); `spikes/slice/data/body.yaml`, `spikes/slice/slice_server/heat_debt.py`; `scripts/records.py::words`.
Commands run: `git log origin/main --oneline -40`, `gh pr list --state all --limit 30`, `git branch -a`, a word count
per section with `len(text.split())`. No Maxim run; this lens doesn't need one.

## Verdict

The plan touches only itself: no `src/`, records or roadmap edit, and it asks the owner for record ids rather than
taking them. The question is a good one, and S3-1's ruling makes it timely. The plan isn't ready to freeze, though,
for two reasons. First, it starts on slice 2's verdict merging, not on what the verdict says, and its central chain
gets no input if slice 2's H1 is null. Second, one of the floor's three stores (air in the room) has no path to fire
in slice 2's scene as the owner ruled it. Behind those come sequencing gaps (no brief, row or ids; an owner ruling
filed nowhere), a "one variable" claim the added scene features break, a water rate that is about six times off, and
a third week that can't hold its tuning and playtests.

Slice 2 isn't built yet: there is no `spikes/slice2/` or `phase1/slice2` branch, `slice2.md` is unfolded and its
time-box is unruled. So slice 3 is at least a month from its first line of code. Most of what this round could fold
will be reopened by slice 2's verdict. That is a cost to the owner's time; S1 below proposes a narrower freeze.

Counts: **2 BLOCKER, 7 SHOULD-FIX, 5 NIT.**

## BLOCKERs

### S1, `docs/plans/slice3.md::§1 S3-2, §1 S3-7, §3.2`: no entry condition on slice 2's verdict, and the chain depends on it

S3-2 starts slice 3 "when slice 2's verdict merges". S3-7 counts from that day. Neither depends on what the verdict
*says*. But §3.2's chain has one input: Overdrive. Energy drains only through `overdrive_w` (§3.3 drops the resting
draw). Water drains only through coolant refill, which follows evaporation, which follows cyberware heat (§3.2,
§3.4). Slice 2 exists to test whether a mission makes the player spend heat (H1). Slice 1's free play gave 0.15 to
0.2 s/min.

Failure scenario: slice 2's verdict reports H1 null (heat still unspent under a mission). Slice 3 starts on schedule
anyway. At 0.2 s/min, a 20-minute shift draws 4 s × 1.2 kW = 4.8 kJ, which is 0.3% of `E`'s 1.7 MJ. Water barely
moves either (S5). N3's bar ("at or above slice 2's lowest free-play session") is then near zero and passes
trivially. N1 and N2 come out null by construction, because the stores never reach a band. The verdict would then
report "needs don't move the mission" when the needs were simply never driven. Three weeks of the owner's play time
would go to a result settled before the slice began.

The same ordering problem affects this review round. §2 already says its comparative bars are written only after
slice 2's verdict. The scene §3 builds on is slice 2's *folded* scene, and that fold hasn't happened (O117: "never
folded"). Folding physics and design findings into §3 now means folding them again once slice 2's verdict and fold
land.

**Suggestion (unverified):** add an entry condition to S3-2: slice 3 starts only if slice 2's verdict shows Overdrive
spent (H1 met, or the owner rules otherwise in light of the verdict). Otherwise slice 3 is re-planned, for example
with a resting draw or exertion so the chain has a second input. Then have this round freeze only §1, §2's question,
and the owner's answers to §10. List §3's mechanisms as items to recheck against slice 2's folded plan and verdict
before the build starts.

### S2, `docs/plans/slice3.md::§3.6, §2 N1, §7`: the floor's air store has no path to fire in slice 2's scene as ruled

The floor (§7) keeps "air in the room". §3.6 gives the room two ways to lose O₂:
1. "the wall burned through, slice 2 R3". The owner's ruling R3 (`reviews/slice2/rulings.md`) adopts `physics.md`'s
   R1, R2, R4 and R5, and says: "The wall is a barrier, not fuel. Burn-through and smoke wait." So the wall can't
   burn through in slice 2, and S3-2 keeps slice 2's scene "unchanged".
2. "one the player kindles". Slice 2's brief cuts the door until K1, and "the room's air loses heat through the fan
   alone" (`next_steps/slice2.md`). As briefed, the room is sealed, so the player can't stand in it, kindle a fire
   in it, or "leave the rack's room to breathe" (N1's own example). §3.6 says "the body reads the air of the zone it
   is in". If the player can't enter the room, that is always the alley.

That leaves the intake. §3.6's own figure is about 0.7% CO₂ at 100 K of excess, against a felt threshold of 3 to 5%,
and §7 cuts the intake's products third anyway.

Failure scenario: a session is played on the floor. The air store never crosses a band. Air contributes no relief
act to N2 and no trade-off to N1, and the floor is two stores, not three. If the build instead adds burn-through or a
doorway so the store can work, that is a scene change S3-2 says won't happen, and a K1-shaped dependency (a toggled
region) that O115 and `kinematics.md` §7.1 keep out of spikes.

**Suggestion (unverified):** decide now, in §1, between (a) dropping air from the floor and moving it to the cut
list, or (b) naming the scene change that lets the player meet room air (a fixed open doorway, with no toggle and no
K1), as an explicit exception to S3-2's "unchanged", with its effect on slice 2's room books. In either case, cite
the owner's R3 correctly.

## SHOULD-FIX

### S3, `docs/plans/slice3.md::§1` (S3-1, the records line): no brief, no roadmap row, no ids, and an owner ruling filed nowhere

O79 (part 4) requires every step after `v0.1.0` to run from a committed brief that owns its done. O118 (1) starts a
third planning session when 6c merges, and that session "reconciles the Phase 1 table" and briefs the next steps.
The next-steps table has no slice 3 row, and O116's blocks give slice 3 no ids. Slice 2's plan review raised the same
gap (its PS-B2), and the fix there was an owner ruling (O115) plus a brief written by the planning session.

S3-1 is an owner ruling dated today ("survival needs sit under the roadmap's missions"). Right now it lives only in a
draft plan on an unmerged branch. The plan doesn't say which session files it, or whether the roadmap's premise
section and Phase 5 ("Action energy and homeostasis") change to state it. Slice 2 shows the cost: its rulings page
said "the plan is folded" and it never was (O117).

Failure scenario: the third planning session briefs the SEM half, 5b's code, step 7 and K1, and doesn't know slice 3
exists. Slice 3 then starts ad hoc with no exit test and no ids, or waits for a fourth planning session. Either way,
S3-1 is lost if this branch is abandoned.

**Suggestion (unverified):** add a sentence saying the third planning session (O118 (1)) briefs slice 3 and files
S3-1, or ask the owner for one decision id now so S3-1 is filed in this PR. Either way, name where the roadmap states
it (the premise section, as a link to the record).

### S4, `docs/plans/slice3.md::§1 S3-2, §3.1, §3.8, §2 N3`: "one variable" is false, and N3's comparison is confounded

The plan's opening says slice 3 "adds only the body, so the comparison has one variable". §3.1 and §3.8 add five
changes that are not the body:
1. **Night air.** It lowers `T_air`, and the cyberware node sheds `h_a·(T − T_air)` (`heat_debt.py`; `h_a_w_k` 4.5).
   That moves slice 1's tuned trip ladder, so Overdrive gets cheaper.
2. **Rain.** It refills coolant at the awning gap.
3. **The vending machine.** It is a new AI action with its own choice (feed or refuse), so the scripted AI's closed
   set changes.
4. **Three drills per shift,** with damage carried from one to the next.
5. **A quiet minute between drills.** It dilutes Overdrive seconds per minute by construction.

Failure scenario: N3 compares slice 3's Overdrive s/min with slice 2's lowest session. The quiet minutes push N3
toward a fail. Night air pushes it toward a pass. A pass or a fail can't be attributed to the needs, so N3, the bar
written to catch the needs killing the core mechanic, measures the scene instead.

**Suggestion (unverified):** either drop "one variable" and say what N3 can and can't attribute, or measure N3 over
drill time only (excluding quiet minutes) and hold `T_air` at slice 2's value unless warmth is built. Also move night
and rain under warmth (see S7).

### S5, `docs/plans/slice3.md::§3.4, §2 N5, §4 week 1`: water's rate is about six times off, and N5 is answerable on paper

§3.4 says the 2% threshold "takes about 45 minutes at slice 1's evaporation cap (0.6 g/s)". But §3.2 raises `D`
through coolant *refill* from the body, not through evaporation. Slice 1's refill out of the puddle is
`coolant_refill_kg_s: 0.0001`, which is 0.1 g/s (`spikes/slice/data/body.yaml`; `heat_debt.py:74`,
`refill = p.puddle_refill_kg_s if in_puddle else p.coolant_refill_kg_s`). Evaporation above 0.1 g/s empties the
30 g coolant reservoir; it doesn't draw on the body. So `D` rises at most at 0.1 g/s: 1% (0.8 L) takes at least
8,000 s (2.2 h), and 2% at least 4.4 h, and that is with the cyberware continuously at its boil point. *Verified* by
reading the data file and the refill line; I did not run the slice.

Energy shows the same thing. §3.3's own numbers already give it: at slice 1's 0.2 s/min, `E` would need a scale of
about 300 to empty in a 20-minute shift.

Cost consequences:
- N5 ("whether energy and water bite within one mission at faithful sizes") is answered now: they don't, by two to
  three orders of magnitude. Week 3's tuning time shouldn't go to rediscovering it.
- Week 1's exit ("a scripted shift with Overdrive empties `E`, raises `D` and trips sooner when dehydrated") can't
  pass without scales chosen in week 1. But §4 puts "tuning (scales first)" in week 3.
- Raising the refill rate instead would move slice 1's tuned ladder (the same concern as §10 Q5).

**Suggestion (unverified):** state the paper answer to N5 in §2, and turn N5 into "the scale each store needed for
N1 and N2". Pick starting scales from the arithmetic before week 1, so week 1's exit is testable. Correct §3.4's rate
to the refill rate.

### S6, `docs/plans/slice3.md::§4 week 3, §1 S3-7`: week 3 can't hold the tuning and three playtests, and the players aren't named

Slice 1's evidence is clear. The build was fast: weeks 1 to 3 merged on 2026-11-21. Its playtests were slow: four
owner sessions ran until 2026-12-04, as a separate step (O81), inside VS3's *four*-week box. Slice 2's brief keeps
"one tuning change per play session". Slice 3's week 3 has to tune about ten values: the scales of `E` and `D`, the
hunger, thirst and cold bands, the dexterity threshold, the CO₂ band, two O₂ bands and the oxygenation lag. Then it
has to run three playtests and write the verdict.

The plan doesn't name the players either. R7 sends the first fresh player to slice 2. O112 returns to fresh players
once an objective exists. N2 ("names the cause of every collapse") is a readability bar, and the owner designed the
cues, so owner sessions say little about it. Fresh players cost scheduling lead time that a one-week window can't
absorb.

Failure scenario: week 3 runs out after tuning. The playtests are owner-only or fewer than three. N1's "two of three"
and N2's "each session" can't be read, and S3-7's "cut scope, never extend" forces the cut list to bite on the
question rather than the scene.

**Suggestion (unverified):** move tuning into week 2 (week 2's owner shift is tuning session 1). Fix starting scales
on paper (S5). Name the players in §1 and when the owner books them. Write in S3-7 that a playtest shortfall is
reported as such, never replaced by owner sessions without a ruling.

### S7, `docs/plans/slice3.md::§7`: the cut list leaves warmth's dependants in, and doesn't reach the real risk

1. Warmth is cut first. But night air and rain (§3.1), whose only purpose in the body is the skin node, stay in, and
   they still change the heat ladder (S4). They should go with warmth.
2. Warmth is the one need that runs at faithful values with no scale (§3.5). Cutting it first leaves a floor made
   only of scaled stores. That is defensible, but the plan should say it is a trade, because it weakens N5's honesty.
3. The floor's "one source" doesn't say which source. If it is the vending machine, the AI's choice stays and the
   stall's food stake (N1's example) goes. If it is the stall, the vending machine is cut second anyway.
4. The floor contains air, which S2 shows can't fire.

**Suggestion (unverified):** cut "warmth, with night and rain" together. Name the floor's source (the stall, since
N1 rests on its stake). Add the air decision from S2.

### S8, `docs/plans/slice3.md` (whole) and `§9`: 2 words of budget left, and §9 is the upstream lane's work

By the repo's count (`len(text.split())`) the plan is **2,498 of 2,500 words**. *Verified:* a per-section count gives
§3 at 1,109 words, §9 at 252 and §10 at 112. Any fold that adds a sentence (S1 to S7 each need one) breaks the budget
unless something is cut in the same fold.

§9 is a Maxim mapping table with line citations at Maxim `1bdae2467`, in a plan where "no Maxim agent runs" (S3-6)
and "nothing here is an ask yet". Slice 2's R9 moved exactly this kind of section out of a slice plan to its owners,
and O77 gives the upstream lane `docs/maxim_upstream/` and Phase 3. Line citations into another repository also go
stale long before slice 3 starts (S1).

Failure scenario: the fold either goes over budget or cuts §2 and §3 content the question needs, to keep a table the
slice never uses.

**Suggestion (unverified):** shrink §9 to two lines ("stores are world-owned, so a Maxim NPC can later feel them
through `world_set_axis`; the verdict's asks go to the upstream lane"), and hand the table to the upstream lane's next
run. That frees about 220 words for the folds.

### S9, `docs/plans/slice3.md::§3.5, §8`: the slice's body model overlaps step 5b's design, which is being written now

§3.5 adds "a skin node per body", warmed "by the core through a fixed conductance", and §8 sends the verdict to
"step 5b's plant". The 5b design brief (running beside step 6, O115) lists among its inputs "body radiation's closed
forms and the core node" (`next_steps/5b_bodies_design.md`, input 5), and freezes a contract in
`docs/design/bodies.md`. 5b's paper design will land months before slice 3's verdict.

Failure scenario: 5b freezes a body thermal contract (core node, skin, radiation) without slice 3's evidence. Slice 3
then builds a second, incompatible skin and core model in a spike, and its verdict arrives as a contract change to a
frozen design, which costs a reopened 5b review instead of an input.

**Suggestion (unverified):** say in §8 which way the dependency runs. Either slice 3's verdict feeds Phase 5 only and
5b's contract is taken as given (slice 3 then reads 5b's core node, if merged, rather than inventing one), or the
owner tells 5b's session that its skin and core contract waits on slice 3. Recommend the first, since 5b's design
doesn't wait.

## NITs

- **N1, `§3.1, §3.5, §3.6`: ambiguous "slice 2 R…" citations.** "slice 2 R4" (stall as fuel object), "R2's line of
  sight" and "R3" are `physics.md`'s R-numbers. In the owner's rulings, which O117 files, R4 is pain, R2 is K1 and R3
  is the physics set. Write "`physics.md` R4" and so on. Trigger: the fold.
- **N2, `§1 S3-6`: stale cite.** `slice2.md` §9.3 shrinks to a pointer in slice 2's own fold (R9). Cite the roadmap's
  Phase 5 "economy of needs" instead. Trigger: slice 2's fold merging.
- **N3, `§3.7`: a breathing sound is a non-code asset.** CLAUDE.md ("Data and assets") requires its source and licence
  to be listed before it is committed. Week 2 should carry that. Trigger: week 2.
- **N4, `§5, §6`: no exit test or files list.** Slice 2's brief has both (a script-checkable exit, `git diff --quiet
  origin/main -- src`, word caps). The plan can leave them to the brief, but should say so. Trigger: slice 3's brief.
- **N5, `§6`: a third copy of the slice server in the gate.** `spikes/slice/`, `spikes/slice2/` and `spikes/slice3/`
  would all sit in `testpaths` and `SPIKE_HOST`, adding gate time and B47 exemptions. Say whether slice 2's copy
  stays gated once slice 3 copies it. *Unverified* (gate time not measured). Trigger: slice 3's brief.

## On §10's questions (this lens only)

- **Q1:** keep S3-2. Folding the body into slice 2 changes a briefed step's scope mid-flight, against its exit test
  and its reserved ids, and loses the comparison. Add S1's entry condition, though.
- **Q2:** within this lens, the shift is right for a three-week spike. Persistence across sessions is a save-format
  and replay question, outside a throwaway.
- **Q6:** no. N3 as written is confounded (S4), and its bar can't be written until slice 2's sessions exist, which §2
  already concedes.
