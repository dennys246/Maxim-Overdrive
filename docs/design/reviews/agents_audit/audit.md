# The agent line: what the tree owes, and the cut (audit at `e48e5176`, 2026-12-19)

The audit `docs/plans/next_steps/agent_line.md` asks for, in `reviews/planning_step6/audit.md`'s form, started before
step 7 under O223. Two independent readers produced its evidence, the author checked each load-bearing claim, and
round 1's four lenses (beside this file) reshaped the cut. The tree was read at `e48e5176`; 5b PR (2) is the unmerged
`phase1/bodies-state`, read at `f55bfbbc` and its `AGENT_DOWN` refusal at `08ca758f`. Maxim was read at `origin/main`
`2f6aeb16d` and run in a scratch clone: offline, every model and proxy URL at a closed local port, an audit hook that
saw no connect, lookup or spawn. **Checklist lines are `checklists.md` at `e48e5176`** (this branch inserts a state
paragraph, so later lines move by 10). **Sizes** are `.py` lines added plus deleted under `src`, `tests` and `scripts`,
by analogy to measured PRs (#165 1,679; #110 1,591; #112 1,105; #120 3,429; #178 2,121; 5b PR (2) 5,501), ±40%;
goldens and YAML are outside them. No Overdrive test was run; this step writes no code.

## 1. Corrections first

1. **The line is not one PR.** None of the section's items (`checklists.md:585–815`) is in the tree: `AgentPort`,
   `BoundFrame`, `Receipt`, `stimuli/wire.py`, `stimuli/schema.py`, `adapters/agents`, a worker, a channel codec and
   a scripted double appear nowhere in `src/`, `tests/`, `scripts/` or `spikes/`; `core/stimuli/` holds `lanes.py` and
   its `__init__.py` (#165). The parts below sum to about 16,400 to 21,300 lines.
2. **"After steps 5 and 7" understates it.** The host side of the worker channel (the barrier, the pump, the
   per-agent outbox, the wall ceiling and `hung`, the overlap gate's hooks; `npcs_and_sem.md` §6.3, §6.6,
   `sem_stimuli.md` §4.1, §4.3) is this line's, not step 7's: `7_protocol.md` builds none of it, so it comes after
   step 7, on its host loop. **Restore is not step 9's:** save v0 holds no agent state (`9_save_v0.md:3`, `:43`;
   O43), so crash recovery, replies across reloads, ATR-S8's behaviour and the seq high-water through a save wait on
   save v1, Phase 4, unless the owner rules an agent home into an earlier save. BF4 and ATR-S6's provenance bound wait
   on the content store; O215's entity rule on 6.0b; the stimulus and log items on 5b PR (2), whose head adds
   `AGENT_DOWN` (an act from an agent that failed and hasn't readied), which needs a receipt kind.
3. **The design comes before the code.** O204 keeps `npcs_and_sem.md` §2–§7 the frozen reference until "`phase1/agents`
   moves them", and O202 does the same for `boundaries.md` §7, §5.3's agent rows and §8.3 (`checklists.md:41`). No
   part held that move; part 0 does now. O204 names two items for this audit: O36's reopen of §6 is **closed on the
   record** (v7 folds Maxim's v6 review, verdict SOUND, under O45: `embeddable_agent_DRAFT.md:3–5`); the Maxim
   citations re-read at the locked pymaxim 1.3.5 are in `citations_135.md` beside this file.
4. **Every code part waits on O205.** Its status pass ran (2026-12-19), and the owner ruled that a fold session on NW1,
   NF-2 and TB-1 (NF-2 and TB-1 BLOCKER-class) merges before `inference_placement.md` is accepted (O229, merged with the
   pass, #181), so the gate is the pass plus that fold (`phase1/inference-fold`), which also folds the three inference
   contract changes `citations_135.md` found. Parts 6 and 7 also wait on the lock step that brings `openai` into
   `constraints/` (`phase1/openai-lock`; O229 and its known gap).
5. **Missing from the section, added as state:** the inspector's tests (O84: `npc_inspector.md` §1–§4 and §9; D2-S6,
   D2-N1, D2-N2, each deferred to this line by its reviewer); and items elsewhere whose trigger is this line
   (`checklists.md:198`, `:211–213`, `:252–253`, `:257`, `:436–438`, `:826`; O82's statuses of
   `reviews/npc_inspector/fold_delta.md`). Stale names: line 612's `engine.text.player_text` is
   `simcore/core/text.py:165`; line 620's `tool_dispatch.py:1419` is `_observe_energy_cost`, `tool_dispatch.py:729`
   at `2f6aeb16d`.
6. **Slice 2's scripted AI is not a start on this line.** `spikes/slice2/slice2_server/ai.py` (169 lines) is an
   in-process behaviour tree with oracle sensing. What carries over is game-side: the typed body snapshot
   (`session7.md`, lesson 46) and the named listener (O199).

## 2. What real Maxim in an NPC needs, and how far the cut gets

The owner's priority is real Maxim in the next slice's NPCs through the SEM bridge. **No cut of this line delivers
that, because what's missing is Maxim's.** O6 admits only an agent the host drives, called with world time and a
frame, returning intents and model requests as values, with no loop of its own. At `2f6aeb16d`:

| Need (O29's subset) | Status |
|---|---|
| The entry point and sealed roster (OD-A10, OD-A11) | absent; no Maxim plan or issue (searched `embeddable`, `embedded entry point`, `host-driven`) |
| The stepped `think` (OD-A15, cand. B1) | absent; the 1.5 hybrid line, undated, its design not written (`overdrive_refactor_candidates.md:250–278`) |
| Dispatch and settle (OD-A18) | absent (`execute_and_learn`, `tool_dispatch.py:1663`); #1150 is 1.3.7's Line 3 item 2 (`release_1_3_7.md:127`), scoped to an import cut, so whether it includes the split is a question to #1150 |
| #1361's NAc move (OD-A1: S3a, S3b, S4) | absent: `advance_experience` is not in `src`; NAc decays per pass (`nac.py:3707`). `ExperienceClock` exists, advanced only inside `run_agentic_loop` |
| Clock and ids (OD-A2, A4–A6, A8, A9) | partly: `AgentTime` and its lint in 1.3.5, 130 of 177 allowlisted wall reads pending; A4, A6, A8, A9 absent |
| Per-agent randomness (OD-A7); event ids (G17) | owned RNG merged after 1.3.6, the per-agent key after the 1.4.0 cut; `embodiment/event_id.py` absent |
| The thread guard (OD-EA7); `maxim._offline` | merged after 1.3.6, a check on Maxim's suite; shipped, POSIX only |
| The SEM types | unchanged since 1.3.5 |

Maxim's cadence (`release_1_3_7.md:15–18`, its owner, 2026-12-10): 1.3.7 mid-January to 1.4.0 in April 2027; the
stepped `think` follows in the 1.5 line, undated. **The earliest real-Maxim NPC under O6 is after April 2027, with no
upper bound Maxim records.**

**The deadlock, in both trees.** Ours waits on Maxim's acceptance (`embeddable_agent_DRAFT.md:3–5`); Maxim's A4 is
"built once Overdrive's embeddable-agent plan passes review" (`overdrive_refactor_candidates.md:417`). It passed
(SOUND) and no record says so. The owner ruled route (b), 2026-12-19: the plan goes into Maxim through its
three-lens review, carried by a Maxim session (in progress). That is the critical path, and it is not in
this cut.

**Why relaxing O6 would not buy it (run).** `AgentFactory.create_npc_agent` with `AgentPool.run_turn` built and ran
offline: each turn is one synchronous model call inside the turn (`agent_pool.py:423`), turn 2's prompt held nothing
of turn 1 (OD-B1), it starts a `concept-extractor-worker` thread (`bio_stack.py:702`), and Maxim's code read the wall
clock 10 times per turn (9 to build; lower bounds). Maxim's deliberation, `MaximAgent.propose_intent`
(`agents/maxim_agent.py:343`), throttles on `time.time()` and takes its goals from `ExecAgent`'s own thread
(`exec_agent.py:2003–2005`). `Hippocampus` and `NAc` driven directly start no thread, but two processes agree byte for
byte only with the wall clock frozen and `uuid4` (`hippocampus.py:931`) replaced. Lesson 83.

**Slice 2's four gaps at `2f6aeb16d`.** Whom speech is for: the environment declares it (`publish_arrival(addressed=)`,
#1928); the listener's inference is Maxim's half (lesson 79), and nothing infers it. Speech and the body: an
input-side Body State prompt exists (`embodiment/body.py:794`), off by default (`memory_hub.py:57`), with no check
of what is said. A model of another agent: a trust score no caller uses. A legible refusal: #1743's decision makes a
no-action answer a deliberate decline, run by no shipped loop and carrying no type, reason or addressee. The upstream
drafts session carries the rows for the last three. Today's Maxim doesn't close them; slice 2 closed two game-side.
Phase 1 has no NPCs (roadmap), so none is a bar of this line; each is a Phase 4 bar, and part 0 records them by name
with that trigger.

**How far the cut gets:** every part on our side of `AgentPort`, against the scripted double behind the real worker
channel, built to v7 of the contract, with real Maxim a strict red gate. Swapping in Maxim is a worker change only
until B1's design lands; then the frozen agent half reopens (S-S2, `checklists.md:809–814`) and the codec may too.

## 3. The cut, proposed to the owner

Each format's whole field set is settled in part 0 and frozen in the one part that builds it; later parts add
behaviour, never a field. Code parts 1 to 7 have tests as their only callers until part 8 joins them to the host:
that is O19's "the agent line, as tests". Where one checklist range is split, each part names its half.

| Part | Branch | Items (checklist lines) | Files and contracts | Lines | Starts after |
|---|---|---|---|---|---|
| 0 | `agents-design` | the agent half accepted: `npcs_and_sem.md` §2–§7, `boundaries.md` §7, §5.3, §8.3 moved (O202, O204), Bio-faithful among its lenses; every format's field set (codec kinds with `hello`, `load`, `purge`, snapshot and cancel; `step_output`'s pid; `caused_by`; `Receipt` with `agent_down`; the log's segment and `session_id`); the arrival record on `publish_arrival`'s `source`, `origin` (an `InputSource` per speaker, its trust stated) and `addressed`; the pid as `PhysicalEventId`, null legal; the log's agent fields at `sim_core.md` §14; the receipt key and OD-A20's redesign (O204, 772–773); frame retention (605); lock-135 A3; the Unicode pin; a refused build's line form (252–253); D-BF5 (257); slice 2's gaps as Phase 4 bars; Windows NPCs (695–696); O82's statuses | the design docs; review record | paper | now |
| 1 | `agents-stimuli` | `wire.py`, rows, site sets, binding validation, units (198), surfaces and plants (626–631); versions and gate rows for the binding table, `BoundFrame` and `Receipt` (632's half); one `Receipt`, its kinds and the refusal map (638–642 but delivery; 211–212); held-thing rows (623–625); `L_us` (649) | `core/stimuli/`; `pyproject.toml`'s contracts; `gate_rows_agents.py` | 2,000–2,500 | O205, 0, 2, 5b PR (2), 5b PR (3) |
| 2 | `agents-worker` | red-first 2 (616); environment, stdio, rlimits (ATR-S1, S10); the latch (689–694 but 692, 696's gap); real Maxim off the test process (683–687); one agent per worker (769–770); the child's coverage (724–726); the determinism rule and Philox (728–732 but 729–730); `data/agents/`, its provenance tags and key refusals (587, 737–741); the clock seam, `npcs_and_sem.md` §1's host-only timeout module | `adapters/agents/`, its sealed-set contract and allowlist row; `CLAUDE.md`'s determinism and `maxim`-importer lines; `test_determinism.py` and its seam exemption; `gate_rows_agents.py`, new; `lint_inputs.py` | 1,500–1,800 | O205, 0 |
| 3 | `agents-codec` | the channel codec, every kind, its version and gate rows (`welcome`, `step_output`: 632's half; 735), goldens and property; red-first 1, with its hash exemption, and 3 (615, 617); codec-level bounds: byte-at-a-time, half frame, NaN, ±Inf, `1e400`, `bool` (663–666's half); ATR-S3, S9, N1, N2 (672–681, kinds); the scripted double, its `PhysicalEventId`-shaped pid mint and null-pid mode (751–753); the worker's loop, `hello` carrying the seal, part 2's seal tests re-pointed, the loop's coverage (725); the worker's checks (654–662 but 659) | `adapters/agents/` | 1,800–2,200 | 1, 2 |
| 4 | `agents-log` | the bound lane's key, the refuse-on-bound branches and plants, per-NPC lanes, the header slots, tick-line bytes (591–598); replay naming an unknown version (633); O184 W1's refusal (599–600) | `core/stimuli/lanes.py`, `core/lines.py`, `host/log_header.py`, `host/replay.py`; takes its log version from `main` at merge, as step 7 does | 1,200–1,500 | 1, 5b PR (2) |
| 5 | `agents-gates` | red-first 4–6 (618–620); OD-EA7's step-and-park (659); OD-A20's gates, redesigned (775–798); wall-clock forgetting (800–807); `_offline` (692); `raises=` on every gate (669–670) | tests | 700–800 | 3 |
| 6 | `agents-inference-1` | the gateway on a scripted transport: the three files and their rejections, queues, policies, cooldown, probes, ceilings, the classification and outcome rows (698–707), to the text `inference-fold` accepted; the deferrals D8, D9, D-5 and C12 (713–722's half); O229's carried NW2, C-1, C-2 and N-P1, and the missing-model start check (O239), folded first | the inference adapter and its allowlist row; `data/`; `inference_wire` in `INPUT_GATES`; `gate_rows_inference.py` | 1,800–2,500 | O205 and its fold, 0, 2, the `openai` lock |
| 7 | `agents-inference-2` | caches, taint from guest strings, `NO_PROXY`, provenance bounds, the import set, the dial test (708–712 but save, rerun and purge); the deferrals D-S3, D-S5, E-S9 and determinism N1 (713–722's half; the Phase 4 ones stay named); O229's carried TB-2, folded first | the inference adapter | 1,000–1,600 | 6 |
| 8 | `agents-host` | `AgentPort` (removing `bridge.py:192`'s marker); the barrier, pump, outbox and its overflow per kind (D11, 713–722's half), ceiling and `hung`, D10's merge; host-level bounds (663–666's half); the overlap gate (650–653); BF3 (589–590); `max_cognition_divisor` (826) | `adapters/sem/bridge.py`, `host/`, `simulation.py` | 2,000–2,500 | step 7, 3, 4, 6; the viability law (O289) |
| 9 | `agents-delivery` | receipt delivery (640–641), gates T4, T5, T11 with held acts and the object-only target (643–644, 213), T12, coalescing and `offset_us` (645–648); frames never logged (634–635); stale credit (636–637); the efference copy's behaviour and settle invariant (747–750, 754–759); speech through `player_text` (612, 436–438); O184 W7 (601–602); D14 (667–668); O215 (603–604); the ink measure | `host/`, `adapters/agents/` | 2,000–2,500 | 8, 6.0b, 5b PR (4) |
| 10 | `agents-inspector` | `npc_inspector.md` §1–§4 and §9's tests; D2-S6, D2-N1, D2-N2 | `host/` | 1,200–1,600 | 8 |
| 11 | `agents-restore` | crash recovery (760–765); replay ids with restores and the seq high-water (766–769, not 769–770's refusal); replies and reloads (743–745); ATR-S6's purge and ATR-S8's behaviour; W8/D6 (`reviews/sem_5a/README.md:136`); part 7's save, rerun and purge items; save v1's format names the host header that holds the inference cache keys (IP §4.2; O230), which `boundaries.md` §7.1's list lacks, before this part builds; BF4 (607–610) | `host/`, `core/checkpoint.py` | 1,200–1,800 | save v1 (Phase 4, O43), the content store, part 9 |

**Before step 7:** part 0 now; parts 1 to 7, about 10,000 to 12,900 lines, once O205's pass and its fold have merged
with no BLOCKER unruled (§1 point 4), parts 6 and 7 after the `openai` lock step, and parts 1 and 4 after 5b PR (2) and
(3). **After step 7:** parts 8 to 10. **Phase 4:** part 11, unless the owner rules otherwise. Order: 0; then 2; then 6,
and 1 when 5b PR (3) merges; then 3, 4 and 7; then 5; step 7; then 8, 9 and 10. Parts beside each other share
`pyproject.toml`, `CLAUDE.md` and `test_determinism.py` with 5b PR (2) and step 7: each part merges `main` before its
gate. No part grows `gate_rows.py` (461 lines) or `loaders.py` (363), which step 7 also extends: part 2 adds
`gate_rows_agents.py`, part 6 `gate_rows_inference.py`, and each new loader is its own module in `INPUT_GATES`. Part 4
and step 7 both reshape the log's header and tick lines: whichever merges second rebuilds on the other's types.

**Why this cut.** It follows the contracts: part 0 settles every field once; one part freezes each format; the host
side comes when the host loop exists, so no part builds a second one. Its cost: twelve reviews, and parts 1 to 7
idle as tested capability until part 8, which step 7 reshapes if its hooks move.

## 4. BF5, probed (B44)

`NAc.tag_imagined_links` (`decisions/nac.py:2122`, the match at `:2144–2146`) tags a link whose signature contains an
imagined ref as a substring; `sim_teardown.py:770–773` then halves every tagged link on each teardown that has an
imagination trigger. Imagining `imagined/cat` halved `tool:use:scatter_seed` as well as `cat_food_eat` (0.5 to 0.25).
The matcher's fragility is known to Maxim: its deferred plan `substrate_learns_from_experience.md` Phase 2 (`:152–163`)
replaces it with a write-time flag, recording that it mostly misses; the false match (a world-real link discounted) is
new evidence for that plan, whose revive trigger is at its `:5`. The compounding is Maxim's known follow-up
(`sim_teardown.py:752–756`), kept by `experience_clock_decay.md:250`. Whether an embedded NPC reaches the teardown waits
on the entry point's roster (OD-A11). Recorded as OD-I15, not filed upstream.

## 5. Open items found here, not this step's

- The roadmap's OD-A1 row ("S3–S6 are in 1.3.6") and its timing paragraph: the upstream drafts session.
- Whether an agent home joins a save before Phase 4 (part 11): the owner.

