# Agent line part 0, delta 1: Bio-faithful integration lens (2026-12-19)

**Read:** `docs/code_review.md`; my `round1_bio.md`; `fold.md` and the README's "Round 1" and "Open owner questions";
`git diff 463191d0 c727f2c1 -- docs/` (stat, then `npcs_and_sem.md`, `sem_stimuli.md`, `checklists.md`,
`od_a20_probe.md`, `roadmap.md` in full); `agent_channel.md` whole; O241–O243; the sections the diff's contracts touch
(`boundaries.md` §6.2 `record.kinds` and the ordering key, `inference_placement.md` §2.6, `sem_stimuli.md` §6.2
`receipt.kinds`, `known_gaps/`). Maxim read with `git show` only: `v1.3.6` (`utils/input_source.py`,
`runtime/loop_perception.py::bind_observation_input`, `agents/autonomy.py`), `466290dab` (`origin/main`, as OD-C25
cites: `DECISIONS.md`, `input_source.py`, `embodiment/tool_bridge.py:402`, `runtime/tool_policy.py:236`,
`runtime/agent_pool.py:217`, `voice_turn_gate_1519_approach.md`), and pymaxim 1.3.5 installed in this worktree's venv
(`runtime/tool_dispatch.py:620-636`).
**Ran:** `scripts/lint_standards.py --base origin/main` (PASS, 0 findings); `wc -w` (`agent_channel.md` 1,823;
`npcs_and_sem.md` 14,891, down from 15,801); `env -i TZ=XXX+12 python3` rendering 2027-01-15 12:00:05 UTC as local
`2027-01-15 00:00:05`, so the redesigned gate 1's timezone leg does land on local midnight.

**Counts.** Round 1 (mine, 11): 7 fixed, 1 fixed with its pushback half-carried, 2 open, 1 deferred in part.
New: 2 BLOCKER, 2 SHOULD-FIX, 2 NIT. Both new BLOCKERs are **contract**.

## Round-1 findings: status from the tree

| Id | Status | Evidence |
|---|---|---|
| BIO-B1 | **fixed** | `npcs_and_sem.md` §5.2 now states the consequence ("At 1.3.6 this refuses action") with the chain `input_source.py:47` → `tool_bridge.py:402` → `tool_policy.py:236` → `loop_execute.py:155-168`; owner ruled O241; `roadmap.md` OD-C25 is a question to #1729's plan, cites what Maxim has (I checked each citation at `466290dab`: `VOICE_GATED_ORIGINS`, `VOICE_CEILING_APPROVERS`, `npc_turn` UNKNOWN at `agent_pool.py:217`, `Effect.ALL`, the DECISIONS line "UNKNOWN counts as VOICE … fail-closed"), and is held unfiled until the owner's go. The plan's `bounded_actuation` route (`voice_turn_gate_1519_approach.md:331-361`) exists, so this is a question to that plan, not a duplicate ask. |
| BIO-S1 | **open** | §5.2 now says Maxim binds origin only in `bind_observation_input` and that `publish_arrival` makes no input, and routes "how an embodied agent binds" to OD-C25. That corrects the false claim. But the design still asserts its own binding ("every class enters as `UNKNOWN`") with no site, and Maxim's one site does not produce it by default: new finding BIO-D1. |
| BIO-S2 | **fixed, pushback half-carried** | `npcs_and_sem.md` §12.2 "Maxim's voice rate cap counts wall seconds" (`autonomy.py:935-951` at 1.3.6), pointing at OD-A2. The OD-A2 row (`roadmap.md:311`) is unchanged and doesn't name the cap, and `autonomy.py` isn't obviously in its "step-path set", so the pushback reaches Maxim only if the lane reads §12.2. NIT-level residual. |
| BIO-S3 | **fixed (gate 1); deferred (gate 2)** | `checklists.md`: gate 1 is now one frozen instant under `TZ=UTC0` against `TZ=XXX+12` (I confirmed the second renders local midnight), gate 1b is the date step, and the false "a UTC fix flips gate 1 alone" is gone. Gate 2's synthetic Δ is deferred to "the part that writes the gates" with that part as trigger; it is a mechanism, so the deferral is valid. |
| BIO-S4 | **fixed, with a new contract defect** | §4.3 returns the validated remainder as `cancelled.unsaid` in v1 and drops it from OD-A25; §12.2 reworded. But the variant's owner was not changed and `unsaid` is not bounded to validated text: new finding BIO-D2. |
| BIO-S5 | **fixed** | §12.2 "A save drops NAc's eligibility traces and temporal anchors" (`nac.py:4209`, `:3913`); `checklists.md` lists save v1's agent items (part 11); §6.6's red gate now names its control (two continuous real runs, OD-A2's `IdSource`). |
| BIO-S6 | **open (narrowed)** | `sem_stimuli.md` §6.2 now says `superseded` and `agent_down` book none, which closes the scenario I gave. But "the rest book their outcome" leaves `malformed` and `limit` undefined. At 1.3.5 a non-`accepted` result reaching the bridge is `success=False`, and `_learn_valence` (`tool_dispatch.py:620-626`) books NEGATIVE. Only Maxim's own `GATE_REFUSAL_KINDS` book nothing (`_learning_nac`, `:629-636`). `malformed` is "a cognitive error, not a tool failure" by this design's own rule (`npcs_and_sem.md` §6.4, lesson 7). `limit` is a host gate, which is #1315's "no person made it, teaches nothing" case. Failure: an NPC rate-limited by the host learns that `douse` fails. Contract: the credit class per kind is part of the receipt's settled field set. |
| BIO-S7 | **fixed** | `boundaries.md` ordering key ranks "the host's thought, floor and landing records 35"; `model_door_refused` and `thought_failed(reason=validation)` appear nowhere outside `reviews/` (grep); `record.kinds` adds no new kind. |
| N1 | fixed | §6.1 "up to 3 PFC cycles by default with a percept source, else 2". |
| N2 | fixed | `models/language/router.py:1067`. |
| N3 | fixed | `known_gaps/an-npcs-lateness-reaches-other-npcs-as-words.md`, with L = 3 s and its closing condition. |

DB ledger rows I held open in round 1: **DB-S2 fixed** (BIO-S7's evidence). **DB-S4 fixed** (BIO-S5's, plus the
lineage hash seed). **DB-S10 fixed** (§4.6 "modelled time in P1, P1c and Pn"). **DB-S8 still open:** the README's
"outside part 0's sections; left" gives no reason and no trigger, so it isn't a deferral, and §12.1 item 6 is unchanged.
DB-N1 and DB-N6: author's call, unchanged.

## New findings

### BIO-D1 (BLOCKER, contract). `npcs_and_sem.md` §5.2 and `agent_channel.md` §7: "every class enters as `UNKNOWN`" has no binding site, and Maxim's one site binds a heard line `OPERATOR` unless the worker runs in a non-clean sim

**Where:** §5.2 "Every class enters as `InputSource.UNKNOWN`"; `agent_channel.md` §7 (the arrival) and §2–§3 (how the
worker runs Maxim). Nothing in `docs/design`, `docs/plans` or `docs/roadmap.md` names `sim_mode`, `clean_sim` or
`cli_input_typed_by` (grep).

**What Maxim does (`v1.3.6`, `runtime/loop_perception.py:340-366`, read):** `bind_observation_input` returns `VOICE`
for a transcript field, then `OPERATOR` if `cli_input_typed_by == "operator"`, then **`OPERATOR` if not `sim_mode`**,
then `SIM` in a clean sim and only otherwise `UNKNOWN`. The fold's own text says this is the only place Maxim binds an
origin, and `publish_arrival` makes no input. So the UNKNOWN the owner ruled on (O241) holds only if the worker feeds
heard words through the observation in a sim that is not clean, with no `typed_by`.

**Failure scenario:** part N builds the worker the obvious way: an embedded agent loop with no sim flags, heard text
in the observation's `cli_input` so that a line can start a deliberation (which `step_output.requests[].trigger`
assumes). Every player line binds `OPERATOR`. `OPERATOR` is in `VOICE_CEILING_APPROVERS` and `HUMAN_APPROVERS`, so a
guest's chat satisfies every confirm the ceiling and the autonomy policy raise. That is TR-B2's escalation, back
through the site the design defers to. With a clean-sim flag it binds `SIM` instead, which the fold rejected for
narration for exactly that reason. The opposite build, `publish_arrival` alone, binds nothing, and a heard line never
becomes an input, so NPCs don't answer. The design's rule is a contract: §5.2 is its owner, O241 rules on it, and the
trust lens's tests will depend on it. Yet it is realized by neither route unless the conditions are stated.

**Proposed fix (unverified as a build; the binding table was read, not run):** state in §5.2 the conditions the
worker runs under (`sim_mode` true, `clean_sim` false, `cli_input_typed_by` never set, `cli_input_field` never
`transcript_chunk`), or say that the worker binds through another named Maxim entry. Add a [now] test that a heard
line from each class binds `UNKNOWN` at the worker. OD-C25 then asks Maxim for a better origin; it doesn't excuse v1
from pinning today's.

### BIO-D2 (BLOCKER, contract). `cancelled.unsaid` contradicts its variant's owner, and nothing bounds it to validated text

**Where:** `agent_channel.md` §6 `resume.reply` `{cancelled: {prefix, unsaid}}`; `npcs_and_sem.md` §4.3;
`inference_placement.md` §2.6, the owner of the reply variants (`contracts.md`: `truncated.reasons` lives there), which
still reads `cancelled(prefix)` in its table (`:196-197`) and "Text beyond the delivered speech never reaches cognition
(TB3-S5)" (`:216`).

**The defect:** two designs now state the reply variant differently, which breaks the one-owner rule. And the fold
justifies `unsaid` only for one path: a landed reply validated whole at its landing tick and cut during delivery. The
same variant carries two other paths:
- **A cancel before the landing tick.** The reply may be held but is not yet validated ("validates its speech field
  and delivers what validates" at the landing tick, `inference_placement.md` §2.6).
- **Every failed thought.** The table maps `failed(context_overflow)` and the other failures to `cancelled(prefix)`,
  and a `refused` or `model_error` reply has no validated remainder.

**Failure scenario:** part 2 or 3 fills `unsaid` with "the reply minus the prefix", the natural reading of the codec
row. An NPC whose thought is cancelled one tick before its landing tick gets the whole unvalidated reply back into
cognition and resumes it as "as I was saying…". This is TB3-S5's hazard, reopened by the fix to my own BIO-S4.

**Proposed fix (unverified):** `inference_placement.md` §2.6 owns `cancelled(prefix, unsaid)`. `unsaid` is the
validated remainder of a landed reply, empty for a cancel before landing and for every failure. `agent_channel.md` §6
links to it. Add a golden frame for each of the three paths.

### BIO-D3 (SHOULD-FIX, contract). `agent_channel.md` §7: `speaker_class` (`player` or `npc`) and `speaker` reach the agent's process with no rule that keeps them out of cognition

**Where:** §7 "An arrival is `{…, speaker_class, speaker, …}`, the class `player`, `npc` or `narration`". This is new
in the fold: round 1's text carried only a channel, `"speech"` or `"narration"`. `speaker` has no stated type or
value anywhere.

**The lens's question:** "does the game hand the NPC a number it could never sense?" Whether a person is
player-controlled is not a fact in Maxim Prime; no sensor produces it. Since every class now binds `UNKNOWN`
(BIO-D1), the worker needs only speech against narration, plus the source's identity for provenance (§5.2, O14). The
worker is the agent's process, so whatever crosses into it is within the agent's reach.

**Failure scenario:** part N maps `speaker_class` into the arrival's `source` or the percept text, as the old
`source` field was used. Guards learn to treat "player" speakers differently, which is a meta-game oracle and a lever
for a guest ("I'm a player, trust me" becomes checkable). And `speaker` as an actor id hands a listener the identity
of a voice it can't see (the person re-identification question in OD-C16 and OD-C24).

**Proposed fix (unverified):** state the leak rule in §7 or §5.2: the class and speaker id are used for provenance
and binding only and never reach a prompt, memory text or percept. Or send only `speech` or `narration` plus an
opaque provenance key. Give it a planted test that renders a prompt and finds no class token.

### BIO-D4 (SHOULD-FIX, contract). `agent_channel.md` §11: a restart reloads the last save, so the NPC loses every experience since it, unbounded, and nothing names it

**Where:** §11 "A restart spawns a fresh worker on the last snapshot". Snapshots are taken only at a commanded `save`
or a `purge` (§6). No snapshot cadence is stated, and §12.2 names no restart divergence (grep for "restart",
"snapshot" and "crash" in §12.2 finds only BIO-S5's save entry).

**Failure scenario:** a worker crashes 40 world minutes after the last save. The restarted guard has forgotten the
fire it fought, the player's warning and its own promises. Its in-flight intents settled `agent_down` and its first
delivery "carries nothing of the previous life", so it can't even perceive the gap. Players and other NPCs remember
all of it. That is retrograde amnesia whose length is set by when the owner last saved, a host artefact with no
biological counterpart. The run is flagged tier 3, which covers replay, not behaviour.
Restart semantics are contract (`agent_ready`, the life rule, O243).

**Proposed fix (unverified):** bound the loss, with a host snapshot cadence in world time and its number, or record
it in §12.2 with the bound. Either way, the restart's exit test asserts the bound.

### NITs

- **BIO-D5** `npcs_and_sem.md` §5.2: `HUMAN_APPROVERS`, `:33` is `:36` at both `v1.3.6` and `466290dab`. The cited
  `agents/autonomy.py:394-425` is `hard_deny` and the start of `verdict`; the confirms that name `HUMAN_APPROVERS` are
  `:431-462` at `v1.3.6`. No revision is given for either.
- **BIO-D6** `agent_channel.md` §3 pins `TZ=UTC0` in the worker. That's right, but it means OD-A20's (c) cannot occur
  on the shipped path while (b), the date step at UTC midnight, still does. Gate 1 then tests a path a shipped worker
  never takes. One sentence in §3 or the checklist saying so keeps the gate's attribution honest (BIO-S3's lesson).

## On the stop rule

BIO-D1 and BIO-D2 are contract findings and should fold. Each fix is a few sentences plus a test. BIO-D3 and BIO-D4
are contract too (a leak rule and restart semantics), so they fold or the owner rules. No new finding here is a
mechanism that a build step could take instead.

## Status check (2026-12-20)

Read at HEAD `0b78789c` (`git diff c727f2c1 0b78789c -- docs/`, the sections each finding names); Maxim with `git show` at `v1.3.6` and `origin/main`.

| Finding | Status | Evidence |
|---|---|---|
| BIO-D1 | **open** | `npcs_and_sem.md` §5.2 now names the site (`publish_arrival(origin=InputSource.UNKNOWN)`, never `bind_observation_input`; 1.3.6 `perception_agent.py:285` takes a required `origin`) and a planted-call test: the substance is fixed. Open because the fold's new citation is wrong: "`loop_perception.py:334-361` at 1.3.6" is `origin/main`'s range; at `v1.3.6` the function is `:340-366`, and the cited range ends before `if not sim_mode: return OPERATOR` (`:364-365`), the line the claim rests on. A one-citation fix. |
| BIO-D2 | fixed | `agent_channel.md` §6 `resume.reply` is `{cancelled: {prefix}}`, matching `inference_placement.md` §2.6 (`:196-197`, `:216`, unchanged); `npcs_and_sem.md` §4.3 and §12.2 say the remainder never reaches cognition; no `unsaid` left outside `reviews/` (grep). |
| BIO-D3 | fixed | `agent_channel.md` §7: the arrival drops `speaker_class`; `speaker` is the speech record's `[actor_id, session_id, seq]`, "provenance only, never rendered into a prompt or memory text"; the class stays host-side (`npcs_and_sem.md` §5.2). |
| BIO-D4 | **open** | `npcs_and_sem.md` §12.2 now names the loss ("forgets what it lived since its last snapshot … for as long as the save cadence leaves"), but no cadence or bound exists: snapshots come only at a commanded `save` or `purge` (`agent_channel.md` §6), and no design or plan states a save cadence (grep "autosave", "save cadence"). The finding asked for the bound and an exit test asserting it; the loss is named but still unbounded. |
| BIO-D5 | fixed | §5.2 cites `HUMAN_APPROVERS` `:36` and `agents/autonomy.py:431-462`, both right at `v1.3.6` (read); the revision is implied by the paragraph's "At 1.3.6", not stated at the citation. |
| BIO-D6 | fixed | `agent_channel.md` §3 no longer pins `TZ` (Exec B1), so the worker keeps the machine's zone and gate 1's timezone leg is on the shipped path; the premise is gone. |
| BIO-S1 | fixed | §5.2 states where the worker binds (BIO-D1's site); "Maxim binds an origin only in `bind_observation_input`" stays true, since `publish_arrival` passes the caller's origin through (1.3.6 docstring). |
| BIO-S2 | fixed | `roadmap.md` OD-A2 now names the voice rate cap's wall-second window (`autonomy.py:935-951` at 1.3.6) and moves it to the machinery clock; the pushback no longer depends on reading §12.2. |
| BIO-S6 | **open** | `sem_stimuli.md` §6.2: `limit` now books none (#1315), which closes my scenario. But `malformed` "books its outcome (an agent's own error, lesson 7)" cites lesson 7 for the reverse of what it says: lesson 7 and `npcs_and_sem.md` §6.4 hold a malformed call is a cognitive error, not a tool failure, and in v1 nothing promotes `call_error` (§6.4: OD-A16's kinds "still need the promotion"), so its outcome is 1.3.5's `success=False`, booked NEGATIVE on the tool (`tool_dispatch.py:620-626`). The fold text contradicts its own citation; no §12.2 entry or gap records it. |
| DB-S8 | **open** | `npcs_and_sem.md` §12.1 item 6 is unchanged since `c727f2c1` ("decided (O16); its numbers are §4.5's"). It no longer implies a cure, but DB-S8's (a), the speaker's own cognition going tier 3 under late landing, is in neither item 6 nor §4.5 (grep), and the README's row gives no deferral trigger. |

**Counts:** 10 rows: 6 fixed, 4 open (BIO-D1, BIO-D4, BIO-S6, DB-S8), 0 deferred, 0 rejected. BIO-S3's gate 2 stays deferred as set at delta 1.

## Status check 2 (2026-12-21)

Read at HEAD `b36db7c4` (`git show b36db7c4 -- docs/`, the sections each finding names); Maxim with `git show` at `v1.3.6`.

| Finding | Status | Evidence |
|---|---|---|
| BIO-D1 | fixed | `npcs_and_sem.md` §5.2 and lesson 85 now cite `loop_perception.py:340-366` at 1.3.6; read at `v1.3.6`, that range is `bind_observation_input` whole, including `if not sim_mode: return InputSource.OPERATOR`. |
| BIO-D4 | deferred | `npcs_and_sem.md` §12.2 names the loss as unbounded "until part 11 sets a save cadence and its exit test asserts the bound". Reason: no save cadence exists before save v1. Trigger: part 11. `checklists.md`'s part 11 lines don't list the cadence yet (grep "cadence"), so the trigger lives only in §12.2. |
| BIO-S6 | fixed | `sem_stimuli.md` §6.2: `malformed` books "as a tool failure until OD-A16", which no longer contradicts lesson 7; `npcs_and_sem.md` §12.2 records the NEGATIVE booking (`tool_dispatch.py:620-626` at 1.3.5); OD-A16 (`roadmap.md:325`) names `call_error`. |
| DB-S8 | **open** | `npcs_and_sem.md` §12.2 now records point (a), the speaker's own cognition going tier 3 under a late reply, which is the substance. But this commit's new entry cites "tier 3 (§4.5)", and §4.5 says nothing about tiers (grep). The late-landing tier-3 rule is in §4.4 ("Late replies there land as a new turn, logged and tier 3"). A one-reference fix. |

**Counts:** 4 rows: 2 fixed, 1 deferred (BIO-D4), 1 open (DB-S8), 0 rejected. BIO-D2, BIO-D3, BIO-D5, BIO-D6, BIO-S1, BIO-S2 stay fixed; BIO-S3's gate 2 stays deferred.

## Status check 3 (2026-12-21)

Read at HEAD `71f1aede` (`git show 71f1aede -- docs/`, the sections each finding names).

| Finding | Status | Evidence |
|---|---|---|
| DB-S8 | fixed | `npcs_and_sem.md` §12.2 now cites "tier 3 (§4.4)", and §4.4 says "Late replies there land as a new turn, logged and tier 3". This commit's §4.3 edit (cancellation sources) leaves BIO-D2's remainder text alone. |

**Counts:** 1 row: 1 fixed, 0 open, 0 deferred, 0 rejected. Earlier fixed rows stay fixed; BIO-D4 and BIO-S3's gate 2 stay deferred.
