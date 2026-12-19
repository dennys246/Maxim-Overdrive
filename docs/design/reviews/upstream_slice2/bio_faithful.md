# OD-C21 to OD-C23 upstream drafts: Bio-faithful integration review, round 1

**Subject:** the uncommitted tree of `phase3/upstream-slice2` against `origin/main` `e48e5176`, saved before the fold as
`.worktrees/_durable/upstream_slice2/round1_tree.patch` (no commit existed yet: signing waited its turn). **Maxim
read:** `origin/main` `2f6aeb16`, a read-only clone. A subagent's report, kept as returned, with only layout changed.
**Counts:** 1 BLOCKER, 5 SHOULD-FIX, 5 NIT.

**Checked and true:** the archived `realtime_refinement_plan.md` quote and its exclusion (lines 183–206);
`user_patience` and `user_engagement_drift` absent; `PerceivedAuthorityTracker` called only by its test;
`social_referencing.md` PROPOSED and Roy-1 "designed, unrun"; the ablation archived in place with an unfireable
trigger, and `body_state_prompt_enabled` off by default; `auto_sense` fires on percept ticks only, and
`persona_prompt` is free text; E4's numbers (n = 6, 4.67 against 3.33, default flipped off) and the ~845 LOC audit;
#1288's rule (owner, 2026-10-14) and #1796 open as an owner decision; the `PLANNING_CORRECTIONS` text,
`decision_provenance`'s trigger and C5 being content-free; session 6's numbers in `session5.md` (lines 77–90) and the
session 1 correction (`session1_forensics.md`). Issue searches (theory of mind, user model, refuse, decline, persona,
acting coach, other agent) turned up nothing that duplicates any of the three asks.

## BLOCKER

**B1. `legible_refusal_DRAFT.md::§1`, first bullet ("A turn with no act is an error or a marker, never a choice").**
False at `2f6aeb16`. The docstring of `runtime/loop_intake.py::accept_llm_proposal` (`declined_is_failure`) records an
owner decision of 2026-11-24 (#1743): on the deliberation path, an action-less answer is "a turn deliberately
declined, dropped with no retry". `_record_declined_turn`'s own docstring says "the deliberation's declined turns".
What is true is narrower: no shipped loop runs that branch, and a decline carries no type, no reason and no addressee.
*Failure scenario:* Maxim's owner answers "decided 2026-11-24"; Q1 reads as a duplicate of a recorded decision, and
the draft's B22 search loses credibility on its central claim. OD-C23's roadmap row inherits the error. *Fix
(verified by reading `loop_intake.py` 337–360 and 522–528; #1743 closed 2026-11-28):* cite #1743's decision, turn Q1
into a question to it, and reword the row.

## SHOULD-FIX

**S1. `other_agent_model_DRAFT.md::§3 Q3` and `§1` (`PerceivedAuthorityTracker`).** The draft treats the docstring's
three consumers as an unrecorded false claim. `docs/plans/archive/cleanup_wave.md` ("Deferred (intentionally)")
records all three as deferred: the NAc hook "once we settle on which valence signal to use"; prompt-assembler
injection and FearAgent weighting both "Pending B1". The draft also misses `archive/agent_permissions_plan.md`. The
real #1686-class claim is `docs/user/dm-campaigns.md:175`. *Failure scenario:* the owner points to the recorded
deferral, and Q3 reads as a search miss. *Fix (verified by grep and read):* cite the deferral, ask whether its trigger
has come and gone, and name the user doc as the false claim.

**S2. `other_agent_model_DRAFT.md::§1 Searched` (scope).** The search left out `docs/experiments` and missed Exp 61,
shared fear (EARNED), carried by hivemind bundle transfer. Its bio-faithful review
(`docs/experiments/rationale/exp61-shared-fear/bio-faithful.md`) names observational fear and calls its control arm
"the observer that saw the situation without the conspecific's distress", the perception of another's state Q2 asks
for. Maxim's stance: value moves between agents by transfer, not by perceiving the other. *Failure scenario:* Q2 asks
"one mechanism or two" without engaging the mechanism Maxim already uses, and the owner sends it back. *Fix (verified
by grep):* add Exp 61 to the found list; ask whether perceiving a conspecific's distress is the missing input. (The
report wrote T1-11/T1-14; the author's check found Exp 61 is T1-14 and T1-11 is Exp 56.)

**S3. `speech_from_state_DRAFT.md::§1`, `§2` and `docs/lessons/82-*.md` (overclaim).** In session 7, arm C changes
the facts and the instruction together against A (`session7.md` 37–47); no arm isolates the instruction. "Had no
measurable effect (C against A)" and the lesson's "7 of 120 against 6 of 120 without it" present it as one lever;
"the snapshot was the lever for where" is snapshot plus instruction. §1 says the measurements show an output guard
"is not where the lever is", but neither measured a checker; declining one rests on Maxim's band-aid stance.
Biologically speech has an output monitor (Levelt's perceptual loop; unverified, from memory). *Failure scenario:* a
Maxim reviewer spots the confound, and Q2 loses its support. *Fix (verified against `session7.md`):* "with the
snapshot present, adding the instruction did not lower body-state lines"; decline the checker on the stance,
unmeasured; soften the lesson.

**S4. `speech_from_state_DRAFT.md::§1 Searched` (missed mechanism).** The Acting Coach, `prompts/acting_coach.py`
(`_compose_drive_modulation`, `_compose_pain_anticipation`), renders body state into the prompt; they are the
"Layers 2+4" in `body_state_prompt_enabled`'s docstring. Owner decision 2026-12-01 makes its experience sections
PRIVATE; its row T3-11 was DROPPED 2026-08-30; the live `loop_stack_builder.md` wires it; the `memory_hub` docstring
already calls auto-sense "the prompt's body-state carrier". *Failure scenario:* the owner answers "the Acting Coach,
dropped", and Q1 looks unsearched. *Fix (verified by read):* name them and ask Q1 against them.

**S5. `legible_refusal_DRAFT.md::§3 Q2`.** It cites "the game-evidence ruling, `joint_plan_DRAFT.md` JP1", an unfiled
Overdrive draft; Maxim's `DECISIONS.md` has no game-evidence entry, so the trigger can't fire on game evidence yet.
*Failure scenario:* Maxim readers get a link they can't open, and the draft implies a ruling not on Maxim's main.
*Fix (verified by grep):* say the ruling is Overdrive's owner's of 2026-11-26, not in `DECISIONS.md`.

## NIT

- **N1.** `legible_refusal_DRAFT.md::§3 Q3`: Pomerantz 1984 concerns assessments, not requests; Davidson 1984 is apt
  (from memory, not checked online).
- **N2.** `other_agent_model_DRAFT.md::§2`: "could neither help nor choose not to" overclaims; a request naming the
  fire would have tipped the spray. What was missing is help on the player's account, unprompted.
- **N3.** `other_agent_model_DRAFT.md::§3 Q2`: Premack and Woodruff 1978, Frith and Frith 2006 and Baker, Saxe and
  Tenenbaum 2009 look correct from memory; not verified online.
- **N4.** All three drafts: none names its divergence as EARN, ANALOG or OPEN; `bio_faithful_roadmap.md` has no row on
  social cognition, speech grounding or refusal. OD-C21 could propose OPEN.
- **N5.** Outside this lens: `docs/plans/slice2_verdict.md:38` still carries the reading OD-C23 corrects.

**Rows against drafts:** consistent, except OD-C23's row inherits B1 and OD-C22's inherits S3.

**Verdict:** not ready to post. Fold B1 and S1 to S5, then run a delta round on OD-C21, C22 and C23.
