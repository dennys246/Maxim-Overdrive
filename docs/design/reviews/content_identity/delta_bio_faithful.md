Scope: the delta round on content identity's fold, `git diff d34b0e1..92c2a0e` on `phase1/content-identity-review`
(`ip_and_licensing.md` §6, `boundaries.md` §6.2–§6.3, the checklist's "Content identity" and step 7 sections, 6c's
brief, the roadmap, O137, lesson 60, the README's fold table and open items). Lens: Bio-faithful integration.

# Content identity, delta round: Bio-faithful integration

Read beyond the diff, only to check the fold's claims: `docs/code_review.md` ("Design reviews"),
`src/simcore/adapters/sem/bridge.py` (`Port`, `FrameSource`, `to_maxim_entity`), `src/simcore/core/applier.py::Outcome`,
`src/simcore/core/imagination.py` (`_named`, `parse`), `src/simcore/core/frames.py::Observation`,
`sem_stimuli.md` §7.4, `sim_core.md` §6, `npcs_and_sem.md` "Parse failures and guest text" and "Memory provenance
(O14 gate 5)", O14's record, `tile_and_client.md` §2.1, the checklist's "The agent line's PR".

Ran (read-only):
- `_named('vex_made_this')` and `_named('crate made by Vex')` in this worktree's venv: both accepted unchanged, so
  lesson 60's example passes the region and identity-key rules.
- Read the installed, locked pymaxim 1.3.5 (`.venv`, not Maxim's origin/main): `embodiment/tool_bridge.py` names
  tools `{entity.name}_{affordance}` and describes them as "Read the {sensor} sensor on {entity.name}" and "Execute …
  on {entity.name}"; `embodiment/sem.py::Entity.full_path` is built from names. So the LLM of an agent bound to an
  entity reads its name. That confirms the mechanism lesson 60 relies on.
- `grep -rn to_maxim_entity src spikes`: no caller in `src/` or `spikes/`; tests and `scripts/lint_gates.py` only.

## Status of round 1's findings (read from the tree at 92c2a0e)

| Id | Status | Reason |
|---|---|---|
| BF1 | fixed | The false claim ("an NPC learns who made something only by perceiving the act") is gone. §6 item 6 now says the name is perceived, its creator chose it, and it is text under O14's gates. The ANALOG part of BF1 is not tagged; it is carried as BD3 below, a NIT. |
| BF2 | fixed | The leak scan moved to the content store step (checklist, "The content store step", the store bullet), the step that creates the values, with a plant ("planting one turns it red"). It can now fail. |
| BF3 | fixed | Item 6 cites `sem_stimuli.md` §7.4 (perceivability's owner, default false) and names `Observation`; item 4 says "never perceivable"; the checklist asks the registry to flag them. `sim_core.md` §6 allows keyed tables in the registry, so the flag has a home. No second never-perceivable list is created. One surface is still missing; see BD1. |
| BF4 | deferred | Trigger: `phase1/agents`. Reason: the purge is that step's types and Phase 4's behaviour (O14 gate 5); its checklist already requires "taint from every guest-string channel and its clearing by `purge`", and imagined-object labels are a guest-string channel (`npcs_and_sem.md`, "Parse failures and guest text"). O137's ruling 4 (creator is a `body_key`, not the session-scoped `actor_id`) changes what that step must solve: the purge keys on actor, session id and host index, so `phase1/agents` must derive the session from `body_key` through the log's `join` records, or add it. That is a mechanism for that step, not a contract change here. |
| BF5 | deferred | Trigger: the agent line, before an NPC imagines; first run Maxim's teardown tagging and search its `docs/plans/` and `DECISIONS.md`, then decide on a Phase 3 item. Reason: whether the embedded build runs `ImaginationTrigger` or the teardown hook is not established, and CLAUDE.md requires a run and a search before an ask. The deferral only holds if the trigger can fire; today it lives only in the review README (BD4). |
| BF6 | rejected | Accepted the author's reason: item 2's heading, "a record per placement", scopes the word in §6. Residual risk is low and noted in BD3's context (item 6 puts "provenance" one sentence from O14, whose gate 5 is memory provenance). |

## New findings (text the fold added)

### BD1 SHOULD-FIX: the never-a-percept rule and its leak scan miss the membrane's other input, the action's outcome

**Anchor:** `ip_and_licensing.md::§6 item 6` ("No SEM row, entity field, sensor or `Observation` carries a `SpecId`
or provenance"); `checklists.md::Content identity`, the content store step's store bullet ("a leak scan finds no spec
id or provenance field on any SEM row, entity, sensor or `Observation` member").

**Defect.** The membrane has two inputs: the frame view (`FrameSource`, `Observation`) and the `Port`, whose
`submit(region, action)` returns an `applier.Outcome` (`affordance`, `params`, `success`, `error`, `effects`, `code`,
`field`). Downstream, `npcs_and_sem.md` ("Receipts have two projections") gives `settle`, Maxim's credit and learning
path, the full receipt. Item 6's list and the scan's list name neither `Outcome` nor the receipt. The content store
step is the step that makes a placement's `SpecId` and provenance record, and the obvious thing for an `imagine`
outcome or receipt to report is "placed as `v0:…`", or a provenance-derived refusal. Item 2's priority rule also
invites it: "of two placements in one tick, priority goes to the earlier", and a refusal reason that cites the other
placement's creator would carry provenance.

**Failure scenario.** The content store step (or step 7, which "sends the ids") adds the computed `SpecId` to the
`imagine` receipt's `effects` for the client's convenience. The scan, which walks SEM rows, entities, sensors and
`Observation` members, stays green. Once NPCs imagine (agent line), `settle` receives the id: a perfect predictor of
the object's content, and the Kamin blocking `sem_stimuli.md` §6.4 records. A refusal saying "already placed by
`<body_key>`" tells the NPC who made something without perceiving it, the exact claim item 6 exists to keep.

**Fix (unverified):** add the action's outcome and receipt (`Outcome`, the receipt `settle` gets) to item 6's list,
and to the scan's surfaces with its own plant.

### BD2 SHOULD-FIX: lesson 60 states as present fact a perception path that has no caller

**Anchor:** `docs/lessons/60-a-creator-chosen-name-is-a-percept-that-carries-identity.md` ("passes the region name
unchanged as the Maxim `Entity`'s name, which every NPC perceives. A crate named `vex_made_this` tells everyone who
made it").

**Defect.** Two overstatements in an evidence record that later pushbacks will cite. (1) `to_maxim_entity` has no
caller on the shipped path (tests and `lint_gates.py` only) and Phase 1 has no NPCs, so no NPC perceives any name
today. (2) Even when wired, an agent reads an entity's name through the tools it is bound to (pymaxim 1.3.5
`tool_bridge.py`: tool names `{entity.name}_{affordance}`, descriptions "on {entity.name}"), so it is NPCs bound to
that entity, not every NPC. The mechanism is right (verified above); the scope is not. CLAUDE.md asks that a claim
about what works be measured on the shipped path, and that the lesson's evidence cite Maxim by version when it
depends on Maxim's behaviour; the lesson cites no Maxim version.

**Failure scenario.** A later pushback or design cites lesson 60 as "every NPC perceives region names" to argue for
a global name scrub, or a reader takes the leak as live and spends effort on a path that does not exist yet, while
the real future surface (the bound entity's tools) is unnamed.

**Fix (verified for the facts, by the reads above):** "would read … through the tools of the entity it is bound to
(pymaxim 1.3.5 `embodiment/tool_bridge.py`); `to_maxim_entity` has no shipped caller yet".

### BD3 NIT: the name channel is placed under gates that don't govern attribution, and its divergence stays untagged

**Anchor:** `ip_and_licensing.md::§6 item 6` ("that channel is text, under `npcs_and_sem.md` O14's gates").

**Defect.** O14's gates govern guest sessions: prompt injection through guest text (`player_text`), and purge by
speaker. They say nothing about attribution, and nothing about names chosen by the host player or, later, by an NPC,
which are not guest text. So the sentence reads as if the channel were governed, when the attribution it carries is
simply accepted. Accepting it can be bio-faithful: a maker's mark on an object is a real percept. But the bridge
hands the name to a bound agent with no visibility, distance or light condition, so it is a label known without
being seen, an ANALOG divergence that `boundaries.md` §4.4 and `npcs_and_sem.md` §7.1 still don't list (BF1's
second half).

**Failure scenario.** An agent-line author reads item 6 as "names are handled by O14" and adds nothing; an NPC in a
dark room knows a crate is `vex_made_this` without any light reaching it.

**Fix (unverified):** say the attribution a name carries is accepted, and tag "entity name known without being
perceived" ANALOG at its owner. Trigger if left: the SEM 5a half, where the membrane's entity naming is settled.

### BD4 SHOULD-FIX: BF5's deferral has no trigger that fires

**Anchor:** `reviews/content_identity/README.md::Open items outside this step's files` (BF5); the absence of any line
for it in `checklists.md::The agent line's PR` or `roadmap.md`.

**Defect.** The other deferrals in that list trigger on events whose owners read review READMEs (the third planning
session's sweep) or are already covered by a checklist line (BF4, by the guest-string taint test). BF5 triggers on
"the agent line, before an NPC imagines", and nothing on that line's checklist or in the roadmap's Phase 3 mentions
Maxim's `tag_imagined_links`, `decay_imagined_links` or `register_ephemeral(provenance="imagined")`. A deferral the
trigger's owner never sees is a silent drop, which CLAUDE.md's honesty rule and O25's `deferred` definition forbid.

**Failure scenario.** The agent line enables imagination for NPCs; Maxim's teardown tags every causal link whose
signature contains an imagined object's name as imagined and halves it (read at Maxim origin/main 2fa8a2f61 in round
1, not run), so lessons from real fires on NPC-imagined crates, and on any object whose name contains that
substring, count half. Nobody checked, because the item lived in this README.

**Fix (unverified):** one bullet in "The agent line's PR": before an NPC imagines, run Maxim's teardown tagging on
an imagined-then-placed entity, search Maxim's plans and `DECISIONS.md`, and file a Phase 3 item if it discounts a
world-real object.

## Lesson 60 against the code

- `imagination.parse` keeps the creator's name after `_named` (the region rule, then `identity_key`): confirmed by
  reading and by the two `_named` calls above.
- `bridge.to_maxim_entity` passes the region verbatim as `Entity(region, …)`: confirmed (`bridge.py:239-245`).
- The agent reads the name: confirmed at pymaxim 1.3.5 through tool names and descriptions; not on any shipped path
  yet (BD2).
- The consequence (host metadata out of percepts by rule and scan, the name as text) matches item 6, minus BD1's
  surface and BD3's tag.

## Summary

| Id | Severity | Label |
|---|---|---|
| BD1 | SHOULD-FIX | item 6 and the leak scan omit the `Port`'s `Outcome` and `settle`'s receipt, the membrane's second input |
| BD2 | SHOULD-FIX | lesson 60 says "every NPC perceives" a name path with no shipped caller, and cites no Maxim version |
| BD3 | NIT | O14's gates don't govern attribution or non-guest names; "name known without being seen" is untagged ANALOG |
| BD4 | SHOULD-FIX | BF5's deferral lives only in the README; the agent line's checklist never sees it |

No BLOCKER: none of these changes 6c's header or a contract another module already builds against. Round 1:
BF1, BF2, BF3 fixed; BF4, BF5 deferred (BF5 conditional on BD4); BF6 rejected.
