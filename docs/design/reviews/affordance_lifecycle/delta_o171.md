# Delta review of O171 (`80b007c..52be084`): Architecture and Wire integrity

One reviewer, both lenses, on the commit that records the owner's rulings on step 5b's input 2 as O171. Ran
`scripts/lint_standards.py --base origin/main`: PASS (0 findings); none of the findings below is visible to it.

## Findings

**F1. BLOCKER. `docs/design/decisions/tile_and_client/O171-…md::R3` (and its `client_rendering` wording).**
- **Defect:** the accepted recommendation said `move_to` comes off M1 "to another binding, *or away for the
  player*". O171 drops the second branch: click-to-move "stays a validated player intent on a binding the client
  step chooses", and calls the change one to "T2's binding, not its substance". Removing player click-to-move would
  change T2's substance, and the owner kept that option open.
- **Failure scenario:** the client step reads O171 as ruling that click-to-move must survive, and spends a binding
  on it or refuses to drop it on O171's authority. A record stronger than its source is what O25 exists to stop.
- **Fix (unverified):** restate R3 with both branches, and say that whether T2 changes in substance depends on the
  client step's choice.

**F2. SHOULD-FIX. `O171::R1` against `docs/design/fire_model.md` §5.4; the 5b brief's "What already holds 5b's
contract".**
- **Defect:** R1 puts grabbing and dropping as body acts into 5b, but §5.4, which R1 cites, says "`light`,
  `apply`, `carry`, `drop` and `place` come with item entities and NPC bodies (Phase 4)". O171's `owner_section`
  lists only tile §2–§3 and client §3, and the brief's owner list omits §5.4. R1 also says 5b "designs" the idea,
  leaving build versus design-only open.
- **Failure scenario:** the 5b designer writes grab and drop into `tile_and_client.md` §3 while §5.4 still says
  Phase 4. Two owners disagree.
- **Fix (unverified):** name §5.4 in O171 as the sentence it moves, add it to the brief's list, and say whether
  build versus design was ruled.

**F3. SHOULD-FIX. `O171::R3`'s deferral of `client_rendering.md` §3; roadmap row 8; `docs/plans/checklists.md`.**
- **Defect:** the trigger ("the client step that first sends a held thing's act") lives only in O171; no checklist
  or roadmap row carries it. §3 also binds `kindle` to F, and under T4 `kindle` is a held item's act, so the F row
  goes stale too, unnamed. Meanwhile the `client_rendering` index lists O171 as live with owner section §3, which
  says the opposite.
- **Failure scenario:** step 8 builds its exit script from §3 as it stands (left click `move_to`, F `kindle`)
  without opening O171, and the playtest exercises the old scheme.
- **Fix (unverified):** put the trigger in roadmap row 8 or checklist "Step 8", naming the left-click and F rows.

**F4. NIT. `O171::R3`'s last sentence; the end of `O171::R2`.**
- **Defect:** "an act aimed at the world carries its point, as `kindle` does" is the author's inference (the owner
  said "aimed at the cursor", nothing about the wire), as are R2's "refuses no act as unknown" and "every act … is
  open to whoever holds it". All read as ruled.
- **Failure scenario:** a later wire review treats the point shape as owner-ruled.
- **Fix (unverified):** mark them as the author's reading, as O170 does.

## Other checks

- **Rulings dropped:** none; the one overstatement is F1.
- **Restated contracts:** none restated; the brief repeats O171's bindings, a decision rather than a design
  contract. No conflict with T4 or DC-S7. The T2 conflict is F1, the §5.4 conflict F2.
- **Stale text:** `affordance_lifecycle_DRAFT.md` line 24 ("not yet ruled"), line 89 (a player's known acts as host
  state, now against R2) and its Phase 4 carry and drop. It was filed as #1970, so an in-place edit would make it
  differ from what was sent, and Maxim's questions are about the agent's side, so Maxim is not misled. Fix
  (unverified): a dated note on OD-C19's row. The roadmap's 5b row still lists "sense as an in-world scanner" while
  5b now declines the sense key (minor). `vertical_slice_verdict.md:74` and O170 are historical and accurate.
- **Record format:** matches T2's cross-listed pattern; the only frontmatter gap is §5.4 (F2).
