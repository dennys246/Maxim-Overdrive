# Agent line part 0, round 1: Bio-faithful integration

Lens: Bio-faithful integration (`docs/code_review.md`). Date: 2026-12-19. Reader: an independent reviewer, paper round.
Tree: `phase1/agents-design`, uncommitted, against `origin/main`. Maxim read at pymaxim 1.3.5 (this worktree's venv),
at the `v1.3.6` tag and at `origin/main` `c4d5e637f` (read with `git show`, no fetch). Probe runs are mine, in a
scratch directory, each leg a fresh process under `env -i TZ=<tz> MAXIM_OFFLINE=1 HOME=<scratch>`.

Counts: 1 BLOCKER, 7 SHOULD-FIX, 3 NIT.

## Citations spot-checked at 1.3.5 (installed source)

Fourteen checked, all at the line named or within a line or two: `runtime/loop_execute.py:272-281` (follow-up queued
for the next model call; the single-action path at `:331` does the same, so the inner-loop claim holds),
`runtime/bootstrap.py:133-138` and `:256-277`, `runtime/agent_factory.py:1083-1090`, `runtime/bio_stack.py:656-660`,
`similarity/semantic.py:682`, `integration/memory_hub.py:246`, `runtime/loop_controller.py:1101-1104`,
`embodiment/tool_bridge.py:580-582` and `:864-891`, `decisions/nac.py:3622-3640`, `:3707`, `:3715`,
`runtime/agent_loop.py:730-762`, `runtime/tool_dispatch.py:622-636`, `:784`, `:1419`, `console/handle.py:743`, `:790`,
`memory/base.py:31`, `agents/llm_fallback.py:265`, `time/agent_time.py` (the three types; no caller outside the
module). At `origin/main`: `docs/plans/autonomic_layer.md:325-335` (the pid) and
`docs/plans/voice_turn_gate_1519_approach.md:219` (`npc_turn` binds UNKNOWN; `runtime/agent_pool.py:214-217` agrees).
`publish_arrival` at 1.3.5 takes `source` only (`agents/base.py:40`); at the `v1.3.6` tag it takes `source`, `origin`
and `addressed`, as §5.2 says. Two imprecisions are NITs N1 and N2.

## BLOCKER

### BIO-B1. `npcs_and_sem.md` §5.2, the speaker table: UNKNOWN does more than "satisfy no approval". At 1.3.6 it refuses every world action a player's or another NPC's words lead to

**Where:** §5.2's "Trust it grants" column for "a player" and "another NPC"; its closing claim that "no Phase 3
question is needed"; README owner question 3 ("accept").

**What Maxim does (read at the `v1.3.6` tag and `origin/main`; not run):**
- `utils/input_source.py:47`: `VOICE_GATED_ORIGINS = {VOICE, UNKNOWN}`. `agents/autonomy.py:912-933`
  (`_voice_ceiling_verdict`): an action whose origin is voice-gated, and whose call is not "within the voice ceiling",
  is a confirm only `VOICE_CEILING_APPROVERS = {OPERATOR}` can satisfy. `action_verdict` runs this before
  `ALWAYS_ALLOWED_TOOLS` and before the autonomy level, so neither bypasses it.
- Origin is "the least-trusted human input rendered as an instruction in the request that proposed it"
  (`action_verdict`'s docstring; `_TRUST_RANK`: VOICE = UNKNOWN < SIM < OPERATOR). One player line in the request is
  enough to make the whole request UNKNOWN.
- `runtime/tool_policy.py:236`: `VOICE_CEILING = READ | SELF_SCOPE | ACTUATE`, and ACTUATE only on a tool that declares
  `bounded_actuation`. `embodiment/tool_bridge.py:402`: every `ModulatorAffordanceTool`, which is every SEM
  affordance and so every world act through the membrane, declares `effect = Effect.ALL`, with no `effect_for` and
  no `bounded_actuation`. So every membrane act is above the ceiling.
- `runtime/loop_execute.py:155-168`: a ceiling confirm with no typed channel is refused at once (`gate_voice_confirm`,
  booked as a machine refusal). `loop_state.typed_channel_attached()` needs an interactive TTY or a display. §6.6's
  worker has `stdin=DEVNULL` and no display, so the refusal always happens.
- At 1.3.5 none of this is live: VOICE has "no producer or reader yet". The same lock move that §5.2 needs for
  `publish_arrival(origin=…)` turns the ceiling on.

**Failure scenario:** Phase 4, lock at 1.3.6 as §5.2 requires. A player tells a guard "put the fire out". The guard's
request renders the player's words, so its origin is UNKNOWN. The guard proposes `douse`, which is Effect.ALL, so it
is above the ceiling. With no typed channel it is refused as `refused_voice_ceiling`. The same happens to an NPC asking
another NPC for help, and to any deliberation whose context still holds a player's line. NPCs can talk, but they can't
act on anything said to them. Slice 2's four gaps (a model of another agent, a legible refusal) become impossible to
close, not just unclosed. The owner is asked to accept the mapping on a column that names none of this.

**What the lens asks:** this is the game's evidence that a Maxim default is wrong for an embodied agent among other
agents: the voice ceiling was built for a room microphone, and Maxim's own `npc_turn` binding inherits it. Under the
push-back rule (CLAUDE.md) that is a Phase 3 item, searched first (`#1729`'s plan, `voice_turn_gate_1519_approach.md`,
the `Effect` record on `ModulatorAffordanceTool`), not "no question needed". The design must at least state the
consequence and where the embedded path runs `action_verdict` (§6.1 and §6.6 never say). Possible directions, all
unverified and not designed here: affordance tools declaring `bounded_actuation` or a narrower `effect_for`, or an
origin for a world-mediated speaker. Which one is Maxim's call.

## SHOULD-FIX

### BIO-S1. `npcs_and_sem.md` §5.2: the worker picks `origin` itself and calls a memory hook. Maxim binds origin in one place, and `publish_arrival` doesn't make an input

**Where:** §5.2, "its worker hands the agent Maxim's `publish_arrival(…)` … The worker builds nothing Maxim's own loop
wouldn't"; README's "Formats settled" row for the arrival record.

**What Maxim does (`origin/main`, `runtime/loop_perception.py`):**
- `take_user_input` (`:197-240`) takes the tick's input from the observation's `cli_input`, the mailbox and voice, and
  as a side effect hands each arrival to `agent.publish_arrival` (`_publish_arrival`, `:461-497`).
- `bind_observation_input` (`:334-361`) binds the origin from the slot and the stamps: `cli_input_field`,
  `cli_input_typed_by`, `sim_mode`, `clean_sim`. "The sim exemption is granted HERE and nowhere else". SIM is bound
  only for a clean sim; game chat binds UNKNOWN.
- `publish_arrival` writes the words to memory. It does not queue them as the input the loop deliberates on: that is
  `DEFERRED_INPUT_SLOT` and the arrival entry, which also carries the origin that `action_verdict` later reads.

**Failure scenario:** part N builds the arrival record exactly as §5.2 freezes it: text, source, origin, addressed.
The NPC remembers what it heard, but nothing makes the words an input that starts a deliberation. The origin the
autonomy gate needs lives in an entry the worker never built. Tier A then has to add the observation fields
(`cli_input`, `cli_input_field`, `cli_input_typed_by`, the run's `clean_sim`), which breaks part 0's promise that "no
later part adds a field". Meanwhile the game has granted SIM by a rule of its own, at a site Maxim says must never grant
it.

The mapping's values do match Maxim's binding table, provided Overdrive is a clean sim and stamps player text UNKNOWN,
as `MinecraftPerceptSource` does. The defect is the site and the shape. The record should be the observation Maxim
binds, or the design should say why it isn't and raise that as a question to #1729/#1928. The claim "builds nothing
Maxim's own loop wouldn't" is false as written.

### BIO-S2. `npcs_and_sem.md` §2.1 and §12.2: a new wall-clock read decides refusals at 1.3.6, and nothing records it

**Where:** §12.2's host-clock entries; §2.1 (Δt invariance); the roadmap's OD-A list.

**What Maxim does:** at `v1.3.6`, `agents/autonomy.py:935-951` refuses voice-gated dispatches past
`voice_max_actions_per_minute` (6 by default) within 60 s of `time.monotonic()`. Under BIO-B1's binding, every
player-prompted or NPC-prompted act is voice-gated.

**Failure scenario:** at 20× fast-forward, an NPC gets 6 acts per real minute, which is 6 per 20 world minutes. At 1×
it gets 6 per world minute. A tier-2 rerun paced differently refuses different acts. This is an O4 and O12 leak into
behaviour, on the path §5.2 newly opens, and §12.2's count of monotonic reads (taken on `7084f561`) predates it.
Name it with the 1.3.6 lock move, and push it back as a machinery-clock item next to OD-A2.

### BIO-S3. `checklists.md`, OD-A20's redesigned gates: gate 1 no longer measures (c) and can't flip on its named fix; gate 2 injects the wall Δ itself

**Where:** `docs/plans/checklists.md` ("OD-A20's divergence … redesigned by part 0"); `od_a20_probe.md`; README
"Evidence run".

**Run (mine, 1.3.5, the author's probe plus two variants):**

| Leg | TZ=UTC0 | TZ=EST5 |
|---|---|---|
| Gate 1 real, 2027-01-15 00:00:05 UTC, Δ 20 s, 0.0336 | `[]` | `a` 1.0 |
| Gate 1 real, 12:00:05 UTC | `a` 1.0 | `a` 1.0 |
| Gate 1, midnight, with `from_timestamp` made UTC (the (c) fix) | `[]` | `[]` |
| 2a real, noon, Δ 1 s / 290 s, 0.03336 | 1.0 / `[]` | 1.0 / `[]` |
| 2b real, Δ 1 s / 290 s | 0.2307681 / 0.2304286 | same |
| 2b plant | 0.2307692 / 0.2307692 | same |

The author's numbers reproduce exactly. But:
- **Gate 1** pins `TZ=UTC0` and varies the instant, so it measures the date step at midnight, a calendar effect.
  It no longer measures (c), "a replay in another timezone differs". With the UTC fix applied it stays red (row 3).
  The checklist's "a UTC fix for (c) flips gate 1 alone" is false. The same frozen instant under two `TZ` values
  (rows 1 and 2 across columns: `[]` against 1.0) measures (c) directly, with no wall read and no spawn race.
- **Gate 2** builds the anchor as `from_timestamp(T0 − Δ)` inside the test. In production the anchor is stamped by
  Maxim (`similarity/encoder.py:315`, `TemporalSignature.now()`). If Maxim moves both stamps to a machinery clock
  driven by world time (the fix this divergence asks for), the test's synthetic Δ still differs between its legs, so
  the gate stays red. It flips only if similarity stops depending on Δ, which is the plant. A gate that can't flip on
  the fix it names is mis-attributed evidence for the very pushback it supports.

This is a mechanism, so it can go to the part that writes the gates, with that part as the trigger. The false sentence
in the checklist should be cut now.

### BIO-S4. `npcs_and_sem.md` §4.3: the unsaid remainder is dropped as "unvalidated", but in v1 it has been validated

**Where:** §4.3, "The unsaid remainder is dropped (TB3-S5: unvalidated model text never reaches cognition)"; §12.2's
new DB-S7 entry.

**The contradiction:** v1 holds every reply whole until OD-A25 (§6.6, "replies are held whole"). Speech is validated
"over the held reply at its landing tick" (§6.2), "validated per chunk (over the held reply until OD-A25)" (§5.2), and
`boundaries.md:604` agrees. So the whole reply passes the gate before its first syllable is delivered. A cancel lands
during delivery, and the remainder past the delivered prefix is validated text. TB3-S5 bars raw or refused text (its
scenario is a refused chunk), and the truncated-by-validation case still drops correctly. DET-B2's
complete-then-cut route, which DB-S7 offered, is exactly v1's held-reply regime.

**Failure scenario:** a guard is cut off mid-warning in v1 and never resumes it ("as I was saying…", BF2-11). The
reason given is a hazard that v1's own pipeline has already removed. A bio-faithful behaviour is lost for nothing,
and §12.2 records it as forced. Either keep the validated remainder for v1, reopening the question only at OD-A25, or
give the real reason. DB-S7's status depends on this (below).

### BIO-S5. `npcs_and_sem.md` §6.6, resume equivalence: NAc's anchors and traces don't survive a save, and no divergence says so (DB-S4's scenario)

**Where:** §6.6 "Resume equivalence"; save v1's contents.

At 1.3.5, `NAc.save` (`decisions/nac.py:4209`) and `load_state` (`:3913`) write and read neither `_eligibility` nor
`_temporal_anchors` (I read both bodies). #1361 §(c) calls them session-scoped. A save during a delayed-credit window
followed by a load credits nothing where a continuous run credits the node. DB-S4 asked for the contents list and an
explicit "dropped at save" divergence. The tree has the hash seed per lineage and a strict red gate, but neither of
those. Without the divergence, the red gate's reason will name the wrong cause, or the gate will be written so it never
reaches the credit step.

### BIO-S6. `npcs_and_sem.md` §6.4: what credit each receipt kind books is unstated for the new host-caused kinds, and the text names kinds that aren't in the vocabulary

**Where:** §6.4 "Stale is context, never credit" ("promotion is still needed for `call_error`, `wrong_target`");
`sem_stimuli.md` §6.2 `receipt.kinds`, which this part extends with `superseded` and `agent_down`.

`call_error` and `wrong_target` are not in `receipt.kinds` (`malformed limit accepted hands_full empty_handed
act_not_offered item_spent superseded agent_down`). Only "a stale intent gets no credit, withheld host-side" is
stated. At 1.3.5 a modulator `success=False` books NEGATIVE (`tool_dispatch.py:622`) and only Maxim's own gate kinds
book nothing (`:629-636`).

**Failure scenario:** a worker crashes. On restart, its in-flight `douse` settles `agent_down`, and the adapter maps
it to `success=False`. NAc books NEGATIVE, so the NPC learns "dousing fails" because its process died. The same holds
for `superseded`, where the NPC's own later move coalesced the act. Host-caused outcomes teach nothing about the
action, which is #1315's own principle. Part 0 settles the receipt's whole field set, so the credit class of each kind
belongs there.

### BIO-S7. Unregistered names in this diff: `thought_failed(reason=validation)`, `model_door_refused`, and no `kind_rank` for `floor_event` or `reply_landed`

**Where:** `npcs_and_sem.md` §6.6 (`:751`, `:839`); `inference_placement.md:217` (`thought_failed.reasons` has no
`validation`); `boundaries.md:355` (`record.kinds` has no `model_door_refused`) and `:426` (`kind_rank` lists neither
new record). The first two are new in this diff, and the third is what DB-S2 asked for.

**Failure scenario:** part 2 implements §6.6 literally. `thought_failed(reason=validation)` fails the closed-vocabulary
reader, and `model_door_refused` is a log line no reader accepts, so the log's single ordering key is undefined for it
and for `floor_event`. Strictly this is Wire and Determinism ground. It is here because DB-S2's status depends on it.

## NIT

- **N1** §6.1: "up to 3 PFC cycles by default" holds only with a percept source. `runtime/loop_request.py:738` is
  `3 if percept_source is not None else 2`. Say which applies to the embedded `think`.
- **N2** §6.1: `router.py:1067` is `models/language/router.py:1067`.
- **N3** §6.6 (DB-S5, option (a)) calls the lateness that enters memories "a Known gap", but no file in
  `docs/known_gaps/` holds it (CLAUDE.md: one file per gap, with numbers). The §12.2 line "Co-op lateness is heard"
  predates this part, without a file either.

## On the author's specific claims

- **The speaker → InputSource mapping:** the values match Maxim's own bindings (game chat UNKNOWN, `npc_turn`
  UNKNOWN, a clean sim's narrator SIM, OPERATOR only for a typed person). The trust column is wrong by omission
  (BIO-B1), and the binding site is not Maxim's (BIO-S1). OPERATOR for no player is right: OPERATOR satisfies
  `VOICE_CEILING_APPROVERS`, so a player bound as one could approve any act.
- **`publish_arrival` at 1.3.5 against 1.3.6:** correct as stated.
- **OD-A20 gates red on 1.3.5:** reproduced. What the gates attribute the red to is BIO-S3.
- **§6.1's inner-loop claim:** holds at 1.3.5 on both the batched and the single-action paths.
- **DB-S5, option (a):** I agree. It is the B-13-faithful choice: listeners perceive what physically happened, and
  BD-4's warning against an oracle is honoured. The cost is stated in §6.6 and §12.2. Only N3 remains.
- **The credit narrowing in §6.4:** accurate for 1.3.5 (`_learning_nac`). Incomplete for the kinds this part adds
  (BIO-S6).
- **The dropped remainder (§4.3):** BIO-S4.

## Ledger statuses (DB-* rows; set by this reviewer, read from the tree)

| Row | Status | Reason |
|---|---|---|
| DB-B1 | fixed | OD-A19 withdrawn (`roadmap.md:328`); OD-A1 cites #1361 S3a/S3b. "Moot" understates it: the fix DB-B1 asked for is what landed. |
| DB-B2 | fixed | "13×" gone; §6.6's BF3-1 states share, expiry and anchor; the exit test is shares at two divisors; the anchor ask is OD-A20 with gates. Those gates' attribution is BIO-S3, a new finding. |
| DB-B3 | fixed (paper) | §3.1 compares the worker's agent-state digest, drops "threaded", and has the double fold its step count and staleness verdict; §6.6's plant is 1× against 20×. The red run is the agent line's code part's (trigger: that part's PR). |
| DB-S1 | fixed for v1; deferred | Replies are held whole, so landing equals resume. Deferred to OD-A25 (`roadmap.md:334`), where streaming reopens it (trigger: OD-A25 lands). |
| DB-S2 | open | Records registered in `record.kinds`, tier 2 by feeding, `PYTHONHASHSEED` in the manifest; but no `kind_rank` for `floor_event` or `reply_landed`, and the diff adds two unregistered names (BIO-S7). |
| DB-S3 | fixed | §6.6 offset-only end to end, offset and scale at render level with the port stubbed, the 5 ms planted pair; OD-A2 row updated. |
| DB-S4 | open | Hash seed per lineage and a strict red gate landed; the save contents list (machinery-clock value) and the "anchors and traces dropped at save" divergence did not (BIO-S5). |
| DB-S5 | fixed, pending owner ruling (README Q4) | Option (a) in §6.6 and §5.1 ("coarse category"); N3 open. |
| DB-S6 | fixed | §4.7 caps floor-holding acts and total hold in world time; post-account hold tagged `[engineering]` (§4.4). |
| DB-S7 | fixed as a recorded loss; premise challenged | §4.3 edited, §12.2 entry added (DB-S7's second option). BIO-S4 shows the stated reason doesn't hold in v1; if it folds, this row's resolution changes. |
| DB-S8 | open | "Outside part 0's sections; left" names neither a reason it can't fold here nor a trigger, so it isn't a deferral. §12.1 item 6 now reads "decided (O16)", but DB-S8's point (a) (the speaker's own cognition goes tier 3) still isn't in it. |
| DB-S9 | fixed | OD-A21 (`roadmap.md:330`) carries Yagishita against #1361 Q1. |
| DB-S10 | open | §4.6 "The loop" still reads "world time in P1 and Pn": no P1c, not "modelled" (`npcs_and_sem.md:439`), against §2.3 and §6.6's BF3-5. The other pointers were edited. |
| DB-N1–N7 | fixed: N2, N3, N4, N5, N7; open (author's call, NIT): N1, N6 | N2: body halts (§6.6). N3: P0 stop latency in the prefix. N4: stamp and agent-side id check (BF3-6). N5: tags and "extrapolation" (BF3-4). N1: numbering now points to `inference_placement.md` §4.2, whose per-segment key I did not verify. N6: P1c's own load weight still unsaid. More of these landed than the ledger claims. |
