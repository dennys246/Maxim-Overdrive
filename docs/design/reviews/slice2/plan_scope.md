# Slice 2 plan review: plan and scope (round 1, 2026-11-25)

Lens: plan and scope (sequencing and cost). Under review: `docs/plans/slice2.md` at `25fae2a`, read against the
roadmap, O79 and O81, next-step briefs 4 and 5, `foundations_plan.md` step 10, `vertical_slice.md`,
`book_to_world.md`, `tile_and_client.md`, `pyproject.toml`, `prepush.sh` and slice 1's notes
(`phase1/slice-week4:docs/design/reviews/slice_week4/playtests.md`, `8302d03`). No network, no code run.

Counts: **2 BLOCKER, 10 SHOULD-FIX, 4 NIT.** My suggestions are marked **Suggestion** and are unverified unless
they say otherwise.

## Summary

Slice 2 is cheap to build and expensive to decide. Slice 1's weeks 2 and 3 and its merge (#25) are all dated
2026-11-21. The binding costs are the owner's time, the serial records queue (1a, then 4 alone, then 5's PR), and
§9, a roadmap rewrite riding on a throwaway plan. Keep slice 2, keep it tiny, freeze its bars after slice 1's
verdict, and move §9 to the lanes that own those files.

## BLOCKERs

### PS-B1, §2 H1: the baseline is not slice 1's free-play numbers, and those numbers aren't final

§2 says the owner held Overdrive at "0.15 to 0.2 s a minute in two sessions", and it sets H1's bar at "above
0.2 s/min", which it calls "the baseline's own spread". `playtests.md` says otherwise:
- Session 1 (0.2 s/min) ran on the old rule, where Overdrive was gated on moving, and the owner "forgot to use
  overdrive" and "didn't understand" it. Session 1's log replays only on `a147467`, so it isn't a baseline for
  today's rules.
- Session 2 was a free playtest on today's rule (on while held). It reached **13.1 s/min**, with 46% of the session
  tripped. §2 leaves it out.
- Session 3's free-play portion gave 0.15 s/min.
- Session 4 hasn't been played. It is the third trusted replay that step 5's exit test requires.

Failure scenario: slice 2's player plays like session 2. H1 "passes" at 13 s/min, and the verdict credits the
objective with a behaviour slice 1 already showed without one. A pre-registration frozen before its
baseline exists breaks the plan's own claim ("from slice 1's numbers") and the CLAUDE.md rule that a bar is derived
from its source's spread and written before the measurement.

**Suggestion:** state that §2's bars freeze in a commit made after slice 1's verdict note is written. Derive them
from sessions 2 to 4, all on today's rules, and report the spread, not the maximum. Sequencing step 2 below does this.

### PS-B2, §1 S2-1 and S2-6: slice 2 has no place in O79's order, and no owner ruling puts it there

O79 (as amended by O81) fixes the order: 1a, then 2 and 3 beside it, then 4 alone, then 5, then 6 (PR 4b). Part (5)
says the planning session that starts when step 5 merges "writes step 6's brief and assigns steps 5b to 9". Slice 2
is none of these. It has no brief in `docs/plans/next_steps/`, no reserved ids and no exit test, and O79(4) says
every step after `v0.1.0` runs from a committed brief that owns its done. S2-1 and S2-6 say only "follows slice 1's
verdict".

Failure scenarios:
1. Step 4's exit test requires zero other open PRs
   (`test "$(gh pr list ... select(.headRefName != "phase1/records-build") ...)" -eq 0`). If this branch opens its
   PR for the design review's record before step 4 merges, step 4 cannot pass. If it is opened during step 4, step 4
   fails at hand-off.
2. The planning session at step 5's merge writes step 6's brief and assigns 5b to 9 without knowing slice 2 exists.
   Slice 2 then starts ad hoc beside step 6, with no ids reserved, and collides with step 6 on record ids and on the
   slice's replay golden (PS-S5).

**Suggestion:** have the owner rule an amendment to O79, as O81 did. The ruling would cover where slice 2 runs (my
proposal: after step 5 merges, beside step 6, in the spike lane), its reserved lesson and backlog ids, and that this
branch opens no PR until step 4 merges. Record the ruling after step 4 merges, in step 4's layout. The planning
session then writes slice 2's brief beside step 6's.

## SHOULD-FIX

### PS-S1, §9: the roadmap change is bigger than the slice and belongs to the lanes that own those files

§9's five roadmap changes aren't needed to build or judge slice 2. Slice 1's risk list warns about exactly this
("The slice becomes a design project", `vertical_slice.md` §9), and the plan has only 641 words of headroom for
folds. The files already have owners: the planning session reconciles the phases (O79(5)), the upstream lane the
Phase 3 rows (O76, O77), and step 4 migrates every record file.

Failure scenario: this branch carries §9's roadmap edits. They conflict with step 4's row, step 5's step 10 row and
the planning reconciliation, and the second branch to merge resolves conflicts in text it doesn't own. That is how
the "five times in one day" cuts in `records_layout.md` §1 happened.

**Suggestion:** cut §9 to one paragraph that hands its five items to the planning session (9.1, 9.2, 9.3 and 9.5)
and to the upstream lane (9.4) as inputs. Keep the owner's words where they already are, in `playtests.md`.

### PS-S2, §9: four of the five items duplicate or contradict existing entries

- **9.1:** `book_to_world.md`'s list already says "Handoff. The book's last page is the game's first turn." What
  9.1 adds there is the AI premise. A "premise section ahead of the phases" doesn't fit a roadmap that is "ordered
  by dependency", and the repo has no game-design document to hold it. Deciding where the premise lives is an open
  question for the owner, not a roadmap edit.
- **9.2:** Phase 5 already holds "Hacking is a `target_effect` on another body's sensors". Phase 5 also says
  Overdrive is "paid for in pain" (twice: the Overdrive bullet and action energy). D28 and slice 1 pay it in heat
  debt, and 9.2 says "paid in heat". The roadmap already contradicts D28, and 9.2 would add a third wording instead
  of resolving the first two.
- **9.3:** this extends Phase 5's "Action energy and homeostasis" (a metabolic store, fatigue, hunger, "do NPCs
  regulate"). It should be an edit to that bullet, not a new item.
- **9.5:** this overlaps Phase 8's "More tiles and a world map". It also has a natural trigger the plan doesn't
  name: D27's clinic, the second authored space, "after the exit passes and before Phase 4". `tile_and_client.md`
  is frozen at v3 (5,387 words), and "an existing design document doesn't grow", so its seam contract can't be
  added there as §9.5 proposes.

Failure scenario: Overdrive ends up defined three ways, and the next design inherits whichever it reads first.

### PS-S3, §9.2 and §9.5: both change the architecture, and the plan doesn't say they need a design review

Two items are architecture-level:
- A motherboard as an SEM entity whose components another agent controls, with reach set by network, is a new
  embodiment relation. It touches the SEM types the bridge mirrors and may need a Maxim change.
- "Two stitched tiles must give the outcome one tile of their union gives" is a verification-class contract on
  every law and field, Phase 2's convection and zones among them.

CLAUDE.md requires that a design which changes the architecture is reviewed before code, on its design document,
with Bio-faithful integration as a lens. §9 presents both as roadmap entries only.

Failure scenario: a later session reads 9.2 as decided and builds a motherboard entity in a spike, skipping the
design review and the Maxim search.

**Suggestion:** each roadmap row names its design document, its design review (Bio-faithful included) and its
trigger: the Phase 5 design for 9.2, and before the clinic is authored (D27) for 9.5.

### PS-S4, §9.4: owned by the upstream lane, and blocked on Phase 4; the proposed baseline won't survive

- Phase 3 rows belong to the upstream lane (O76, O77) and take `OD-` ids; this branch has none reserved.
- The required search reads Maxim's `origin/main`, which needs a fetch and the owner's go-ahead.
- The "baseline" ties a Maxim experiment to a throwaway spike's file, deleted at step 10's close ("nothing
  graduates by copy", `vertical_slice.md` §2).
- No real Maxim agent runs before tier A's subset (O6, O15a, O29): "after mid-2027 at the earliest".
- Game runs never go on Maxim's ledger: they can be pushback evidence, but the experiment runs under Maxim's
  pre-registration.

Failure scenario: by the time Phase 4's NPCs exist, the row's baseline has been deleted.

**Suggestion:** the upstream lane's next run does the search and writes the row. The row's trigger is Phase 4's
first real NPC. If a baseline is wanted, the value table is frozen into the row's own draft in
`docs/maxim_upstream/`, not cited from the spike.

### PS-S5, §6: the reuse question leaves out the gate cost, and both options touch files outside `spikes/`

Slice 1 is in `main`'s gate:
- `pyproject.toml` has `testpaths = ["tests", "spikes/slice/tests"]`.
- `prepush.sh` runs ruff over `spikes/slice`.
- `5_slice_week4.md` says an engine change that moves the slice's replay turns `main` red.

A copy to `spikes/slice2/` needs `pyproject.toml` and `prepush.sh` edits (a tooling test requires every tests
directory to be listed) and a second replay golden that step 6 (PR 4b, which changes the intent log and frame 0)
must keep current: a cost on the main line. Extending in place keeps one golden but moves step 10's close to slice
2's end, which the plan doesn't say.

Failure scenario: "copy" is chosen; PR 4b rebuilds two goldens, and `spikes/slice/` is deleted at step 10's close
while slice 2 imports from it, or is never deleted.

**Suggestion (unverified):** extend in place and tag slice 1's verdict commit. Slice 1 already has the precedent:
session 1's log replays only on `a147467`, and the verdict quotes MATCHES on a named commit. State that step 10's
close and its deletion move to slice 2's verdict, so the planning session schedules it.

### PS-S6, §2 and §8: who plays, and the owner-time bill

The plan doesn't say who plays. Slice 1 departed from §7's three players because the owner wouldn't show it
"without a game objective" (`playtests.md`, Players). Slice 2 is that objective. If the owner plays all three
sessions, the designer of the dilemma answers H2's "what were you trying to save, and why?", and H3's "a line, then
a change of course" is read from a player who knows the AI's value table. That is the plan's main validity risk,
and it is also the plan's main cost: every session, every review, every ruling and every merge goes through one
person.

Rough owner bill (my estimate, not measured): this fold and about five rulings, one build review, three or four play
sittings, the verdict, and §9's rulings in the planning PR, all between 18 December and early January.

**Suggestion:** require at least one session by a player new to the design, as `vertical_slice.md` §7 planned. If
the owner rules otherwise, record it and report H2 as a designer self-report.

### PS-S7, §1: owner ideas are recorded as owner decisions

S2-2 and S2-5 read "owner, 2026-11-24", and S2-4's "scientist with body modifications" is cited the same way.
`playtests.md` calls the first form of the idea "not a decision". The refined form says the novel "will likely" end
with the ASI, and calls the alley scenario "a first test". It records none of this as a ruling. S2-4's
on-while-held rule is a genuine ruling.

Failure scenario: later sessions treat S2-2 and S2-5 as settled and don't challenge them, the overstatement O25
exists to stop.

**Suggestion:** mark S2-2, S2-5 and S2-4's premise half "proposed (from the owner's idea, 2026-11-24)" until the
owner rules in this review's fold.

### PS-S8, §3.5 and §2 H3: H3 rests on a voice slice 1 found weak, and the schedule doesn't fix it

Session 3's notes describe the answers as "fast but weak". The model parrots the player, contradicts what the
vendor did, loops, and once wrote the player's line. One cause is named: each question reaches the prompt twice.
Slice 2 adds a second speaker on the same single voice worker, and slice 1 already recorded that queueing is "not
bounded". Neither the schedule (§4) nor the cut list (§7) mentions this.

Failure scenario: H3 comes back null from a known prompt bug, and the verdict concludes the minds don't matter.

**Suggestion:** put the duplicated-question fix in week 2, with a measured before-and-after on a fixed set of
prompts. State that two speakers share one worker, and add a queueing bar to H4.

### PS-S9, §1 S2-6 and §4: the time-box measures the wrong resource, from a start date the plan doesn't control

- Building is not the constraint. Slice 1's weeks 2 and 3 were built and merged in one day, and three playtests
  and a check run took one evening.
- The real start isn't "the day slice 1's verdict merges". Under O81 the verdict merges with step 5's PR, which
  opens only after step 4. Step 4 runs only after step 1a, and step 1a is still on its RL14 status-check folds.
- Three weeks from about 18 December runs through the holidays.

Failure scenario: step 4 slips into January and slice 2 waits on records work it doesn't need, or the clock starts
18 December and "never extend" cuts scope for want of a playtester over the holidays.

**Suggestion:** state the time-box as a fixed end date plus a count of owner sittings (for example, three
playtests and one tuning sitting). Start it when the verdict note is written and the O79 amendment is ruled, not
when the PR merges. The spike writes no record file until its own end, as O81's pattern allows.

### PS-S10, §8: say what slice 2 does not gate

VS5 holds Phase 2's crate and rungs 6.2 to 6.4 until slice 1's verdict. Slice 1's verdict question 2 sets the fire
ladder's stopping rung. Slice 2 asks again "what physics the dilemma lacked" and lists smoke, convection and
collapse as possible "verdict findings".

Failure scenario: a reader takes slice 2's verdict as VS5's input, and the crate stays parked another time-box.

**Suggestion:** one sentence in §8: slice 2 gates nothing in Phases 1 and 2. Its physics findings become rows
against their Phase 2 fields, and Phase 1's exit (the slab) and step 6 proceed on slice 1's verdict alone.

## NITs

- **PS-N1, §9.1, the public repo.** The repository is public. The novel's ending and the protagonist are
  rights-reserved story (`ASSETS_LICENSE.md`). They are in `playtests.md`, which isn't on `origin` yet, and they
  would become public with step 5's PR or this one. Ask the owner before either goes up.
- **PS-N2, step 10's row.** `foundations_plan.md`'s step 10 row ("the slice ... then clinic") will need slice 2
  added to it, and that plan is at its 2,500-word budget (`records_layout.md` §1). The edit needs cuts somewhere
  else.
- **PS-N3, §7.** The cut list's floor ("the fire, the wall, the room, the rack and one AI act") still asks H1 to H3
  at once. If every hypothesis comes back null, the verdict can't say which piece was missing. Consider ordering
  the cuts so a floor run can still separate H1 and H2 from H3.
- **PS-N4, §1 ids.** After step 4, decisions are one file each and may carry slug ids (`records_layout.md` §2 and
  §5). Choose S2's id form once step 4's layout is final.

## Recommended sequence (Suggestion)

| # | When | Branch | Produces |
|---|---|---|---|
| 1 | now | `phase1/slice-week4` (step 5, existing) | Session 4 in free play. The verdict note, including H1's real spread (sessions 2 to 4). The PR stays unopened until step 4 merges (O81). The owner rules on PS-N1 |
| 2 | now, beside step 1a | `phase1/slice2-design` (this branch) | This review's folds to §1 to §8 only. §9 cut to a hand-off paragraph. Bars left unfrozen. No PR until step 4 merges (PS-B2) |
| 3 | after slice 1's verdict note | same branch | §2's bars frozen from the verdict's numbers in their own commit, and the owner's go or no-go on slice 2 (open question 1) |
| 4 | when step 4 merges | step 5's PR, then this branch's PR | Step 5 merges first. This PR records the owner's O79 amendment (slice 2's slot and ids) in step 4's layout |
| 5 | when step 5 merges | the planning session (O79(5)) | Step 6's brief, and `next_steps/<n>_slice2.md` with an exit test. The roadmap reconciled with 9.1, 9.2, 9.3 and 9.5 as rows with owners and triggers (no designs). Phase 5's pain-or-heat wording resolved. Step 10's row (with cuts) |
| 6 | the upstream lane's next run | `phase3/upstream-sync-<n>` | The Maxim `origin/main` search on how Maxim values external entities (owner go-ahead to fetch), and the 9.4 row with its `OD-` id, triggered on Phase 4's first real NPC |
| 7 | beside step 6 | `phase1/slice2` | Slice 1's verdict commit tagged. `spikes/slice/` extended in place. The build, one review round, three playtests (one player new to the design), the verdict, then step 10's deletion |
| 8 | the triggers in step 5's rows | design branches | The reach design (Phase 5, Bio-faithful lens, a Maxim search). The tile seam design (before the clinic, D27). The needs economy (the Phase 5 design) |

Trade-off: in the spike lane beside step 6, with PS-S10 stated, slice 2 delays neither Phase 1's exit nor the fire
ladder. It costs owner time over the holidays and a golden PR 4b must keep current. Worth it: Phase 4's NPCs are
more than six months out, steps 6 to 9 need engineering more than playtests, and "no objective" is what stops the
owner showing the game to anyone. That holds only if slice 2 stays a slice and §9 leaves it.
