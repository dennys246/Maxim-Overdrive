# Slice 3 plan: Architecture lens (round 1)

Reviewed: `docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`, one file). I read it against CLAUDE.md,
`docs/code_review.md` (the always-on lenses, "Design reviews"), `docs/roadmap.md` (the premise section, Phases 1, 2,
3 and 5, the next-steps table), `docs/plans/slice2.md` (as on `main`, unfolded), `docs/plans/next_steps/slice2.md`,
`docs/plans/next_steps/5b_bodies_design.md`, `docs/plans/vertical_slice.md` §2–§3.4 and §8,
`docs/design/reviews/slice2/` (`rulings.md`, `physics.md`, `architecture.md`), records O115, O116 and O117,
`docs/design/world_v2.md` §5, §9 and §10, `docs/design/sem_stimuli.md` §0–§3.3, and
`docs/design/research/signals/maxim_senses.md`. Maxim was read only with `git show 1bdae2467:<path>` (that commit is
Maxim's fetched `origin/main` today): `decisions/nac.py:420-428, 665-685` and `runtime/substrate_proposal.py:50-65,
105-120`. Branches: `git branch -a` shows no `phase1/slice2` build branch yet.

Verdict: **not ready to build.** One floor item can't be reached by the player in the scene the plan keeps, and the
citation that would make it reachable contradicts an owner ruling. The rest is fixable on paper.

Counts: **1 BLOCKER, 7 SHOULD-FIX, 4 NIT.** Every fix below is unverified unless it says otherwise.

## BLOCKER

### A1. §3.6, §7, N1: the player can never breathe the room's air

**Location:** `docs/plans/slice3.md::§3.6`, `::§7`, `::§2` (N1).

**Defect.** Air is on the cut list's floor ("air in the room", §7) and is N1's worked example ("leaving the rack's
room to breathe"). Breathing reads "the air of the zone it is in, or the open alley's" (§3.6). But the player has no
way into the room:
- S3-2 keeps slice 2's scene unchanged, and slice 2's door is cut until K1, which lands after step 5b (O115; slice 2's
  brief; §3.6 itself says "without a door (K1) nothing else does").
- The other route §3.6 names, "the wall burned through, slice 2 R3", contradicts the owner's ruling. O117 R3 adopted
  `physics.md`'s R1, R2, R4 and R5 and not R3, and `rulings.md` R3 says "The wall is a barrier, not fuel.
  Burn-through and smoke wait."
- R5's window is "drawn transparent, opaque to R2's ray": not a way in.
- "One the player kindles" inside the room presumes the player is inside.

And the open alley's air is not specified at all, so nothing the player breathes outside changes: §3.6's own number
says the intake carries about 0.7% CO₂ at 100 K excess, and that is the room's intake, not the player's mouth.

**Failure scenario.** Week 1 builds room O₂ and CO₂ with their closed forms (§5) and passes. In the three playtests
the body is always in the alley, so air hunger and hypoxia never fire; N1's example can't occur, and N2's "the
player names the cause of every collapse" can't involve air. The verdict then reports air as "not read", which is a
scene defect read as a readability null. The other path is worse: under the time-box, the builder adds burn-through
or a door to make the floor reachable. Burn-through is an unreviewed reversal of O117 R3. A door is K1, a `src/` step
(O117 R2) that the lane forbids spike code to do.

**Fix (unverified).** Pick one, and say it in the plan:
- (a) Slice 3 waits for K1 and slice 2's door. Then S3-2's "unchanged" is false, and the door is named as a second
  variable.
- (b) Air moves off the floor to a verdict item: "the room's air was unreachable without a door".
- (c) Air is measured where the player stands. That needs a gas at the body in the alley, which is Phase 2's gas
  field (D26) and out of the lane.

Whichever is chosen, delete "the wall burned through, slice 2 R3".

## SHOULD-FIX

### A2. §3.2–§3.5, §8: the chain decides Phase 5 contract questions that `sem_stimuli.md` §3.1 already owns, while 5b's design is running

**Location:** `docs/plans/slice3.md::§3.2`, `::§3.4`, `::§3.5`, `::§8`.

**Defect.** §8 routes the verdict to "what Phase 5's body (step 5b's plant, `docs/design/sem_stimuli.md` §3.1) should
take". But the slice's body contradicts that contract on the very points it tests:

| Slice 3 | The owner's contract |
|---|---|
| "The coolant is body water": cyberware coolant refill draws body water, so "shedding Overdrive's heat by sweating" (§3.2), and "sweat rate drops as you dehydrate" lowers the cyberware's evaporation cap (§3.4) | `sem_stimuli.md` §3.1: sweat is the body plant's evaporative loss at the skin, a controller effector (`sweat_rate`, g/min) that Maxim is to drive (M20, OD-C12). `vertical_slice.md` §3.4: the slice's node is the *cyberware's*, with its own coolant |
| Skin warmed "by the core through a fixed conductance" (§3.5) | §3.1: skin blood flow *is* the skin–core conductance, commanded per body (`skin_blood_flow`) |
| One skin node per body, thresholded for dexterity (§3.5) | §2.3: "Per point, never a mean before a non-linear law"; §3.1: 17 regions, 58 points |
| Overdrive's 1.2 kW drawn from liver glycogen (§3.2, §3.3) | `world_v2.md` §10: Overdrive's cost is heat debt and pain "*beside* the body's energy store"; roadmap Phase 5: a bodily action draws a metabolic store and "Overdrive is spending past it". Whether cyberware runs on the body's glycogen is a fiction and contract question for Phase 5, not ruled |

"The core" in §3.5 is also undefined. The slice's body has only the cyberware node (`vertical_slice.md` §3.4), and §10
Q5 asks separately whether the cyberware should warm the skin.

§3.2 also claims energy conservation as "the link". But slice 1's Overdrive strike delivers 120 kJ to the world for
6 kJ of heat (`vertical_slice.md` §3.4), and speed does ½mv² of drive work. Under the chain, neither is drawn from
`E`. §5's book test ("drawn from `E` equals heat into the cyberware node") would pin that hole as correct.

**Failure scenario.** The verdict reads "the energy–heat–water chain made needs move the mission (N1 passed)".
Step 5b's design, which is on paper now (O115) and owns the plant through `sem_stimuli.md` §3.1, is asked to "take
the chain". But the chain's central link, that cyberware coolant is sweat set by the world, contradicts the frozen
effector contract. So either the finding doesn't transfer, or someone edits §3.1 to match a spike. The lane rule is
"Nothing graduates by copy" (`vertical_slice.md` §2). A spike result framed as Phase 5 guidance is how a copy
graduates without the word "copy".

**Fix (unverified).**
1. Add a short paragraph to §3.2 saying the slice's body is a stand-in, not a candidate for `sem_stimuli.md` §3.1, and
   list the divergences above.
2. Change §8 so that any finding for Phase 5 goes to step 5b as a proposed contract edit to §3.1, in place, through
   5b's review. Never "take" it.
3. Define "the core" in §3.5, or remove it.
4. Either draw the strike's and the drive work's energy from `E`, or narrow §3.2's conservation claim and §5's test to
   what they cover.

### A3. S3-2: "one variable" is not true of the plan as written

**Location:** `docs/plans/slice3.md::§1` (S3-2), `::§3.1`, `::§3.8`, `::§2` (N3).

**Defect.** The preamble says "adds only the body, so the comparison has one variable". The plan also adds:
- a new AI act (the vending machine, §3.1), which changes slice 2's scripted tree and value table;
- night and rain;
- stock in the stall, which changes the stall's stake;
- a session of three scripted drills (§3.8) where slice 2 had one free-play fire.

If A1 is fixed by (a), the door is another variable. N3 is the one bar that compares across slices (Overdrive s/min
against slice 2's lowest session), and the shift structure and the cold change Overdrive's cost and opportunity on
their own.

**Failure scenario.** N3 fails, and the verdict blames the needs for killing Overdrive. The cause could just as well
be the three-drill pacing, or the cold slowing `strike`. The plan can't tell them apart, and its stated design
promised it could.

**Fix (unverified).** Replace "one variable" with the list of changes from slice 2, and say for N3 which of them
confound it. Or hold all but the body fixed in at least one session, which the time-box may not allow.

### A4. S3-4: scaling a store's size is scaling its rate; the rule reads as a general principle

**Location:** `docs/plans/slice3.md::§1` (S3-4), `::§3.3`, `::§3.4`, `::§2` (N5).

**Defect.**
- **Size is rate.** A store scaled by *s* under a faithful drain empties in *s* times the time. What the player feels
  is identical to running that need 1/*s* as fast. "No need runs faster than the world" is true of the code and
  false of the experience, and the plan presents it as a guarantee.
- **The inflows aren't scaled.** S3-4 scales only the store. §3.3 keeps the gut's absorption unscaled, and says
  nothing about an item's energy or a drink's volume. With `E` scaled to a tenth, one faithful sandwich overfills it
  many times, and one drink clears `D`.
- **The rule reads as general.** "One clock. Every rate runs in real time" is written as a principle, beside the
  real one-clock contract (`world_v2.md` §5; the time dial, `world_v2.md` §0 item 2). Phase 5 can later cite it as a
  ruled design rule.

**Failure scenario.**
- **Books.** Tuning sets `E`'s scale to 0.1. Meals then saturate `E` instantly, so hunger never bites twice in a
  shift, and N1 nulls for a tuning artefact. Or the builder scales the items quietly, which the log doesn't record:
  §3.9 logs only "store scale".
- **Precedent.** Phase 5's design cites S3-4 as settled precedent for "scale sizes, not clocks" when it was a slice
  knob.

**Fix (unverified).** Restate S3-4 as a slice tuning rule. Say that a size scale of *s* is equivalent to a rate of
1/*s* and is reported as such (N5). Say the inflows into a scaled store (item energy, drink volume) take the same
scale, logged beside it. And §5's books hold at the scaled values.

### A5. S3-2, S3-7: slice 3 has no place in the roadmap's sequencing, and builds on a slice 2 that hasn't been folded or built

**Location:** `docs/plans/slice3.md::§1` (S3-2, S3-7), preamble.

**Defect.** The next steps are briefed one step at a time from committed briefs written by a planning session (O79,
O113–O118). The third planning session starts when 6c merges (O118). Slice 3 appears in no roadmap row, no next-steps
row and no O-record.

Slice 2 has not started: there is no build branch, and its brief's first commit is to fold R1–R9 into
`slice2.md`, which on `main` still says `src/` is untouched and still has the door. Slice 3 cites slice 2's
folded-but-unwritten content as fact: "slice 2 R1" zone, C7's intake, R2's line of sight, R4's stall, no door. S3-7's
clock starts at slice 2's verdict, so slice 3's start is set by a step no planning session has scheduled it after.

**Failure scenario.** Slice 2's fold changes the room (the fan's intake, the window, the rack's limits), and
slice 3's §3.6 numbers ("about 10 kg of O₂", "about six minutes") and its cut list go stale without anyone owning the
update. Or a session starts slice 3 from this plan with no brief, no reserved ids (O116 asks for them) and no
files-you-may-touch list, outside the step process.

**Fix (unverified).**
- Say that slice 3 is briefed by the planning session after slice 2's verdict (or by the third, if it comes first),
  and that its roadmap row lands then.
- State that §3's numbers are rechecked against `slice2.md` as folded before the brief is written.
- S3-2's trigger should name both slice 2's verdict and that brief.

### A6. §3.1, §3.5, §3.6: "slice 2 R*n*" names two different things

**Location:** `docs/plans/slice3.md::§3.1`, `::§3.5`, `::§3.6`.

**Defect.** Slice 2 has two R-series: the owner's rulings R1–R9 (`rulings.md`, filed as O117) and the physics
lens's recommendations R1–R6 (`physics.md`). Slice 3 uses the bare labels:
- "slice 2 R4" for the stall as fuel is physics R4; rulings R4 is pain.
- "slice 2 R2's line of sight" is physics R2; rulings R2 is the `src/` step.
- "slice 2 R1" cites `physics.md` explicitly, but "slice 2 R3" doesn't.

That ambiguity is how A1's contradiction got written: physics R3 (burn-through) was cited as if O117 had adopted it.

**Failure scenario.** A builder reads "slice 2 R4" as the owner's ruling R4 (pain) and looks for a pain point in the
stall. Or they read "R3" as ruled and build burn-through.

**Fix (unverified).** Cite "O117 R*n*" for rulings and "`physics.md` R*n*" for the lens's recommendations, and only
the ones O117 adopted.

### A7. S3-1, S3-6: an owner ruling on the game's objective lives only in a plan, and S3-6 cites a moved section

**Location:** `docs/plans/slice3.md::§1` (S3-1, S3-6), line 23.

**Defect.**
- **S3-1's owner.** S3-1 is the owner's 2026-12-07 ruling that survival needs sit under the missions. That is a rule
  about the game's objective. Its one owner is the roadmap's premise section ("The game's premise and objective", O117
  R9), not a throwaway slice's plan. The plan says the records are filed "with ids the owner assigns", but not which
  section states the rule, or when.
- **S3-6's citation.** S3-6 cites `slice2.md` §9.3 for the closed scene with numbers. R9 moved §9.3 to roadmap
  Phase 5 ("An economy of needs"), and slice 2's brief shrinks §9 to pointers.

**Failure scenario.**
- **S3-1.** Phase 5's design reads the premise section, finds no rule about survival needs, and designs needs as an
  objective of their own. The owner's ruling sits in `slice3.md`, which no design links to: two homes, or none.
- **S3-6.** After slice 2's fold, S3-6's citation points at a pointer.

**Fix (unverified).** File S3-1 as a decision record with an id the owner assigns (O116), and add one sentence to the
premise section in the same branch, or name the planning session that does. Cite roadmap Phase 5 in S3-6.

### A8. §3.1: the vending machine gives the scripted AI a choice with no listed inputs

**Location:** `docs/plans/slice3.md::§3.1` (the vending machine).

**Defect.** O117 R1 requires that the scripted AI "lists every input it reads (oracle or carried by a named
component), and acts from a closed set". "The AI can feed the player or refuse to" adds an act and a decision but
names neither the input nor the rule. The obvious input, the player's `E` or `D`, is an oracle on a store §3.7 says
is felt, not metered. So the AI would see the player's hunger, which the player can't, or would decide blind.

**Failure scenario.** The builder lets the tree read `D` directly. The AI's refusals then track the player's true
hunger and thirst better than the player can, which changes the N1 and N2 readings in a way the verdict can't
separate from the body's own effect. And it breaks R1's listing rule unannounced.

**Fix (unverified).** Name the dispense rule's inputs (a `say` request mapped to the closed set, per R1; rack heat;
exposure) and say whether any body store is read, as an oracle, in the AI's data file.

## NIT

### A9. §3.7: `E` is metered, so "no meter for what the body only feels" doesn't hold for energy

`docs/plans/slice3.md::§3.7`. The cyberware's panel shows "its fuel supply `E`", which is the body's glycogen
(§3.3). Hunger is therefore both felt and metered, and N2 and N4 read differently for energy than for water and
cold. Say so in §3.7 and in N4's report.

### A10. §3.6, §9: say the zone's gases are evidence, not Phase 2's model, and cite the delivery contract's owner

`docs/plans/slice3.md::§3.6`, `::§9`.
- **§3.6.** Phase 2 owns combustion per zone and its products (D26), and `physics.md`'s closing line says the slice's
  zone "is evidence, never their models". §3.6 adds O₂ and CO₂ to that zone without saying so.
- **§9.** §9 states the delivery path (`world_set_axis` on a drive with `drift_rate: 0`) from the research note. The
  contract owner is `sem_stimuli.md` §3.3 and §4.4; link there.

### A11. §6, §8: no deletion trigger for `spikes/slice2/` or `spikes/slice3/`

`docs/plans/slice3.md::§6`, `::§8`. The lane's rule is that every piece is deleted or rebuilt at the end
(`vertical_slice.md` §2). Slice 1 has its trigger (step 10's close). After slice 3 the gate would carry three spikes,
two of them server copies under the B47 guard. Name when each is deleted.

### A12. Budget

The plan is 2,498 words against 2,500. Every fold above has to cut as much as it adds.

## Checked, nothing found

- **Lane rules.** Apart from A1's door, nothing in §3 needs a `src/` change. The stores, the room's gases, the skin
  node and the fuel-budget stock are all spike state (`vertical_slice.md` §3.3 keeps fire's fuel budget in the
  spike). Eating from the stall's stock changes the spike's fuel budget, not cells, so A-B2's applier problem from
  slice 2 doesn't recur.
- **Gate wiring.** §6's wiring and the `_no_real_pacing` guard match slice 2's brief ("Scope").
- **Agents.** "No Maxim agent runs" agrees with O6 and S2-3.
- **The NPC economy.** S3-6's ordering agrees with roadmap Phase 5's closed scene with numbers.
- **Ids.** The S3-*n* ids don't collide with any record family.
- **Maxim.** §9 proposes no Maxim ask, which agrees with "search before proposing". Its citations `nac.py:425`,
  `nac.py:676-678` and `substrate_proposal.py:53-62` match Maxim `1bdae2467`, which is `origin/main`. Whether entropic
  drives derive a corrective need (`substrate_proposal.py:62-63` says they don't) is the Bio-faithful lens's to weigh.
- **Bars.** The pre-registered bars are playtest bars, not physics or NPC outcome bars, so CLAUDE.md's derivation
  rule binds only N3, and §2 defers N3's derivation until slice 2's numbers exist, before code. That is correct.
- **Personal details.** None in the plan.
