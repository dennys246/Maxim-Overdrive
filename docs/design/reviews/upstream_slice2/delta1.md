# OD-C21 to OD-C24 upstream drafts: delta round 1 (Bio-faithful integration and Architecture)

**Subject:** the staged tree later committed as `b16f35a1`, compared with round 1's pre-fold tree
(`.worktrees/_durable/upstream_slice2/round1_tree.patch` against `round2_tree.patch`). **Maxim read:** `2f6aeb16`, a
read-only clone; issues #1361, #1743, #1845 and #1928 read with `gh`, and searches for addressed, embeddable and
AgentHome. A subagent's report, kept as returned, with only layout changed. **Counts:** 1 BLOCKER, 3 SHOULD-FIX, 5 NIT.

## Round 1 statuses (the reviewer's, from the tree)

| Finding | Status | Note |
|---|---|---|
| B1 | fixed | §1 leads with #1743's decision; Q1 is a question to it. The fold added a new error beside it (D1). |
| S1 | fixed | `cleanup_wave.md` 87–89, `agent_permissions_plan.md` and `dm-campaigns.md:174` cited correctly. |
| S2 | fixed | Exp 61 is T1-14; the "conspecific's distress" quote is accurate. |
| S3 | fixed | Draft and lesson 82 name the confound; the slug still overclaims (N-a). |
| S4 | fixed | The coach's layers 2 and 4, T3-11, `loop_stack_builder.md` and "the prompt's body-state carrier" check out. |
| S5 | fixed | |
| N1 | fixed | Davidson 1984 only. |
| N2 | fixed | |
| N3 | rejected, reason accepted | Standard citations; C21 Q2 should label them unreviewed, as C23 does. |
| N4 | rejected, reason accepted | A divergence class is Maxim's call. |
| N5 | rejected, reason accepted on a condition | The hand-off must tell the owner `slice2_verdict.md:38` carries the corrected reading. |
| A1 | fixed | The pointer is now stale (N-b). |
| A2 | fixed | OD-C24 and `addressee_DRAFT.md`; #1928 correctly described as the seam. |
| A3 | fixed | |
| A4 | fixed | Links in a posted issue need care (N-c). |
| A5, A6, A7 | fixed | |
| A8 | rejected, reason accepted | The coordinator holds the neighbouring ids. |
| A9 | deferred, accepted | Trigger: the slice 3 re-check's lesson lands. |
| A10 | fixed | |

## BLOCKER

**D1. `legible_refusal_DRAFT.md::§1` (first bullet), `§3 Q1` and `roadmap.md::OD-C23`: "on §2's path it is a planning
failure, retried with a correction".** True only with planning liveness on, which is opt-in:
`loop_intake.py::accept_llm_proposal`'s docstring (345–352) says the AUT and the CLI run with it off and "both callers
drop the answer alike"; `agent_loop.py:896` and `bootstrap.py:1151` default `planning_liveness` to False ("Bugs ledger
D13 — OPT-IN"); the correction is reached only on the `elif _planning_liveness_on` branch (467–487). On every default
path a no-action answer is dropped with no retry and, on a fresh input's turn, records the same `_deliberation_noop`
marker an error or a stale drop records. *Failure scenario:* Maxim's owner replies that §2 corrects only under D13, and
Q1's second half asks for what ships. *Fix (verified by reading the lines above):* say so, which makes the ask stronger
(a decline can't be told from a failure); reword Q1 and the row; label the probe's corrections "liveness on".

## SHOULD-FIX

**D2. `O227-*.md`: the ruling can't be traced to (b).** Its only evidence is "Agreed overall with your
recommendations", and no file recommends (b). *Fix (unverified):* quote the words naming (b), or mark the reading as the
author's.

**D3. `embeddable_agent_acceptance_DRAFT.md`, "no plan file":** "embeddable" hits HANDLE in
`deferred/reachy_app_maxim_seams.md` (revived 2026-10-18) and `maxim_ui.md`'s HANDLE row. *Failure scenario:* the Maxim
session builds the plan without reconciling it with HANDLE, and two embedding seams land. *Fix (verified by grep and
reading):* cite both and say how A4 and `AgentHome` relate.

**D4. "A mutual wait" and O227: no trigger tracks the handover.** *Fix (unverified):* the upstream lane's next run checks
that the plan is in Maxim's `docs/plans/` and item 3 is updated.

## NIT

- **N-a.** Lesson 82's slug still says "twice"; only E4 is clean.
- **N-b.** `legible_refusal_DRAFT.md::§4` and OD-C23's row route addressing to lesson 79; OD-C24 now owns it.
- **N-c.** Relative links and Overdrive paths won't resolve in a Maxim issue; paste the probe, or link the public
  repository at a commit.
- **N-d.** "A mutual wait" still says "a question for the owner"; the note's body still says "Please rule one of".
- **N-e.** `addressee_DRAFT.md` cites no run and the appendix covers C21–C23 only; say so in the README row.

**Checked and true:** OD-C24's claims (`_addresses`, D5 in the docstring, `publish_arrival(addressed: bool)` required,
the 1928 approach, the SOUND stub's sources, push-to-talk, joint attention only as a dropped framing); no duplicate issue;
the cadence (`release_1_3_7.md:15–17`); OD-A1; the mutual wait's quotes and blame; E4's numbers; no personal details.

**Verdict:** not ready to post. Fold D1 and D2 to D4, then a short delta round on `legible_refusal_DRAFT.md`, O227 and
the acceptance note.
