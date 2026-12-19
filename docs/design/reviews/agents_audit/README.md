# The agents audit's review

The review of `audit.md`, the cut it proposes, and this branch's state edits (`docs/plans/checklists.md`, "The agent
line's PR"; `docs/roadmap.md`'s Agents row and OD-I15; O223; lesson 83). Lenses, from
`docs/plans/next_steps/agent_line.md`: Executor, Architecture, Bio-faithful integration, and Concurrency and lanes.
Each reader works independently and reports verbatim in `round1_<lens>.md`. Reviewers, not the author, set each
finding's status (O25).

## The stop rule (`docs/plans/next_steps/rules.md`, written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).

The briefs for the parts the owner approves are written after round 1's folds and the owner's ruling on the cut. The
delta round reads the folds and the briefs together, as one diff.

## Outside the brief's file list

- `docs/plans/foundations_plan.md` gains one token, `OD-I15`, in its "Not in it yet" list:
  `tests/test_check_plan.py::test_the_real_plan_passes` requires every Phase 3 id in the roadmap to appear there, and
  OD-I15 is the Phase 3 item the brief's scope 2 lets this step add for BF5.
- Round 1's reviewers read two things outside their briefs: the Bio-faithful reader read the upstream drafts session's
  uncommitted files in its worktree, and the author then ran `git status` there. Nothing was changed, nothing here
  rests on what was read, and the session was told through the coordinator (2026-12-19).

## The delta round (2026-12-19)

Four readers (`delta_<lens>.md`) read the folds and the eight briefs as one diff. They set round 1's statuses and found
no BLOCKER: 16 new SHOULD-FIX and 15 NITs across the lenses. The author folded each one or recorded why not, in
`fold.md`. Under the stop rule no round follows, so those folds are unreviewed. Two needed files outside this branch's
list (`7_protocol.md`'s log rule and `5b_code.md:12`). No branch in flight changes either file (the coordinator
checked), so both are folded here, one paragraph each. The inference fold session takes the three contract changes that
pymaxim 1.3.5 forces on the inference designs (coordinator, 2026-12-19).
