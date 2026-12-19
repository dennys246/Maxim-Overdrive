# Round 1, Bio-faithful integration

Verdict: the core Maxim facts hold when re-run. OD-I15 makes a false claim about what Maxim knows and doesn't show that it reaches an NPC. Lesson 83 and §2 overclaim in three places. One BLOCKER, six SHOULD-FIX, five NITs.

## What I ran (offline, scratch clone at `2f6aeb16d`, env pointed at 127.0.0.1:9, `MAXIM_OFFLINE=1`)

- `probes/probe_b_teardown.py`, re-run: same output as the audit. `cat_food_eat` and `tool:use:scatter_seed` went from 0.5 to 0.25, then 0.125 at a second teardown that tagged nothing. `dog_pet` stayed at 0.5.
- `probes/probe_c_subsystems.py` with `FREEZE=1` under `PYTHONHASHSEED=1` and `2`. The NAc digest matched (`4cf9445bd764b909`). The Hippocampus digest differed. Maxim read the wall clock 24 times. No thread started.
- New probe, `bio_probes/probe_c_uuid.py`: the same run with `uuid.uuid4` replaced by a counter. The Hippocampus digest was then identical across both seeds (`510ddb06349c4a5a`). So in this script, frozen time plus uuid4 are the only sources of difference. Confirmed.
- I did not re-run probe (a). I read its output (`probe_a_off1.out`), which matches the audit: one `concept-extractor-worker` thread per factory path, turn 2's prompt holding only turn 2, and the read counts listed in N1.

## What I read at `2f6aeb16d` (confirmed)

- The deadlock: draft `:3-5`; candidates `:204-205` and `:417`; `maxim_review_v6.md` "SOUND". There is no Maxim plan or decision mentioning `embeddable`.
- The cadence: `release_1_3_7.md:15-18`.
- The SEM types: `git diff v1.3.5 2f6aeb16d` over `sem.py` and `audio_localization.py` is empty.
- `advance_experience` has 0 hits in `src`. `nac.py:3707` is `decay_eligibility`. `bio_stack.py:702` starts the workers unconditionally. `hippocampus.py:931` is `uuid4()`. `tag_imagined_links` uses a substring match (`nac.py:2144`).

## Findings

### BF-1 BLOCKER: OD-I15 says Maxim names neither problem. Maxim's `src/` names the compounding, and an archived plan tracks it.

**Where:** `roadmap.md` OD-I15 ("none names the false match or the compounding", searched only in `docs/` and `DECISIONS.md`). Also `audit.md` §3, the BF5 paragraph.

**Defect:** `simulation/sim_teardown.py:752-756` already says "decay_imagined_links decays ALL imagined links per call, which compounds across a persistent agent's repeated campaigns". It points to a tracked follow-up in `docs/plans/archive/console_handle_campaign_injection.md:62-72` ("needs a session-scoped tag set"). The author's own notes (`maxim_audit.md` §3(b)) record both facts. The row drops them and searched only docs. That is the same miss CLAUDE.md's "Search Maxim before proposing" names (OD-I13's correction).

**Failure scenario:** the owner files OD-I15 as new. Maxim's reader points at its own comment and follow-up. The ask reads as unresearched, and the real new finding gets less weight. That finding is the substring false match: "cat" matches "scatter". The docstring only intends prefixes like "crystal_dragon" matching "crystal_dragon_bite".

**Fix (verified by reading `2f6aeb16d`):** split the row.
- The compounding becomes a question to the tracked follow-up, which has no live plan or issue. Cite `sim_teardown.py:752-756` and the archive lines.
- The substring false match stays the new defect. Cite `nac.py:2144-2146` and the probe.
- Add `src/` to the "searched" list.

### BF-2 SHOULD-FIX: OD-I15 doesn't show that an Overdrive NPC ever reaches the teardown. "On every run" overclaims.

**Where:** `audit.md` §3 ("on every run") and OD-I15's "Trigger here".

**Defect:**
- The tag-and-decay block is in `simulation/sim_teardown.py` and returns early when there is no imagination trigger (`if aut_imagination_trigger is None: return`).
- Its docstring says "An adopted persistent agent never reaches this step with a trigger".
- The probe called the two NAc methods directly, not the teardown or any NPC path.
- Content identity deferred BF5 for exactly this reason (`content_identity/delta_bio_faithful.md`, BF5 row: "whether the embedded build runs `ImaginationTrigger` or the teardown hook is not established"). The checklist line also asked to "run it", meaning the teardown. That question is still unanswered, yet the checklist state now reads "BF5 was probed".

**Failure scenario:** OD-I15 is filed as harm to a game NPC, on a path a host-driven persistent NPC can't take. Or BF5 is treated as closed while the real question stays open: does the embedded roster run `ImaginationTrigger`?

**Fix (unverified):**
- Say the mechanism is confirmed, and that reaching an NPC depends on whether the entry point's roster (OD-A11) includes `ImaginationTrigger` or this teardown.
- Keep BF5's trigger on that roster decision.
- Replace "on every run" with "on every teardown that has an imagination trigger".

### BF-3 SHOULD-FIX: lesson 83's "a host can't step it" doesn't match the run, and the deliberation path was never examined

**Where:** lesson 83's title and opening sentence, and `audit.md` §2, "Why relaxing O6…".

**Defect:** probe (a)'s own answer (`maxim_audit.md` §3(a)) was: "yes, a Maxim object can be built offline and called by a caller with no loop". `AgentPool.run_turn` is a synchronous call the host makes on its own step, and the router is one the host injects (the FakeRouter). What breaks O6 is different:
- the model is called inside the turn, not returned as a value;
- the worker thread;
- the wall clock;
- the turn is not deliberation.

Maxim's actual deliberation entry point, `MaximAgent.propose_intent` (`agents/maxim_agent.py:343`, called each pass at `runtime/agent_loop.py:186,1543`), wasn't looked at. It is synchronous, but it throttles on `time.time()` (`:352`). Its goals come only from `ExecAgent`'s background worker (`agents/exec_agent.py:1995-2005`, "the only production starter of goal proposals"). That is the real reason a host can't step Maxim's deliberation, and the lesson doesn't cite it. No Overdrive document mentions `propose_intent` (grep shows 0 hits).

**Failure scenario:** a later session reads "a host can't step it", tries `run_turn` per tick, finds it can be called, and decides the lesson is wrong. Or someone proposes driving `propose_intent` per tick, without knowing about the worker thread.

**Fix (verified by reading):** retitle the lesson along the lines of "…one model call with no memory, and Maxim's deliberation proposes on its own thread". Cite `maxim_agent.py:343,352` and `exec_agent.py:2004`.

### BF-4 SHOULD-FIX: "Today's Maxim would not close slice 2's gaps" is unfair on the body-speech gap, and OD-C21 to OD-C23 aren't in this tree

**Where:** `audit.md` §2, "Slice 2's four gaps" ("speech checked against the body, nothing (OD-C22)"), and lesson 83's last sentence.

**Defect:**
- Slice 2 fixed this gap on the input side, with the typed snapshot. Maxim already has an input-side mechanism: `Embodiment.body_state_prompt_parts` (`embodiment/body.py:794`, made forge-proof in 1.3.6, #1753), used by `agent_factory.py:451` and `agentic_runtime.py:964` behind `memory_hub.py:57::body_state_prompt_enabled()`, which is off by default. The author's notes record this ("Nearest: prompt carries a Body State section"). Read-only, I checked the upstream session's uncommitted OD-C22: it asks about this exact flag and calls for an input-side contract, not an output checker. So "nothing" misstates Maxim. The fair statement is that Maxim has the input half, off by default and unproven in a game.
- OD-C21 to OD-C23 exist in neither this branch nor `main`. They exist only as uncommitted work in `.worktrees/upstream-slice2`.

**Failure scenario:** the owner is told Maxim has nothing for body-grounded speech, then the upstream session's draft tells Maxim it has the flag. If this branch merges first, the lesson and the audit cite ids the tree doesn't hold, and a collision would renumber them.

**Fix (unverified):**
- Reword gap 2 as "input-side Body State prompt present, off by default; no check of what is said".
- Make this branch merge after `phase3/upstream-slice2` lands the rows, or cite the gaps by name with "the upstream session's rows" and no ids.

### BF-5 SHOULD-FIX: the status table mixes up two "B2"s and understates where #1150 stands

**Where:** `audit.md` §2, the row "Dispatch and settle (OD-A18, #1150) … B2 aimed at 1.3.8".

**Defect:** the "B2" in `release_1_3_7.md:31` is #1352, `baseline_floors`' bare loop. It is not the candidates doc's B2, which is #1150. #1150 itself is item 2 of 1.3.7's Line 3 (`release_1_3_7.md:127`). Its owner is fc (Q6, `:210`), and it sits ahead of #1352. But its 1.3.7 scope is "`execute_and_learn` importable without the bio modules", which may not be the dispatch/settle split OD-A18 needs.

**Failure scenario:** OD-A18 gets dated a release late, and nobody asks #1150's owner the one question that matters: does the 1.3.7 piece include the split?

**Fix (verified by reading):** state #1150's 1.3.7 placement and scope, and file the split as a question to #1150.

### BF-6 SHOULD-FIX: "nothing in the host, the log or the codec changes" when the double is swapped is a promise the tree doesn't support

**Where:** `audit.md` §2, the last paragraph, and lesson 83's "the swap to Maxim is a worker change".

**Defect:**
- The codec's kinds (`hello`, `step_output`, the ATR kinds) are built against our v7 draft.
- Maxim's stepped `think` (B1) has no design yet: `hybrid_arbitration.md` is still "PROPOSED … plan only", and it lands after 1.4.0 as "one design with hybrid §A.1b" (candidates `:276`).
- The checklist itself reopens the frozen agent half when B1 lands (S-S2, `checklists.md` around line 815).

**Failure scenario:** the owner picks this cut expecting real Maxim to be a worker-only swap. B1's actual design reshapes `step_output`, and the codec, log lanes and goldens all reopen.

**Fix (unverified):** say "built to v7 (SOUND at Maxim's v6 review); reopens under S-S2 when B1's design lands".

### BF-7 SHOULD-FIX: slice 2's four gaps have no red gate, and the double isn't held to Maxim's existing arrival shape

**Where:** `audit.md` §2 ("with the same tests"), §3 group G, and §4.

**Defect:**
- The audit presents the four gaps as what real Maxim will be tested on, but no group writes a test for any of them. Group G is red-first 4–6, OD-EA7, OD-A20, wall-clock forgetting and `_offline`.
- If these are bars this line owes, CLAUDE.md "A future bar is tracked, never dropped" requires, for each: a strict red gate naming its Phase 3 item, a Phase 3 row, and a passing isolating test that the membrane carries the stimulus (the listener and addressee, the body snapshot).
- If they aren't bars this line owes, the audit has to say whose they are (slice 3?) and give a trigger.
- Lesson 79 says "Maxim needs the listener's half". The audit settles the contract as "stays ours" and doesn't say where the listener-inference ask went.
- The author's notes (§6 item 4) recommended building the double's contract on Maxim's existing shapes, `publish_arrival(..., origin=, addressed=)` (#1729, #1928). The cut doesn't carry that. Without it, the double can invent an addressee or origin shape Maxim will never emit, which is the membrane-faithfulness risk.

**Failure scenario:** part 3's double ships its own addressee field. Real Maxim's `addressed: bool` doesn't fit it, and the "worker-only swap" turns into a stimulus-contract change.

**Fix (unverified):**
- Add a group B/C item: the arrival record mirrors `publish_arrival`'s required `origin` and `addressed`.
- Either add the four gaps to G as red gates under the rule, or defer them by name with an owner and a trigger.

## NITs

- **N1:** "read the wall clock 9 to 17 times per step". The measurement was 9 in `create_npc_agent`, 10 per `run_turn`, and 17 in `create_full_agent` and in each shutdown. These are lower bounds: `from time import time` aliases and `datetime` were not counted.
- **N2:** `agent_pool.py:430`: the `router.generate` call is at `:423`.
- **N3:** the "Experience clock … absent" row. `memory/experience_clock.py::ExperienceClock` exists (owned by Hippocampus, advanced by `ExperienceClockDriver` only inside `run_agentic_loop`). What's absent is #1361's NAc move. Reword the row label.
- **N4:** lesson 83's "on a world clock … never agree … because memory ids are `uuid4`". Even with the clock injected, Maxim still read the wall clock 24 times (`hippocampus.py:932`, `causal_link.py:347`). Unfrozen, the NAc also differed. Both causes count; my uuid-patched run confirms they are the only two.
- **N5:** red-first test 6 cites `tool_dispatch.py:1419`. At `2f6aeb16d` that line is unrelated code; `_observe_energy_cost` is `runtime/tool_dispatch.py:729`. The line predates this branch, but §1 says it corrects stale names.

## Checked and fair

- Calling it a deadlock is accurate. The fix is a hand-off Overdrive can make (take v7 into Maxim's records), and §2 rightly gives it to the upstream session.
- The H2 2027 estimate is labelled as an inference; Maxim records no date for 1.5.
- The cut adds no field to the SEM types and keeps the efference copy (part 9).
