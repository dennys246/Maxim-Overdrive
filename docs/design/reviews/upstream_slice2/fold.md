# OD-C21 to OD-C23 upstream drafts: fold of round 1

**Reports:** `bio_faithful.md` (1 BLOCKER, 5 SHOULD-FIX, 5 NIT) and `architecture.md` (4 SHOULD-FIX, 6 NIT), both on
the pre-fold tree (`.worktrees/_durable/upstream_slice2/round1_tree.patch`). **Folded by:** the author, before the
branch's first commit. Every finding was checked against Maxim `2f6aeb16` before it was folded. No issue was opened
or commented on. **Statuses:** none set here; a reviewer sets them (B23). Added after the reviewers read the tree, so
reviewed by neither: `embeddable_agent_acceptance_DRAFT.md`, the OD-A1 row and the cadence update (coordinator
relays from the agent-line audit, verified by the author). After the fold, on the owner's rulings of 2026-12-19 (relayed): OD-C24 and
`addressee_DRAFT.md` (A2's row), the (b) ruling in the acceptance note, and decision O227. These, too, go to the
delta round.

| Finding | What was done |
|---|---|
| B1 | `legible_refusal_DRAFT.md` §1 now leads with #1743's decision (`accept_llm_proposal`'s `declined_is_failure`, owner 2026-11-24): declined on the deliberation path, corrected on §2's, and no shipped loop runs the declined branch; a decline has no type, reason from the decision or addressee. Q1 is a question to that decision. Row OD-C23 reworded. |
| S1 | `other_agent_model_DRAFT.md` §1 cites `cleanup_wave.md`'s deferrals ("Pending B1", the valence signal), `agent_permissions_plan.md` and `docs/user/dm-campaigns.md` as the stated-as-fact claim; Q3 asks whether the deferral's triggers have passed. |
| S2 | Exp 61 (T1-14, EARNED; the report's T1-11 is Exp 56) added to §1's found list with its "conspecific's distress" control; the search terms and `docs/experiments/` added; Q2 asks whether perceiving distress is the input that line lacks. |
| S3 | `speech_from_state_DRAFT.md` §1 declines the checker on Maxim's band-aid stance, stated as unmeasured; §2 says no arm isolates the instruction and that E4 is the clean measurement. Lesson 82 rewritten to match (title, evidence and consequence). Row OD-C22 reworded. Levelt's monitor is not cited (unverified). |
| S4 | §1 names the Acting Coach's layers 2 and 4, T3-11's drop, the private experience sections (2026-12-01), `loop_stack_builder.md`, and the docstring calling auto-sense the carrier; Q1 asks against them. |
| S5 | Q2 says the game-evidence ruling is Overdrive's owner's (2026-11-26) and not in Maxim's `DECISIONS.md`, so it can't fire the trigger yet; the JP1 link is gone. |
| N1 | Davidson 1984 only, labelled unreviewed. |
| N2 | §2: a request naming the fire would have tipped a spray; what was missing is help on the player's account, unasked. |
| N3 | Kept, unverified online, as the report says. |
| N4 | Not folded: naming a divergence class is Maxim's call in its own roadmap; left for the delta round to rule. |
| N5 | Not folded: `slice2_verdict.md` is the owner's merged verdict; the correction is in OD-C23's draft and row, and the verdict's wording is the owner's to amend. |
| A1 | OD-C23's §4 and row: the world delivers speech and shows who heard; whether a listener judges itself addressed is lesson 79's open question, not this item. |
| A2 | Raised with the coordinator (the brief's "leave it" premise was the coordinator's, from slice 2's hand-off). The owner ruled a row: OD-C24, a question to D5 and #1928's `addressed=` and a scope question to C5, with `addressee_DRAFT.md`. |
| A3 | Lesson 46's Phase 3 sentence replaced in place with a pointer to OD-C22 and lesson 82, and an `amended` entry (body 484 to 472 words); the draft says "replaces". |
| A4 | The probe and its output are in `docs/maxim_upstream/slice2_asks_probe.md`, an appendix posted with the drafts; the three drafts cite it. The OD-C12 addition keeps its `_durable` path (see A9). |
| A5 | Row OD-C22 names "lesson 46's input-side contract" instead of restating it. The rule's missing design-document owner predates this branch. |
| A6 | #1796 stays in OD-C23; OD-C22's Q3 points to it. |
| A7 | Q4 asks whether a value on another's welfare belongs in #1807's scope. |
| A8 | Not folded: the coordinator assigned 82 (the one before it to the slice 3 re-check, the one after to the agent-line audit). |
| A9 | The °C and `drive_value > 1.0` reason added to OD-C12's addition, which says it will cite the slice 3 re-check's lesson and keep only the ask once that lands. |
| A10 | Each draft says what slice 2 is; S2-3, R7, H2, O199 and JP1 are glossed or dropped. |

Also: the four new drafts and lesson 82 were rewrapped at 120 columns.

## Fold of delta round 1 (`delta1.md`, on `b16f35a1`)

Folded by the author on top of `b16f35a1`. Statuses: none set here; delta round 2 sets them.

| Finding | What was done |
|---|---|
| D1 | `legible_refusal_DRAFT.md` §1: #1743's decision applies under opt-in planning liveness (D13; off by default in `agent_loop.py` and `bootstrap.py`, off for the AUT and the CLI); with it off, both paths drop a no-action answer and record the marker an error or a stale drop records, so a decline can't be told from a failure. Q1 asks for a decline distinct from an error or a stale drop, and asks §2 only "under planning liveness". Row OD-C23 reworded. The probe appendix says its two corrections are liveness-on only. |
| D2 | O227 quotes the relay's words naming (b) ("Deadlock: (b). …") beside the owner's, and says the owner's own words don't name (b). |
| D3 | The acceptance note cites HANDLE (`reachy_app_maxim_seams.md`, `maxim_ui.md`), says v7 puts A4's constructor "beside `MaximHandle`" for an agent the host steps, and asks the plan to name HANDLE as its sibling seam. |
| D4 | The tier A paragraph adds the trigger: the upstream lane's next run (O77) checks the plan is in Maxim's `docs/plans/` and item 3 says so, or tells the owner the wait is back. |
| N-a | Lesson 82's slug and file renamed to `an-instruction-not-to-say-something-is-not-a-guard`. |
| N-b | OD-C23's §4 and row point to OD-C24. |
| N-c | The README's appendix row says to paste the probe and use links to the public repository at a commit when posting. |
| N-d | "A mutual wait" says "ruled below, not posted"; the note says the owner chose (b). |
| N-e | The README row says OD-C24 rests on reading a two-line function, with no probe. |
| N3 | C21 Q2's citations labelled "Overdrive's reading, unreviewed". |
| N5 | Carried to the hand-off: `slice2_verdict.md:38` still carries the reading OD-C23 corrects; the owner amends it or not. |

**Gate on `b16f35a1`** (mini, 3.14): 1 failed, 9,966 passed, 10 xfailed. The failure was
`tests/test_check_plan.py::test_the_real_plan_passes`: `docs/plans/foundations_plan.md` must list every Phase 3 id,
and OD-C21 to OD-C24 were missing. They are added to its "Not in it yet" list. `scripts/lint_standards.py` doesn't run
that check, so the local lint missed it.

## A9, on its trigger

Lesson 81 (the slice 3 re-check's) landed on main with #180, which fires A9's trigger. OD-C12's thermal addition now
cites lesson 81 for the evidence, probes and control, and keeps the ask, the issue search and why Overdrive's drive is
unaffected. Folded by the author; no reviewer has set its status.
