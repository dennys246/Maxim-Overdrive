# Delta round, Bio-faithful integration: affordance lifecycle fold

Reader: Bio-faithful integration lens. Tree: worktree `affordance-lifecycle`, staged, uncommitted (read with
`git diff --cached origin/main` and the fold's core diff). Maxim read only at `2247994bd` via `git show` / `git grep`;
nothing run. Proposed fixes are **unverified** (paper only).

**Round-1 statuses:** fixed 14, open 1 (BF-S2), deferred 0, rejected 0.
**New findings in fold text:** BLOCKER 0, SHOULD-FIX 3, NIT 2.

## Status of round-1 findings (set by this reader, from the tree)

| Finding | Status | Read in the tree |
|---|---|---|
| BF-1 | fixed | L4 is a question to `grounding.md` GL4/GL5, asks for no kind-keyed credit, and §2 quotes the thesis ("become similar by what they do to the body", G13, G21) and the archived plan's handoff. Residual G19 gap raised as D-S3. |
| BF-2 | fixed | L3 goes to `autonomic_layer.md` GL2b and `thalamic_relay.md` GL3; the 0.2 DRIVE touch-burn, #1161 and Exp 42's dependence are named; provenance is asked for; `sem_motor_binding.md` dropped. Verified: GL2b "not started" (`autonomic_layer.md` l.3); GL3.B3 is the thermal dual-track fan-out needing GL2b's `NociceptorSpec`. Residual wording as D-N1. |
| BF-3 | fixed | L1 now limits the list **and its contents**, `sense(name)` and name targeting, "each listed fact itself a percept", and bars `context` instantiation in a host-owned world. |
| BF-S1 | fixed | L1 to L6 each carry a tag. Two tags misread the vocabulary (D-S1, D-S2); those are new text. |
| BF-S2 | **open** | The Reachy claim is gone from §1 and L6 rules out a host action label (B-13). But §3 still says, for every body, "The host owns the world's facts: what is in range **and in sight**", while O170 says the lifecycle is for every Maxim body and lesson 70's consequence routes discovery through sight (O159, OD-C18), i.e. Maxim's own vision. On a robot, and in Overdrive once sight lands, what is in sight is a perception output on the agent side, not a host fact. Failure: Maxim's owner reads §3 as asking every body to have a host-supplied visible set, which a Reachy has no producer for, and which in Overdrive would bypass OD-C18. L1's ANALOG tag half-addresses this; §3 does not. |
| BF-S3 | fixed | L6 routed to grounding's observational framing (verified `grounding.md` l.224, Olsson & Phelps 2007) and the `sem_entity_ownership.md` rule (quote verified, l.22); correspondence and action recognition named; foreign-advice layer dropped. "A thing it can also hold" reconciles with the ownership rule (the act is the held thing's, not another body's). |
| BF-S4 | fixed | L1 routes to `sense_tool_registry.md` and `passive_sense_discovery.md`; §2 cites both plus `sem_entity_ownership.md` and `sem_tool_discovery.md`. Status lines checked ("1.0 MVP SHIPPED ... grayscale-visibility"; "zero code"). |
| BF-S5 | fixed | §2: "value persists, availability does not"; L5: known once a use had a sensed consequence, "not a mechanical success", citing `deferred/credit_on_progress_not_execution.md` (exists). |
| BF-S6 | fixed | L1 and L2 each carry "Argues against" naming the design; L1 asks default vs opt-in. |
| BF-S7 | fixed | L7 cites E7's move to GL4 (a forward model, not chunking) and `find_programs_for_entity`; asks who owns chunking rather than placing it in the cerebellum. |
| BF-N1 | fixed | §2: "Cluster-keyed fear carries across bodies; biases do not"; lesson 70 no longer overstates. |
| BF-N2 | fixed | Moot: the kind-field sentence left with L4's rewrite. |
| BF-N3 | fixed | "to verify before filing" kept; L5 tags the declared hidden list ANALOG for Gibson's relational affordance. |
| BF-N4 | fixed | §6 finding 2 and its "Done when" cover the shared `try`. |
| BF-N5 | fixed | The "no EARNED row changes apparatus" sentence is removed; L1's owner question now states the opt-in/default trade-off and L3 asks about Exp 42. |

## New findings (fold-added or fold-changed text only)

### D-S1 (SHOULD-FIX). L1's tag misuses ANALOG
`affordance_lifecycle_DRAFT.md::§4 L1` *Divergence*: "a host-supplied perceived set is ANALOG **until** a receptor
delivers it (sight: Overdrive OD-C18)".
*Evidence (2247994bd).* `bio_faithful_roadmap.md` l.12–15: "**ANALOG** — deliberate engineering analog; implementing
the biology is NOT a goal (the tag documents the divergence forever; revisiting requires a new argument)";
"**EARN** — we intend to implement the missing mechanism; trigger + target listed."
*Failure scenario.* A divergence with a named path to the biology and a trigger is EARN by Maxim's own definition. Filed
as ANALOG, Maxim records host-supplied perception as a permanent, never-revisited analog; when OD-C18 sight lands,
moving discovery onto it "requires a new argument" instead of being the planned trigger. The tag also contradicts
lesson 70's consequence (discovery "through sight (O159), never a scene list").
*Fix (unverified).* EARN, target "perceived set produced by a receptor (sight)", trigger OD-C18 / Maxim #1967's ruling;
or ANALOG for the game host only, with the robot case EARN. Maxim's owner picks; the draft should not pre-tag it ANALOG.

### D-S2 (SHOULD-FIX). L2 says "none added" while delivering "held" as a host flag, not through a sensed channel
`::§4 L2` *Divergence*: "none added; it removes an unsensed decision"; lesson 70's bold claim ("come from the host").
*Defect.* L2 moves the decision from Maxim's bridge to the host, which is right for authority, but the agent still
receives "held by this part" as a symbolic fact, not as touch or proprioception at the gripping part. That is the same
kind of divergence L1 tags (a host-supplied fact standing in for a percept), left untagged here. Maxim already has the
receiving channel: `thalamic_relay.md`'s `mechano_proprio` track ("touch, proprioception", l.253, carrying SEM
`self_effect` deltas on touch/position sensors), and L3 already asks for per-part contact readings (OD-C10).
*Failure scenario.* L2 lands as a direct "held/released" call that regenerates tools; holding is then known to the agent
without ever being felt, so a grasp that slips, or an object that is hot or heavy while held, has no sensed signature,
and GL5 or L5 evidence built on "held" rests on an oracle. Round 1 called holding "a sensed body state"; the fold makes
it a delivered state and says nothing diverges.
*Fix (unverified).* Tag it (ANALOG for the authority hand-off, or EARN with "grasp felt on `mechano_proprio` at the
part" as target and GL3's track slices as trigger), and add `thalamic_relay.md` as a co-owner question in L2.

### D-S3 (SHOULD-FIX). L4's evidence offer misses G19 and G13's design requirement
`::§4 L4`: "is a held tool a GL5 item, and may a game body be evidence"; "things whose consequences agree or differ".
*Evidence (2247994bd).* `grounding.md` G19: "The GL5 claim (T1-5's successor) lives in the **cradle** ... Minecraft
remains a consequence-prediction arm", and l.759 records it **Decided**. G13: GL5 needs "authored items whose sensed
readings and consequences **disagree**", gated against "a no-learning sensed-similarity baseline".
*Failure scenario.* "Search Maxim before proposing": the second question already has a recorded answer, uncited, so
Maxim's review returns it as asked-and-answered, or reads an argument against G19 that is never made. And the offer as
worded ("consequences agree or differ") does not say Overdrive's held things would separate sensed readings from
consequences, the property that makes an item usable for acquired equivalence; without it the offer cannot be judged.
*Fix (unverified).* Cite G19 and either ask for a game body as a supplementary arm (consistent with the owner's
"game evidence counts for Maxim rungs via its process"), or argue against G19 with evidence; state whether Overdrive's
held things can be authored with readings and consequences that disagree (G13).

### D-N1 (NIT). L3's tag and provenance wording
`::§4 L3`. (a) Tagged OPEN, but the grounding line already intends the mechanism: GL3.B3 is "the thermal dual-track
fan-out ... needs GL2b's `NociceptorSpec`" (`grounding.md` l.26–28). The open part is Exp 42's dependence, not whether
to build it; EARN with GL3.B3 as trigger reads truer. (b) "neither narrated nor `apparatus`, so a burn can teach"
implies narrated writes can't teach; G6 credits them "at a **declared discount**". The live decision is the one
`thalamic_relay.md` l.47/§11 leaves open: whether to add `declared` / `reported` at GL3.B1. Name that question; a
host-measured contact is the case `reported` exists for. Note also l.1145: provenance kinds are oracle labels, so a
`reported` stamp must not be cited as learned source monitoring.

### D-N2 (NIT). L1's "limited to what the agent perceived" excludes memory
`::§4 L1`. `sense_tool_registry.md`'s shipped grayscale visibility lists inactive SEM tools the agent has learned bias
for, tagged "[not in current location]" (l.30, l.38). That is memory, which is bio-faithful. As worded, L1 would scope
it out too. Say "perceived now, or remembered from perceiving", and leave grayscale visibility outside L1's limit.

## Checked and sound in the fold

- Owners are right: `grounding.md` (ACTIVE) for transfer; `autonomic_layer.md` GL2b + `thalamic_relay.md` GL3 for felt
  contact; `sense_tool_registry.md` + `passive_sense_discovery.md` (whose revive trigger and "ambient channel
  (thalamic relay)" framing fit L1) for discovery; `intrinsic_motivation_1_3.md` (deferred, "Revive when: a 1.4 rung
  names the gap") is a fair owner question for L5, asked as "new scope or the revive", not asserted.
- L5 and L6 tags (ANALOG for a declared hidden list; OPEN for action recognition) fit the vocabulary.
- L4's ANALOG for naming by instance matches grounding's "the word embedding stays, as the innate prior".
- §1's ruled body-act model (`strike`, `kindle` never `crate.kindle`) keeps Overdrive off the
  `<entity>_<affordance>` path GL5 controls; L4 says so.
- O170 records the owner's direction as a direction on a non-ruled idea; the 5b brief and roadmap rows say "not a
  ruling".
