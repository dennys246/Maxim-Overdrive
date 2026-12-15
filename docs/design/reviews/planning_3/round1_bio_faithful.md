# Round 1, Bio-faithful integration: the third planning session's draft

**Tree:** `65502c6811b37c3f0844f3c8daa49abcef87c280` (staged, uncommitted) on `origin/main` `91120b1`. **Date:**
2026-12-12. **Reader:** Bio-faithful integration lens, independent.

**Scope read:** `docs/plans/next_steps/sem_5a_half.md`, `agent_line.md`, `imagination_budget.md`, `7_protocol.md`
(its NPC-facing parts), `docs/design/reviews/planning_3/README.md` (questions 2, 3, 8 and 10 most closely), and
the roadmap rows they touch. Sources checked against: `checklists.md` ("Step 5a", "Step 7", "The agent line's
PR"), `sem_stimuli.md` §4.5, §5, §6.2, §7.1, §11.1, `boundaries.md` §4.4, §6.1, §6.3, `npcs_and_sem.md` §6.6,
§7.1–§7.4, `reviews/intent_log/round1_bio_faithful.md` and `delta_bio_faithful.md` (6c's BF3, BF4, D2, D3),
`reviews/content_identity/delta_bio_faithful.md` (BD3, BD4, BF4, BF5), `src/simcore/host/intent_log.py`,
`replay.py`, `src/simcore/core/imagination.py` and `src/simcore/adapters/sem/bridge.py`. I also read the 5b
design's open questions in its worktree (`reviews/bodies/README.md`, uncommitted, read-only).

**Maxim:** fetched; `origin/main` is `20230c227` (2026-12-12, pyproject version 1.3.5). Read only, with `git show`
and `git grep`. Nothing was run, because no finding below depends on Maxim's behaviour beyond the code I quote.

## What holds

- No brief adds a field to Maxim's frozen types, touches `_compat.py`, or proposes anything to Maxim. Nothing has to
  be routed to Phase 3 from these briefs. The agent-line audit (item 4) says to read Maxim's fetched `origin/main`
  and run it where a claim depends on behaviour. That is the right instruction for a step that hasn't searched yet.
- `sem_5a_half.md` items 2 and 5 carry 6c's D3 and D2 accurately. Item 2's "either is an `intent_log` version bump
  with its migration, reading a v0 log's null slots as 'no lanes'" answers the cost that D3's failure scenario names.
- Item 9 quotes BD3's defect accurately.
- The receipt version the brief points to (the receipt vocabulary's, `sem_stimuli.md` §6.2) agrees with §5's bound-
  lane key, which names the "receipt-vocabulary version". That is the reading 6c's BF4 failure scenario asks for.
- BF5's premise is still live at Maxim `20230c227`. `src/maxim/decisions/nac.py:2122-2150` (`tag_imagined_links`)
  tags any causal link whose `event_signature` contains an imagined ref's basename as a substring.
  `src/maxim/simulation/sim_teardown.py:766-775` calls it and then `decay_imagined_links(0.5)`. The agent-line brief
  is right to carry it.
- Question 3 says plainly that option (b) changes O113 and that the ruling is the owner's.

## Findings

### BF-B1 BLOCKER: the 5a half is told to fill SEM slots whose formats and constants don't exist yet

**Where:** `docs/plans/next_steps/sem_5a_half.md::Your one job` and `::Scope` item 4. Inherited from
`checklists.md::Step 5a`, "the SEM stimulus contract's 5a half" ("5a fills them: schema, `BoundFrame` and receipt
versions, each law's version, truth constants including …").

**Defect.** The one job reads "every SEM slot the header reserves has a value with one meaning", and item 4 lists the
values to fill. Most of those values have no source when this step runs:

- **`BoundFrame` and receipt versions.** These formats belong to `phase1/agents`. `sem_stimuli.md` §11.1 puts
  "`stimuli/wire.py` … the `BoundFrame` codec, receipts and goldens, each versioned with a gate row" in
  `phase1/agents`. The agent-line checklist repeats it ("Versions and gate rows: binding table, `BoundFrame`,
  receipt, `welcome`, `step_output` (W13)"). Neither format exists in `src/`: a grep for `STIMULUS_SCHEMA_VERSION`,
  `BOUND_FRAME` and `RECEIPT_VERSION` finds only the slot names in `intent_log.py`.
- **`STIMULUS_SCHEMA_VERSION`.** The rows and `schema.py` are `phase1/agents`' and the `tissue_temperature` step's
  (§11.1).
- **The truth constants.** `intent_log.py::_SEM_CONSTANTS` is one `Nested` slot, nullable only as a whole. Its seven
  fields are all non-nullable: `k_tolerance`, `k_omega_error`, `event_byte_budget`, `max_cognition_divisor`,
  `max_emitters`, `refresh_and_clustering`, `cutoff_floors`. The brief names three. Filling the slot at all means
  supplying all seven. Four of them (the K tolerance and its Ω error, refresh and clustering, the cutoff floors)
  belong to the irradiance and tissue laws, which land "with `tissue_temperature`, before Phase 4" (§11.1). None of
  the seven has a value in `src/` or in a design document. `sem_stimuli.md` §4.2 and §8 name the event byte budget
  and the maximum emitter count without a number.

The design and the checklist also disagree. `sem_stimuli.md` §11.1 gives step 5a "§5's reservations (lanes with
their keys, header slots)" and §5 says `phase1/sim-clock` "reserves" them. The checklist says 5a "fills" them. The
brief follows the checklist, but the design holds the contract (B32).

**Failure scenario.** The 5a session does what its one job says. It picks a version number for a `BoundFrame` that
doesn't exist, the same for a receipt format, and round-number values for the event byte budget, the cognition
divisor and the four law constants, because the schema won't take three of seven. CLAUDE.md forbids round-number
bars that aren't derived from a source. Every log recorded from then on states these values as facts. Then
`phase1/agents` defines `BoundFrame` v0 differently, or `tissue_temperature` derives a real K tolerance. Every
earlier log now shows a "changed constant". Under item 3's policy, that is reported for an unbound lane and refused
for a bound one, so the replay report fires on every old log. D2 warned about exactly this: a report that always
fires gets ignored. The invented event byte budget also decides how an NPC's events coalesce (§4.2), which is what
the NPC perceives, before any design has derived it.

If the session notices the problem, it has to stop and ask. That costs a round trip the brief could have spared it.

**Fix (verified: I read `intent_log.py` lines 97–123 and §11.1, and grepped `src/` and `docs/design/` for the
constants; the rewording itself is unverified).**
- State each slot's meaning while its format is unbuilt. Null means "not defined yet", and the slot names the step
  that fills it: `BoundFrame` and receipt by `phase1/agents`, the stimulus schema by the rows' step, and the
  constants by the laws that own them.
- Either make the constants' fields nullable one by one (a header-format change, folded into item 2's version
  bump) or leave the whole slot null until every member has a source.
- Reword "one job" to: every slot has one stated meaning, and the slots whose source exists (the lane keys from the
  registry, and each law's version) are filled.
- Correct the checklist's "5a fills them" to §11.1's "reserves", in place, as state.

### BF-S1 SHOULD-FIX: under question 3 (b), the bound lane and its refusal also depend on a contract the cut moves out

**Where:** `docs/design/reviews/planning_3/README.md::Questions for the owner` 3 (the reason given for (b));
`sem_5a_half.md::Scope` items 1 and 3.

**Defect.** (b)'s reason is that it "leaves each body-shaped contract with the step that defines it". Item 1 still
reserves "a per-tick bound lane per NPC", and item 3 builds §5's rule that replay "refuses when a changed lane is one
an NPC in the log bound". What counts as "bound" comes from bindings. Bindings ride `join` records
(`boundaries.md` §6.3: "Bodies and bindings ride `join` records"), and (b) moves `join` to 5b's code. Binding
validation and the binding table are `phase1/agents`' (`sem_stimuli.md` §11.1). The bound lane's key also includes
`bindings_digest` and the receipt-vocabulary version (§5), which have no source either (BF-B1).

The same goes for item 6. `agent_failed`'s payload is keyed by NPC (`npcs_and_sem.md` §6.6:
`agent_failed(npc, reason)`), and `npc_key` is `body_key` (`sem_stimuli.md` §3.1), whose `join` form the 5b design
is still setting (its `bodies.md`, "A `join` line").

So under (b), the refuse-on-bound branch has nothing in the log to read until `phase1/agents`.

**Failure scenario.** Item 3 says "build it", and diff coverage needs the branch to run. The 5a session invents a
stand-in for "an NPC bound this lane" in core or tests. That becomes a second binding contract ahead of §3.2's.
Then 5b's `join` and the agent line's binding table define bindings differently, and the stand-in has to be torn
out. The other outcome is a refuse branch exercised only by a fake, with no shipped caller ("A fix ships with a
caller"). Either way, the owner rules (b) believing the body-shaped parts have left the step, when they haven't.

**Fix (unverified).**
- In question 3, under (b), add that the bound lane's key and §5's refuse-on-bound branch wait for the first step
  that logs bindings (`phase1/agents`, through 5b's `join`).
- In the 5a half, state the filled-slot policy at its owner and build the "reported" side, with item 11's unbound
  plants. Put the bound-lane refusal and its plant ("a changed bound lane is refused") in the agent-line checklist
  as state.
- Say in item 6 that the records' payload keys on `body_key` as 5b's `join` defines it, or move item 6 with `join`.

### BF-S2 SHOULD-FIX: 6c's BF3 is carried for the player path only; its NPC half has no owner

**Where:** `sem_5a_half.md::Scope` item 10; `7_protocol.md::Scope` item 1 ("live `observed_tick` and `issued_tick`
(BF3, unless the SEM 5a half closed it)"); `agent_line.md::Scope` item 2, which lists no BF3.

**Defect.** BF3's failure scenario (`reviews/intent_log/round1_bio_faithful.md`) is about a thinking NPC: "a thinking
NPC whose intent comes from a thought started many ticks earlier … logs then claim a one-tick perception latency for
every LLM-paced intent". The trigger was later widened to "step 7's host recorder, or the SEM 5a half's port,
whichever records live intents first". The two briefs now defer to each other:
- The 5a half's item 10 acts "on the port this step leaves". Its "Not yours" excludes the bridge's
  `TEMPORARY(phase1/agents)` port, so it leaves no port.
- Step 7 closes BF3 for the intents its host recorder takes, which are the player's.

The NPC path (the agent port, `npcs_and_sem.md` §7.3: "a frame is pinned per agent … the frame observed at the
agent's last `step`") records live intents first in `phase1/agents`. The agent-line brief's list of triggered items
(Unicode, the port, frame retention, BF4, BF5, the lock-135 record) doesn't include BF3.

**Failure scenario.** Step 7 makes both ticks required on the host recorder's player path and marks BF3 closed in
the checklist, since the item reads "live intents pass both ticks". The agent line, auditing from that checklist,
finds BF3 done. Its port then records NPC intents through a `LogRecord` built without `observed_tick`, which
defaults to `issued − 1` or `apply − 1`. Every NPC intent's logged perception latency is then one tick, whatever
frame its thought actually read. Tier-2 reruns and §5's "a frame precedes its intent" reason from a value nobody
measured. That is the defect BF3 named, on the one path it was written about.

**Fix (unverified).**
- Drop item 10 from the 5a half, or say it closes nothing because the step leaves no port.
- In step 7, close BF3 for the host recorder's paths.
- Add to `agent_line.md` item 2: "6c's BF3 for the agent port: `observed_tick` is the tick of the frame pinned at
  the agent's last `step` (§7.3), a required keyword on that path."

### BF-S3 SHOULD-FIX: BD3's ANALOG tag has no step that earns it, and the brief offers two owners

**Where:** `sem_5a_half.md::Scope` item 9, `::Files you may touch` and `::Exit test` (the BD3 grep).

**Defect.** Item 9 accepts an oracle. A bound agent learns an entity's name, and the maker attribution it carries,
with no visibility, distance or light condition. BD3's own example: an NPC in a dark room knows a crate is
`vex_made_this`. The item tags that ANALOG. The tag alone is accurate, but `sem_stimuli.md`'s tags are "ANALOG,
EARN or OPEN; closing one bumps `derivation_version`", and a divergence of the membrane's own making is our bug
unless something tracks its closing. CLAUDE.md's future-bar rule says "without both it is our bug". The brief names
no step that gates the name on perception.

The owner is also ambiguous. The brief says "`boundaries.md` §4.4 or `npcs_and_sem.md` §7.1". But §7.1 opens by
deferring ("A percept, an instrument and today's region sensors are `boundaries.md` §4.4's"), so §4.4 is the one
owner. `npcs_and_sem.md` isn't in the files the step may touch, yet the exit test greps it.

**Failure scenario.** The 5a session writes the tag into `npcs_and_sem.md` §7.1 (the brief allows it, though its
file list doesn't), or into §4.4 with no closing step. Phase 4's first NPC body lands §4.4's "perceiver half" with a
line-of-sight gate for percepts, but entity names reach the agent through tool names and descriptions, not through
a percept reduction (content identity's BD2, pymaxim 1.3.5 `embodiment/tool_bridge.py`). The gate never covers
them. The ANALOG stays on indefinitely, and attribution becomes a permanent oracle in what an NPC knows and learns.

**Fix (unverified).** Name `boundaries.md` §4.4 as the owner, drop the "or", and make the exit test grep §4.4 alone.
The tag should name its earning step: §4.4's perceiver half (Phase 4) extends to entity names, so a name is known
only when its carrier is perceived. Add that as a row in the checklist section for Phase 4's first body, or a
backlog row, so the trigger can fire.

### BF-N1 NIT: "BF4" names two different findings across these briefs

**Where:** `sem_5a_half.md` item 4 ("**BF4:** say which receipt version …", which is 6c's BF4); `agent_line.md` item
2 ("BF4 (purge from a provenance record's `body_key`)", which is content identity's BF4); the roadmap's 5a row
("6c's carried items (…, BF4)"). The same collision is already in `checklists.md` (line 226 against line 599).

**Failure scenario.** A sweep or audit session greps "BF4" to check it's closed. It finds the 5a half's
`receipt_version` work merged and marks the agent line's purge item done too, or the reverse. The purge from
`body_key` (O14 gate 5) then ships unbuilt.

**Fix (unverified):** qualify each mention with its review: "6c's BF4", "content identity's BF4" (and BF3 and BF5
likewise).

### BF-N2 NIT: BF5's wording in the agent-line brief reads as a runtime step

**Where:** `agent_line.md::Scope` item 2: "BF5 (run Maxim's teardown before an NPC imagines; search its plans and
`DECISIONS.md` first …)".

**Defect.** The source (`reviews/content_identity/delta_bio_faithful.md` BD4; checklist "The agent line's PR")
asks for a probe. Run Maxim's teardown tagging on an imagined-then-placed entity (B44), search, and then decide
whether to file a Phase 3 item. As worded, it can be read as "call Maxim's teardown in the game before NPCs
imagine", which would apply the substring-match halving that BF5 warns about.

**Fix (unverified):** "BF5: before the line lets an NPC imagine, probe Maxim's teardown tagging (run it, B44), search
its plans and `DECISIONS.md`, and file a Phase 3 item if it discounts a world-real object. Premise re-read at Maxim
`20230c227`: `nac.py:2122`, `sim_teardown.py:770`."

### BF-N3 NIT: the README says the 5b design's questions 1 and 4 move briefs; its question 3 moves one too

**Where:** `README.md::Questions for the owner` 2 and 3.

**Defect.** The 5b design's question 3 asks whether self-state refusals (`hands_full`, `empty_handed`, …) reach the
NPC as receipts. That changes the receipt vocabulary D15 fixed (`sem_stimuli.md` §6.2) and the version
`receipt_version` names. `sem_5a_half.md` item 4 depends on it ("If the 5b design's question 3 … is ruled, its
vocabulary is the one named"), but question 2 says only questions 1 and 4 move briefs. Under (b) the 5a half may
run before that question is ruled.

**Failure scenario.** The owner rules question 3 here as (b) without seeing that the 5a half's BF4 item waits on an
unruled question about what an NPC perceives of its own hands. The session either waits or names a vocabulary
version that 5b then bumps.

**Fix (unverified):** add the 5b design's question 3 to question 2's list, with its effect on the 5a half's item 4.
If BF-B1's fix leaves `receipt_version` null until `phase1/agents`, the dependency goes away and a sentence saying
so is enough.

## Out of my findings

- **`imagination_budget.md`:** nothing NPC-facing is wrong. The per-actor budget's future keying cites
  `boundaries.md` §6.1 rule 3, which derives capability from the body. That fits "by archetype" well enough for a
  reservation that reserves nothing.
- **`7_protocol.md`:** beyond BF-S2, its NPC-facing items (TB-B2's refused guest join while real-Maxim NPCs are
  live; the spec id on `welcome` and `regions`, which go to the client, not into percepts) keep host metadata out of
  what an NPC perceives.
- **Question 10's NPC-authoring placement** ("after Phase 4's first NPCs and its lived-path verdict") is consistent
  with OD-B17 as written.

## Counts

1 BLOCKER (BF-B1), 3 SHOULD-FIX (BF-S1, BF-S2, BF-S3), 3 NIT (BF-N1, BF-N2, BF-N3).
