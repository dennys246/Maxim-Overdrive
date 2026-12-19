# Drafts for Maxim

These are drafts written in Maxim Overdrive for Maxim's own process. Nothing in them is built or claimed here, and
nothing here is ever patched into Maxim from this repo (CLAUDE.md, "Keep Maxim untouched"). Each one moves to Maxim
only through Maxim's process:
- **an issue** for a discrete defect, actionable now, with a definite done state;
- **a plan** with a three-lens plan review (Executor, Architecture, Wire integrity) and a three-lens code review per PR;
- **an experiment** with a four-lens design review, a frozen pre-registration and a ledger row.

Game runs never go on Maxim's ledger, until Maxim records the owner's ruling of 2026-11-26 that game evidence may
earn rungs through Maxim's own process ([joint_plan_DRAFT.md](joint_plan_DRAFT.md) §1, link JP1; the entry is
[decisions_entry_game_evidence_DRAFT.md](decisions_entry_game_evidence_DRAFT.md)).

**Maxim tree read:** each draft names the `origin/main` it was read against (first `7084f561`, 2026-11-16); the statuses
below were read at `5bcc2cf0` (2026-11-24). Citations are `file::symbol` where a symbol exists, with line numbers only
as a hint (Maxim's rule: line numbers drift, symbols hold). Re-check against a fresh fetch before filing anything.

**Ids.** Everything Overdrive proposes carries an `OD-` prefix (`OD-A3`, `OD-X1`), because Maxim already uses `T1`,
`T2` (1.4.0 release thresholds), `E1`–`E3` (experiments), `S0`–`S6` (#1361's slices), `B1`–`B4` (the floor chain) and
`A1`/`A2` (1.3.3's NAc audit). Maxim may reassign them when it accepts an item.

## What goes where

| Draft | Venue | Overdrive roadmap ids | Status |
|---|---|---|---|
| [issues_now_DRAFT.md](issues_now_DRAFT.md) | two issues | OD-I1, OD-I2 | the roadmap's Issues now rows (O76) |
| [embeddable_agent_DRAFT.md](embeddable_agent_DRAFT.md) | plan | OD-A10 to OD-A12, OD-A14, OD-A15, OD-A17, OD-A18, OD-I3 | Maxim's candidates A1, A4, A5, B1, B2 (`overdrive_refactor_candidates.md`); no plan; OD-I3: the roadmap's row |
| [world_clock_release_DRAFT.md](world_clock_release_DRAFT.md) | two plans: A-pre (own clock) and A-post (with 1.3.6) | OD-A1 to OD-A8 | A-pre: Maxim's `world_clock_a_pre.md` (#1787, merged); A-post after the fence; nothing in a release |
| [default_network_stepped_DRAFT.md](default_network_stepped_DRAFT.md) | plan, coordinated with #1263's remainder | OD-A9 | not filed; A-post |
| [propose_settle_amendment_DRAFT.md](propose_settle_amendment_DRAFT.md) | amendment to `tool_failure_credit.md` (#1200) | OD-A16 | in cand. B2 (#1150), open; after #1200 |
| [time_sense_DRAFT.md](time_sense_DRAFT.md) | plan, plus two experiment drafts (OD-X1, OD-X2) | OD-B8 to OD-B13 | not filed; tier B |
| [sem_breaking_change_plan_DRAFT.md](sem_breaking_change_plan_DRAFT.md) | plan (SEM refinement, additive in 1.x) | OD-C1 to OD-C10 | not filed; tier C |
| [hybrid_1_5_line_DRAFT.md](hybrid_1_5_line_DRAFT.md) | Overdrive's contribution to Maxim's hybrid arbitration line | OD-H1 to OD-H4 | not filed; OD-H2 is cand. C2 |
| [decisions_entry_DRAFT.md](decisions_entry_DRAFT.md) | a `DECISIONS.md` entry for Maxim's owner | none | not filed; its question answered yes (Maxim's owner, 2026-11-19) |
| [exp64_cradle_conduct_prereg_DRAFT.md](exp64_cradle_conduct_prereg_DRAFT.md) | experiment (Exp 64) | Phase 4 exit | not filed |
| [person_valence_DRAFT.md](person_valence_DRAFT.md) | questions to GL2c's joint review (`autonomic_layer.md` §3.4, §3.5) | OD-C15 (with OD-C16) | filed: Maxim #1807 (2026-11-25) |
| [person_reid_DRAFT.md](person_reid_DRAFT.md) | questions to `cross_modal_perception_fabric.md` §B (emergent identity) | OD-C16 | filed: Maxim #1810 (2026-11-25) |
| [person_reid_followup_DRAFT.md](person_reid_followup_DRAFT.md) | one comment on #1810: what stays there after #1967, the probe under pixels, places, Q6's evidence | OD-C16 | posted on Maxim #1810, pointers on #1967 and #1971 (2026-12-13) |
| [vision_DRAFT.md](vision_DRAFT.md) | one issue for Maxim's owner: re-key the orienting plan's visual phase, and questions to the plans that own each part; carries #1810 Q2 forward | OD-C18 | filed: Maxim #1967 (2026-12-12), after round 1, its delta and an owner-requested round 3 (no BLOCKER; its folds unreviewed) |
| [mental_map_DRAFT.md](mental_map_DRAFT.md) | one Maxim issue, linked from #1967: questions to the place-map plan (uncommitted) and the retrosplenial plan it extends | OD-C17 | filed: Maxim #1971 (2026-12-12), after round 1, its delta and a final unreviewed fold |
| [joint_plan_DRAFT.md](joint_plan_DRAFT.md) | one dated plan across both repositories | links JP1–JP18: every draft above, line 6's asks and answers, and the probe's results | not filed; one review round and its delta, folded |
| [decisions_entry_game_evidence_DRAFT.md](decisions_entry_game_evidence_DRAFT.md) | a `DECISIONS.md` entry for Maxim's owner, and Overdrive's matching records | JP1 | not filed; the ruling is the owner's (2026-11-26) |
| [affordance_lifecycle_DRAFT.md](affordance_lifecycle_DRAFT.md) | an issue of questions to the plans owning each part, and a bug issue naming Maxim's D86 | OD-C19, OD-I14 | filed: Maxim #1970 and #1969 (2026-12-12) |
| [vital_drift_world_owned_DRAFT.md](vital_drift_world_owned_DRAFT.md) | one issue: the body tick skips world-owned sensors, and two questions to `autonomic_layer.md` §3.3 | OD-C20 | filed 2026-12-14: a comment on #1361, and #1977 |
| [other_agent_model_DRAFT.md](other_agent_model_DRAFT.md) | one issue for Maxim's owner: the archived "no user-model subsystem" stance and its unfireable trigger, and what an agent holds about another | OD-C21 | not filed |
| [speech_from_state_DRAFT.md](speech_from_state_DRAFT.md) | one issue for Maxim's owner: which plan owns the voice's body facts, and the input-side contract | OD-C22 | not filed |
| [legible_refusal_DRAFT.md](legible_refusal_DRAFT.md) | one issue: declining as a typed outcome with its reason; a scope question to C5 and #1796 | OD-C23 | not filed |
| [addressee_DRAFT.md](addressee_DRAFT.md) | one issue: a question to D5's addressed-by-source and #1928's `addressed=`, and a scope question to C5 | OD-C24 | not filed |
| [slice2_asks_probe.md](slice2_asks_probe.md) | an appendix to OD-C21 to OD-C23: the probe and its output, pasted into each issue when posted (relative links and Overdrive paths don't resolve in a Maxim issue: use links to the public repository at a commit). OD-C24 rests on reading a two-line function and has no probe | OD-C21 to OD-C23 | not filed |
| [embeddable_agent_acceptance_DRAFT.md](embeddable_agent_acceptance_DRAFT.md) | a ruling for Maxim's owner: v7's SOUND as the passed review, or the plan into `docs/plans/` | tier A's embeddable rows | ruled (b), O227: a Maxim session carries the plan; not posted |

`sem_breaking_change_plan_DRAFT.md` keeps its file name because other Overdrive documents link to it. Its content is
now an additive SEM refinement plan: under Maxim's own CC3 text, only one change needs a breaking path, and that one
is offered opt-in.

## The one sentence behind all of it

Overdrive needs a Maxim agent that **a host drives**: the host calls it with world time and a frame, it returns what
it wants to do as values, and it never runs a loop, a thread, a clock, a model call or a tool of its own. Today
Maxim's agent owns all of those. The world clock drafts give it the host's time; the embeddable agent draft gives
the host its loop, its model calls, its tools and its storage.
