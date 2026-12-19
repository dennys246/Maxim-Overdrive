# Delta round, Bio-faithful integration

**Verdict:** all twelve round-1 findings are folded. One residual of BF-1's kind is new: Maxim already names the substring matcher's fragility, in a deferred plan, so OD-I15's "New" half still needs that citation. I found three new SHOULD-FIX findings in the briefs (the arrival record's shape, the double's pid, part 5's future-bar bookkeeping), two NITs and no BLOCKER.

**What I ran:** nothing new. Every check below is a read, using `git -C <Maxim> show|grep` at `2f6aeb16d`, or at `v1.3.5` where stated. I read only this worktree's files, the delta diffs and the new files listed in the task. I opened no other worktree.

## Status of round-1 findings (read from the tree and Maxim)

| Finding | Status | Evidence |
|---|---|---|
| BF-1 | **fixed** as named; residual raised as D1 | OD-I15 now splits the two halves. It cites `sim_teardown.py:752–756` and `archive/console_handle_campaign_injection.md:62–72` (both read: the follow-up and "compounds across … repeated campaigns" are there), plus `experience_clock_decay.md:250` ("stays at session end: it is a provenance penalty", read), and `src/` is added to the search. |
| BF-2 | fixed | Audit §4 and OD-I15 now say "each teardown that has an imagination trigger" (`sim_teardown.py:757–758` returns early with none; `:770` tags, `:773` decays). Reach waits on OD-A11. The checklist says "mechanism was probed". |
| BF-3 | fixed | The lesson is retitled. `maxim_agent.py:343` is `propose_intent`, `:352` is `now = time.time()` and the throttle is `:355–357`. `exec_agent.py:2003–2005` starts the worker thread, and `:1997` says it is "the only production starter of goal proposals". `agent_pool.py:423` is `router.generate`. |
| BF-4 | fixed | §2 now reads "input-side Body State prompt exists (`body.py:794`), off by default (`memory_hub.py:57`)", both read. No OD-C21–23 id remains in the briefs, the audit or the lesson (grep). |
| BF-5 | fixed | `release_1_3_7.md:127` is #1150, "`execute_and_learn` importable without the bio modules; B2 prerequisite 2", and the split is put to #1150 as a question. |
| BF-6 | fixed | §2's last paragraph and the lesson's consequence both say "worker change only until B1's design lands; then … reopens (S-S2)". `checklists.md:809–814` at `e48e5176` is S-S2 (read). |
| BF-7 | fixed (deferred by name: Phase 4's first NPC as trigger, the upstream session's rows as Phase 3 items). The arrival half has a defect of its own: D2 | Part 0 item 4 records the four gaps as Phase 4 bars. Item 2 puts the arrival record on `publish_arrival`. |
| N1 | fixed | "10 per turn (9 to build; lower bounds)". |
| N2 | fixed | `:423`. |
| N3 | fixed | The row now reads "#1361's NAc move"; `ExperienceClock` is noted. |
| N4 | fixed | Both causes are named in §2 and in the lesson. |
| N5 | fixed | Checklist red-first 6 and §1 point 5 now give `_observe_energy_cost` as `tool_dispatch.py:729` (read). |

Every other OD-I15 and lesson-83 file:line checks at `2f6aeb16d`:
- `nac.py:2122` and `:2144–2146`: the substring test `any(base in sig …)`.
- `hippocampus.py:931`: `uuid4()`.
- `bio_stack.py:702`.
- `tool_dispatch.py:1663`: `execute_and_learn`.
- `overdrive_refactor_candidates.md:417`.

## New findings

### D1 SHOULD-FIX: OD-I15 calls the substring false match "New", but a deferred Maxim plan already calls the matcher fragile and replaces it

**Where:** `roadmap.md` OD-I15 ("**New:** the substring false match"; "searched `tag_imagined` … in `src/`, `docs/`"), and audit §4 ("The substring false match is new").

**Defect:** at `2f6aeb16d`, `docs/plans/deferred/substrate_learns_from_experience.md:152–163` (Phase 2, "imagined-experience provenance") says provenance "is set only at session end by fragile basename-matching (`tag_imagined_links`, nac.py:1724) that mostly *misses*". Its fix is to "thread an `imagined` flag at **write time** … (replacing the retroactive matcher)". The row's own search term, `tag_imagined` in `docs/`, hits that line (I ran `git grep tag_imagined 2f6aeb16d -- docs/plans`). The row drops it.

What is still new is the direction of the error. Maxim's plan records misses (false negatives); the probe shows false positives (`scatter_seed` for `cat`), which discount world-real learning.

This is BF-1's class again (CLAUDE.md, "Search Maxim before proposing": an ask that duplicates a plan becomes a question to that plan). It is not a BLOCKER only because the row is unfiled and filing needs the owner's go.

**Failure scenario:** the owner files OD-I15's "new defect". Maxim's reader points at its deferred Phase 2, and the false-positive evidence lands as a duplicate instead of as evidence for that plan's revive trigger (the header, `:5`: "a roadmap rung or a filed issue names imagined-provenance substrate writes").

**Fix (verified by reading):** reword "New" as "new evidence for `substrate_learns_from_experience.md` Phase 2 (deferred), which replaces the matcher: it records misses, and this is a false match". Cite `:152–163` and the revive trigger at `:5`. Make the ask a question to that plan.

### D2 SHOULD-FIX: part 0 builds the arrival record on `publish_arrival(origin=, addressed=)` but drops the third required keyword and the meaning of `origin`

**Where:** `agents_0_design.md` scope 2, fourth bullet; audit §3, part 0.

**Defect:** at `2f6aeb16d` the signature is `publish_arrival(self, state, text, *, source: str, origin: InputSource, addressed: bool)`, at `agents/base.py:40`, `maxim_agent.py:334–336` and `perception_agent.py:285–287`. `source` (the channel) is required too, and the brief leaves it out.

More important, `origin` is not a free label. It is `utils/input_source.py:20::InputSource`, a closed enum (`OPERATOR`, `VOICE`, `SIM`, `LOOP`, `SELF`, `UNKNOWN`) on the **approver axis**:
- `HUMAN_APPROVERS = {OPERATOR, SIM}` (`:36`): a `SIM` origin satisfies reasons that need a human's approval.
- `VOICE`/`UNKNOWN` are voice-gated (`:46`).

No member means "another agent in the world". Mapping a player's or another NPC's speech onto `SIM` hands it human-approver power inside the listener. Mapping it onto `UNKNOWN` voice-gates it. Either choice is a trust decision, and the game is making it without naming it.

**Failure scenario:**
1. Part 0 settles the record as `{text, origin, addressed}`, with `origin` an Overdrive string.
2. Part 3's double emits it.
3. At the swap, the worker has to pick an `InputSource`. It picks `SIM` (the closest fit), and an NPC's "yes" confirms a gated act in another NPC.

Or the mismatch shows up only at the swap, which is exactly the "shape Maxim never will" the brief means to prevent.

**Fix (unverified):** the brief names all three keywords. It requires part 0 to map each game speaker (player, NPC, world narration) to an `InputSource` member, with the trust consequence stated. If no member fits another agent, it becomes a Phase 3 question to #1729's owner (search Maxim first).

### D3 SHOULD-FIX: part 3's double mints non-null pids that today's Maxim never emits, with no shape bound to Maxim's frozen `PhysicalEventId`

**Where:** `agents_3_codec.md` scope 4; `agents_0_design.md` scope 2, first bullet ("`step_output` with its invocation pid").

**Defect:**
- The design part 0 accepts says each intent's pid is "null until Maxim's G17 stage builds `PhysicalEventId`, then any non-null value that isn't a pid is refused" (`npcs_and_sem.md:711–712`).
- Maxim's planned shape is frozen: `PhysicalEventId(agent_id, session_id, seq)`, "SHAPE-FROZEN at 1.0 (CC3)", join form `"{agent_id}:{session_id}:{seq}"`, `__post_init__` refusing an empty id or a negative seq (`autonomic_layer.md:325–335`, read). `EventSequencer` is in no `src` at `v1.3.5` or `2f6aeb16d` (grep).
- The double always mints. Neither brief binds its pid to that shape, and neither requires the null path that real pymaxim at the lock will take.

**Failure scenario:** parts 3 to 9 are tested only on non-null, double-shaped pids. At the swap, real Maxim sends null. OD-EA16's "every minted pid settles exactly once" passes vacuously, the efference copy joins nothing, and no test was ever red for it. Or the double's pid shape differs from `PhysicalEventId` and the codec's "isn't a pid" refusal rejects Maxim's own once G17 lands.

**Fix (unverified):** part 0 settles the pid field as `PhysicalEventId`'s three fields (or its join form) and keeps null as a legal value. Part 3's double has a null-pid mode with a golden fixture. Whatever then breaks downstream (the OD-EA16 gate, efference attribution) is a named strict red gate in part 5.

### D4 SHOULD-FIX: part 5 cites "A future bar is tracked, never dropped" but can't satisfy it for every gate it writes

**Where:** `agents_5_gates.md` scope ("Each names its Phase 3 item") and "Files you may touch" (`roadmap.md`: "each gate's Phase 3 row's status").

**Defect:** the rule asks for three things per gate:
- a Phase 3 row with the trigger that flips it;
- a passing test that the membrane carries the stimulus;
- a note citing the Maxim plan.

The roadmap has rows for OD-A15 (red-first 4), OD-EA7 and OD-A20. It has none for red-first 5 (credit shares at two step rates: grep `credit` finds OD-A16 only, which is about receipts) or for wall-clock forgetting (Phase 4 prose `roadmap.md:414–418`, "stays with #1361 Q5", no OD row). OD-A20 is *declined* by Maxim, so it has no flipping trigger.

The brief only lets the session edit an existing row's status, so it can't add the missing rows. It names "a passing control", which isolates the gate's cause, but no membrane test. It also doesn't ask the session to classify each gate as one of CLAUDE.md's three kinds, and determinism and verification are never future bars, which matters for red-first 4's state digest. B31 is backlog-only, so no lint catches any of this.

**Failure scenario:** gates ship with reasons naming "#1361 Q5" or nothing. The bar is tracked nowhere a trigger can flip it, which is what the rule exists to stop.

**Fix (unverified):**
- Map each gate to its row in the brief: 4 → OD-A15; 5 → a new row or an existing one named; 6 → OD-A18; EA7 → OD-EA7; A20 → OD-A20 as a known divergence; forgetting → a row for #1361 Q5.
- Allow adding the missing rows.
- Require, per gate, the membrane test and the gate's kind.

### NITs

- **N1:** O228 still reads "Every code part starts after O205's status pass merges". The fold moved the gate to "the pass plus its fold (NW1, NF-2, TB-1)", and for parts 6 and 7 the `openai` lock as well, in the audit, the roadmap row and the briefs. Nothing in the tree records that later ruling. Trigger: before this branch's commit.
- **N2:** part 6 item 4 cites "O205's pass measured a cancel at 1.0 s ending as `BackendTimeout` at 1.07 s". Nothing in this tree records that measurement. Cite its committed review file once it merges, or mark it relayed. The cancel mechanism itself checks (`utils/http.py:707`, read; reads only, since writes are "NOT sliced", which the corrected §2.5 should keep). Trigger: part 6's re-derivation.

## Citations carried

- `citations_135.md` CHANGED rows (spot-read at `v1.3.5`):
  - #1902's `_CancelledRead` is at `http.py:707`; carried to part 6 item 4.
  - Nine direct `BackendError` subclasses (`types.py:156–303`, `LocalModelUnavailable` `:223`, `AutRouterUnavailable` `:269`); carried to part 6 item 6.
  - No `def advance` under `embodiment/`; carried to part 0 item 5.
  - `strict_address_check` is in part 7. The remaining CHANGED rows are in part 0 item 5.
- Correctly placed.
