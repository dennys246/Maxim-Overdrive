# Round 1, Executor

Verdict: not ready. The PR measurements and most Maxim citations check out, but two of the cut's dependency claims are false against the tree, the headline total doesn't match the audit's own tables, and the cut drops items the brief's Scope 2 names and double-assigns others.

Everything below was read in `.worktrees/agents-audit` (HEAD = origin/main = `e48e5176`) and in Maxim at `2f6aeb16d`. Line numbers for `checklists.md` are at `git show HEAD:`, the revision the audit cites.

## BLOCKER

**E1. `audit.md::§1 point 2`, `§3 group D′`, `§4 part 11`, and the checklist State paragraph: "crash recovery, replies across reloads, ATR-S8 and the seq high-water through a save wait on step 9 (`9_save_v0.md:33`)" is false.**
- `9_save_v0.md:33` is the log-segment item and says nothing about agents.
- `9_save_v0.md:3` reads "agent homes join in Phase 4 (O43)", and `:43` reads "**Not yours:** agent state (save v1, Phase 4, O43)".
- O43 puts the seq high-water "in the NPC's agent home, so a loaded save continues the sequence".
- So step 9 saves no agent home. The tests at checklist 760–770 ("save mid-run, load, and the next pid's seq continues"; "restore from the older save") can't be written on step 9's save.

Failure scenario: the owner approves part 11 "after S9, CS". The session starts after step 9 merges and finds no agent state in the save format. Part 11 is then unbuildable until save v1 (Phase 4) or a format decision this audit never raised.

The same defect reaches part 9. Its "replay ids" item (766–770) includes the high-water round trip through a save and "restores included". Part 9 starts after "8, 60b", with no save dependency at all, while §1 says that item waits on step 9. Fix (unverified): re-derive part 11's and part 9's triggers from O43/O45 and `9_save_v0.md:3,43`, and name who owns agent state in a save before Phase 4.

**E2. `audit.md::§3` ("the codec's kinds (C) freeze only with every ATR item a test or a kind (672–681)") against `§3 group D′` and `§4 parts 3 and 11`: the cut breaks the checklist's own precedence rule.**
- Checklist 672–673: "Before the codec's fixtures freeze, each of these is a test or a fixed codec kind", including ATR-S6 (the `purge(actor, session)` kind) and ATR-S8 (snapshot save; cancel pending intents).
- The cut puts ATR-S6's purge kind and ATR-S8 in D′ (part 11, after S9). The codec and its goldens freeze in part 3, before step 7.
- This contradicts the audit's own "freeze only with every ATR item" sentence.

Failure scenario: part 3 commits channel-codec golden fixtures without the `purge` kind. Part 11 must then bump the codec version and migrate, which is exactly what the precedence rule exists to prevent. Fix (unverified): either part 3 fixes the purge and save/cancel kinds (with tests) and part 11 adds only behaviour, or the audit states the version bump as a cost the owner accepts.

**E3. `audit.md::§3–§4` against `agent_line.md::Scope 2`: design-acceptance items the brief names are missing from every group and part.**
- Scope 2 requires "the design acceptance items O202, O204 and O205 give it".
- O202 ("Not yet: §7 and §5.3's agent rows … `phase1/agents` moves them, and §8.3 (presentation) with them") and O204 ("§2–§7 stay the frozen reference. `phase1/agents` moves them") are tracked at `checklists.md:41`: "`npcs_and_sem.md` §2–§7 and `boundaries.md`'s agent half and §8.3 (O204, O202): built by `phase1/agents`". This is the line's whole design move, and no group or part holds it.
- O204 also assigns two named open items to "`phase1/agents`' audit" itself: "O36's reopen of §6 closed on the record" and "Maxim citations re-read at the locked pymaxim" (O205 repeats the second). `audit.md` re-reads citations at `2f6aeb16d` (origin/main), not at the locked pymaxim, and never mentions O36.

Failure scenario: every part's brief is written from the cut, so no session owns moving the frozen agent half into accepted designs. The cut's "no format freezes across two PRs" claim then rests on design text that is still frozen and unaccepted. Fix (unverified): add these items to group A or a part, and either do the locked-pymaxim re-read and close O36 here or say why not.

## SHOULD-FIX

**E4. `audit.md::§1 point 1`, the checklist State paragraph (working-tree line 588), and the size tables: the headline doesn't match the audit's own arithmetic.**

| What | Low | High |
|---|---|---|
| The groups (A doc, B 2,000–2,500, C 3,000–3,500, D 3,500–4,000, D′ ~1,000, E 1,100–1,300, F 3,000–4,500, G 700–800, H 1,200–1,600, I 500–800) | 16,000 | 20,000 |
| Parts 1–11 | 16,200 | 21,300 |
| The audit's headline | 15,000 | 19,000 |

- Parts 1–7 sum to 10,300–13,600, which is correct.
- "6 to 8 times PR 4b" (2,000–2,500) gives 6–9.5 even on 15–19k, and 6.4–10.7 on the part sum.
- Parts 1 and 3 (C split) sum to 3,300–4,200, which is more than group C's 3,000–3,500.

Failure scenario: the owner sizes the line from a figure 1,000–2,300 lines under the sum of the parts. Fix (verified by the sums above): restate the total as the part sum, or reconcile the group and part ranges.

**E5. `audit.md::§4` intro: "each a session's PR at O113's 1,500 to 2,500 lines" is unsupported and untrue of the cut.**
- O113 states no per-part range. It measures PR 4b at "about 2,000 to 2,500". A grep of `docs/` finds "1,500 to 2,500" nowhere else.
- Part 5 is 700–800, part 4 is 1,300–1,600, and parts 7, 10 and 11 start at 1,200.

Fix (verified by grep): cite the source of the range, or drop it.

**E6. `audit.md::§3` group table: items sit in two groups, and line 735 is misattributed.** I checked against `git show HEAD:docs/plans/checklists.md`.

| Checklist lines | Groups claiming them |
|---|---|
| 640–646 | B (638–646) and D (640–648) |
| 648 (`offset_us`) | B and D |
| 633 | B (632–633) and E (…, 633) |
| 659 (OD-EA7 step-and-park) | C ("worker's checks 654–662") and G |
| 692 (`_offline`) | C (latch 689–696) and G |
| 695–696 (Windows) | A and C |
| 676–678 | C (codec 672–681) and D′ |
| 743 | A and D′ |
| 760 | D (747–770) and D′ |
| 800 | A (772–800) and G (800–807) |

- Line 735 is "The channel codec: … committed golden fixtures, and a Hypothesis round-trip property". The audit files it under B as "the `BoundFrame` codec, goldens and property", while C (part 3) owns the channel codec. Two parts can now each believe they own the codec goldens, or neither does.
- Unassigned lines:
  - 713–722: the deferred delta findings, whose trigger is "writing that test in this step". F claims only 698–712.
  - 669–670: `raises=` on every red gate, and its standards-backlog proposal.

Failure scenario: part briefs written from the group table duplicate or drop tests. OD-EA7's real-pymaxim gate is the clearest case: in part 3 or part 5? Fix (unverified): one owning group per line range, by sub-item.

**E7. `audit.md::§3–§4`: items whose trigger is this line, but which sit outside the section, are missing.** The audit takes `checklists.md:426` (Unicode pin) and `:429` (ink), so it did look outside the section. It omits:
- `:198`: stimulus rows' units, "but for stimulus rows, `phase1/agents`".
- `:211–213`: "At `phase1/agents`, which builds receipts: layer 6's mapping of `no_igniter`, `over_item_max` and `no_regulation` …, each case tested; T11 sweeps a grab at each target variant, then each held act".
- `:252–253`: whether a refused agent build is a `join` line plus `agent_failed(build)` or its own line, which bears directly on O184 W1 in part 4.
- `:257`: D-BF5, the douse Known gap naming NPCs, with trigger "`phase1/agents`' design" (O209).
- `:436–438`: guest text's hidden channels and the trailing-space reply, with trigger "the first guest text an NPC reads (`phase1/agents`)".
- `:826`: `max_cognition_divisor` from this line's delivery bound.
- O82: `phase1/agents`' first review round sets the reviewer statuses of `reviews/npc_inspector/fold_delta.md`.

Fix (verified by `grep -n "phase1/agents\|agent line"` over HEAD's checklist): add each item to a group, or say why it's excluded.

**E8. `audit.md::§4`: some "Starts after" entries omit their group's waits.**
- Group B waits on "T11's object-only target 60b", but part 2 starts after "O205, 0, 5b2" and the before-step-7 prose doesn't mention 6.0b.
- Group D waits on "5b2, 5b3", but part 8 lists "S7, 3, 4". 5b2 comes in through part 4, but 5b3 is never named.

Failure scenario: part 2 or part 8 starts before 6.0b or 5b PR (3) and can't write the T11 object-only leg or the held-act tests. Fix (verified by comparing the two tables): carry the waits into "Starts after".

**E9. `audit.md::§2` and `docs/lessons/83-*.md`: two Maxim citations are wrong.**
- "Maxim's code read the wall clock 9 to 17 times per step" misreports the probe. The probe notes (`<scratchpad>/maxim_audit.md`) record 9 reads in `create_npc_agent`, 10 per `run_turn`, 17 in `create_full_agent` and 17 per shutdown. Per turn it was 10; 9 and 17 are construction and shutdown.
- "one synchronous model call inside the turn (`agent_pool.py:430`)": at `2f6aeb16d`, `router.generate` is at `agent_pool.py:423` (`git show 2f6aeb16d:src/maxim/runtime/agent_pool.py`, and `grep -n` in the run clone, whose HEAD is `2f6aeb16d`). Line 430 is the `ModelInferenceError` raise. The probe notes carry the same wrong line.

Failure scenario: lesson 83 is pushback evidence for Maxim, and a Maxim reviewer checking either number finds it wrong. Fix (verified): "10 per turn (9 to build, 17 per full-agent build or shutdown)" and `:423`.

## NIT

**E10. `audit.md` throughout: its checklist line numbers are HEAD's, but this branch inserts 10 lines at `checklists.md:587`.** On the merged file every cited line from 587 on is off by 10. The audit says "read at `e48e5176`" but never says its line numbers are at that revision. Fix (verified with `git diff HEAD -- docs/plans/checklists.md`): say so, or cite `checklists.md@e48e5176:NNN`.

**E11. `audit.md::§3 group D′`: "W8/D6 … (SEM 5a README:160)" points at the wrong line.** W8 and D6's trigger is at `docs/design/reviews/sem_5a/README.md:136`. Line 160 is an unrelated D6 note about goldens.

**E12. `audit.md::§1 point 1`: "`core/stimuli/` holds only `lanes.py`"** overlooks `__init__.py`. Harmless, but the claim is literal.

**E13. `audit.md::§3` sizes: the method isn't stated.** The figures reproduce exactly as `.py`-only lines added plus deleted under `src tests scripts`: #165 1,679; #110 1,591; #112 1,105; #120 3,429; #178 2,121; 5b PR (2) at `f55bfbbc` from merge-base `da1593aa`, 5,501. Counting all files under those paths gives 1,746, 1,591, 1,121, 3,521, 2,344 and 5,633. The goldens and YAML that this line's format items require (codec goldens, `data/agents/`) are therefore outside the analogy. Fix: state the method.

## Checked and true

- `bridge.py:192` holds the `TEMPORARY(phase1/agents)` marker.
- `simcore/core/text.py:165` is `player_text`. It has no caller in `src` or `scripts` (only a comment at `refusals.py:68`) and is tested in `tests/test_text.py`.
- None of `AgentPort`, `BoundFrame`, `Receipt`, `stimuli.wire`, `adapters/agents` or a scripted double appears in `src`, `tests`, `scripts` or `spikes`.
- `slice2_server/ai.py` is 169 lines.
- `fold_check.md:4` asks a reviewer for statuses.
- `embeddable_agent_DRAFT.md:3–5` is as quoted.
- D2-S6, D2-N1 and D2-N2 each say "defer to `phase1/agents`".
- The roadmap's OD-A1 row says "S3–S6 are in 1.3.6".
- At Maxim `2f6aeb16d`:
  - `execute_and_learn` is at `tool_dispatch.py:1663`.
  - `decay_eligibility` ("Called on each tick") is at `nac.py:3707`.
  - `tag_imagined_links` is at `nac.py:2122`, and its basename substring match is as described.
  - `sim_teardown.py:770–773` is as described.
  - `uuid4` is at `hippocampus.py:931`.
  - `start_background_workers` is at `bio_stack.py:702`.
  - No `advance_experience` exists in `src`, and no `event_id.py` exists.
  - The SEM files show no diff from v1.3.5.
  - `overdrive_refactor_candidates.md:250–278` and `:417` are as quoted.
  - `experience_clock_decay.md:250` and `reachy_dm_app.md:39` are as quoted.
  - `release_1_3_7.md:15–16` gives the cadence.
- The part 1–7 sum is right.
- Parts 3, 4, 5, 7, 10 and 11's "Starts after" are consistent with their group waits, apart from E1 and E8.
