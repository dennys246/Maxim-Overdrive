# The embeddable-agent plan: each side waits on the other (DRAFT)

**Overdrive ids:** tier A's embeddable rows (OD-A10 to OD-A12, OD-A14, OD-A15, OD-A17, OD-A18; `docs/roadmap.md` Phase
3). **Venue:** a ruling for Maxim's owner. **Maxim tree read:** `origin/main` `2f6aeb16` (2026-12-19). **Found by:** the
agent line audit and the slice 3 re-check (2026-12-19), verified by the upstream lane. **Ruled (b)** by the owner,
2026-12-19 (O227): the plan goes into Maxim's `docs/plans/` with its three-lens review, carried by a Maxim session that
cites this note as its evidence. **Not posted, and stays unposted.**

## The message

Overdrive's embeddable-agent plan and Maxim's candidates list each wait on the other, so nothing schedules A4.

- Overdrive's [embeddable_agent_DRAFT.md](embeddable_agent_DRAFT.md) v7 (2026-11-19) records your review of v6 as
  **SOUND** ("The folds carry no conditions"; Overdrive's record is
  `docs/design/reviews/agent_draft_v3/maxim_review_v6.md`) and says: "No Maxim `src/` lands for the contract until
  you accept it."
- `overdrive_refactor_candidates.md` §Order item 3 says: "**A4:** the front gate passed (owner, 2026-11-19); built
  once Overdrive's embeddable-agent plan passes review." That line was written on 2026-11-19 (`33c95e91`), the day
  of the v6 verdict, and is unchanged since.
- No embeddable-agent plan is in Maxim's `docs/plans/`. Searched `docs/plans/`, `DECISIONS.md` and the issues for
  embeddable, embedded entry point, host-driven and `AgentHome`. Found: HANDLE, "embeddable persistent-agent handle
  (runtime + the campaign injection + clean stop)", in `deferred/reachy_app_maxim_seams.md` (revived 2026-10-18) and
  `maxim_ui.md`'s HANDLE row: the robot app's and Console's `MaximHandle`, a runtime the handle runs. v7 puts A4's
  constructor on `AgentFactory` "beside `MaximHandle`" (its §1), for an agent the host steps, never one that runs
  itself; the plan should name HANDLE as its sibling seam, so the two don't fork the stop and save contract. No issue
  was found. So nothing schedules the embedded entry point (A4, Overdrive's OD-A10), the closed roster (OD-A11) or
  `AgentHome` and the host-driven ConceptExtractor thread (OD-A12).

Two rulings were proposed; the owner chose (b) (O227):

- **(a)** v6's SOUND, folded as v7 with the answer to its Q1, is the review item 3 waits for. Item 3 is updated to
  say so, and A4 is scheduled against your cadence (1.3.7 mid-January to 1.4.0 April, `release_1_3_7.md`), under the
  M89 conditions already recorded (no `think`, `Pending` or continuation exposed before the cut).
- **(b)** The plan must enter `docs/plans/` as a sub-plan with the three-lens review `CONTRIBUTING.md` requires before
  its PR. Then name who moves it: Overdrive can supply v7 as the text, and the review is yours.

Either would have ended the wait. Overdrive changes nothing in the meantime: Phase 4's first real NPC waits on A4 and B1
as before.
