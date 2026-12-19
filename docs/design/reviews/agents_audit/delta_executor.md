# Delta round, Executor

Verdict: every round-1 Executor finding is fixed against the tree, and no BLOCKER is new. Three SHOULD-FIX findings are new: the deferrals 713–722 sit in the wrong part, two start gates can't be checked from the tree, and the worker's one-agent rule moved to Phase 4. Four NITs are new.

**What I read.** The tree is `phase1/agents-audit` at `57e4cf5b`. The staged diff was committed during this round as `57e4cf5b` on top of `d157d256`, and its `+/-` lines match `delta/staged.diff` exactly. Checklist lines are `git show e48e5176:docs/plans/checklists.md`. Maxim was read by `git show` at `2f6aeb16d` and at `v1.3.5` (`36b4fd95`). I read nothing in any other worktree. Phase 1 objects `f55bfbbc` and `08ca758f` were read by `git ls-tree` and `git grep` from this worktree only.

## Status of round 1's Executor findings

| Finding | Status | Read from the tree |
|---|---|---|
| E1: step 9 saves no agent state | fixed | §1 point 2 cites `9_save_v0.md:3`, `:43` and O43. Part 11 starts after "save v1 (Phase 4, O43)". No save item is left in part 9, and part 7 item 5 sends its save items to part 11. O228 records the Phase 4 placement. |
| E2: codec kinds freeze before ATR-S6 and S8 | fixed | Part 0 settles `purge`, snapshot save, cancel pending, `hello` and the frame per perceiver. Part 3's brief item 1 freezes "every kind, including those whose behaviour lands later". The behaviour goes to part 11. |
| E3: the design move, O36 and the 1.3.5 re-read | fixed | Part 0 holds O202 and O204's acceptance, with Bio-faithful among its lenses. O36 is closed on the record, which I checked at `embeddable_agent_DRAFT.md:3–5` (v7, SOUND, O45). `citations_135.md` re-reads the citations at `v1.3.5 = 36b4fd95`, and `git rev-parse` confirms that hash. |
| E4: totals | fixed | Parts 1–7: low 2,000+1,500+1,800+1,200+700+1,800+1,000 = 10,000, high 2,500+1,800+2,200+1,500+800+2,500+1,600 = 12,900. Parts 8–11 add 6,400–8,400, for 16,400–21,300 overall. All of these match the text. The 15–19k and "6 to 8 times PR 4b" claims are gone (grep). |
| E5: "O113's 1,500 to 2,500" | fixed | No match in the audit or the briefs (grep). |
| E6: ranges in two groups; 735; 713–722 and 669–670 | fixed, with small residuals (N4 below) | 640–648, 633, 659, 743, 760 and 800 now each have one part or named halves. 735 is part 3's, 713–722 part 7's, 669–670 part 5's. |
| E7: items outside the section | fixed | 198 and 211–212 are in part 1, 213 and 436–438 in part 9, 252–253 and 257 in part 0, 826 in part 8. O82 is part 0's item 6. All are listed in §1 point 5. |
| E8: waits missing | fixed | Part 9 waits on 6.0b and 5b PR (4). Part 1 waits on 5b PR (2) and (3), and part 8 gets them through part 4, then part 1. |
| E9: wall reads and `:430` | fixed | The audit and lesson 83 now say "10 per turn (9 to build)" and `agent_pool.py:423`. Line 423 is `router.generate(...)` at `2f6aeb16d`, which I checked. `maxim_agent.py:343` (`propose_intent`) and `exec_agent.py:2003–2005` (the worker thread) also check out. |
| E10: line numbers' revision | fixed | The header now reads "Checklist lines are `checklists.md` at `e48e5176`". |
| E11: W8/D6's line | fixed | `reviews/sem_5a/README.md:136` holds W8 and D6. |
| E12: `__init__.py` | fixed | §1 point 1 now names `lanes.py` and its `__init__.py`. |
| E13: size method | fixed | The header states the method: `.py` lines added plus deleted, with goldens and YAML outside the count. |

Other lenses' fixes I could check as facts: A11 is fixed (part 8 removes `bridge.py:192`'s marker). C-S1 is fixed. BF-1 is fixed: `sim_teardown.py:752–756` names the follow-up, `:770–773` tags and then decays by 0.5, and `nac.py:2122` and `:2144–2146` hold the substring match. N5 is fixed: `tool_dispatch.py:729` is `_observe_energy_cost` at `2f6aeb16d`.

I also checked part 6's claims at v1.3.5, and they hold. `BackendError` has nine direct subclasses (`git grep` over `src`). `LocalModelUnavailable` is at `types.py:223` and `AutRouterUnavailable` at `:269`, and neither has a row in `inference_gateway.md` §5. `http.py:688–750` is the #1902 cancel path. `openai` is in neither lockfile.

## New findings

### SHOULD-FIX

**D1. `agents_6_inference_1.md` against `agents_7_inference_2.md::Scope 6` and audit §3 part 7 "(713–722)": the delta-round deferrals sit in the part after the one that writes their tests.**
- Checklist 713's trigger is "writing that test in this step".
- Several of the deferrals are on tests part 6 writes: probe outcomes that are neither success nor fault (D8), a start ceiling (D9), collateral cost per kill (performance D-5), and slot reservation per function (C12). Part 6's brief covers cooldown, probe re-issue, the ceiling kill and §2.5's slots.
- Part 6's brief never mentions 713–722 (grep finds neither "Deferred" nor "713"). Part 7 says "each is written here when its test is".
- Outbox overflow per kind (D11) is a host outbox item, which is part 8's.

Failure scenario: part 6 writes the probe, ceiling and slot tests without D8, D9 and C12. Part 7 then reads "when its test is written", finds the tests already merged, and the trigger has passed in a part that didn't carry it.

Fix (verified by reading both briefs and checklist 713–722): split 713–722 by named halves. D8, D9, D-5 and C12 go to part 6, D11 to part 8, the trust, executor and determinism items to part 7, and the Phase 4 ones stay named.

**D2. `57e4cf5b`'s new start gates: `O228` is now stale, and two gates can't be checked from the tree.**
- O228's body says "Every code part starts after O205's status pass merges". The fold widened that, in audit §3, the roadmap's Agents row and briefs 1, 2, 6 and 7, to "the pass **and its fold session (NW1, NF-2, TB-1)**", with parts 6 and 7 also "after the `openai` lock step".
- O228 is a second statement of the cut's trigger (one owner per contract), and it now disagrees with the owner section it cites.
- The tree has no record of the fold ruling:
  - no decision record;
  - no branch;
  - no roadmap row for the fold session or for the `openai` lock step.
- NW1, NF-2 and TB-1 are not inference-placement ids anywhere in `docs/`. NF-2 elsewhere is fire_solid's.
- The measurement "a cancel at 1.0 s ending as `BackendTimeout` at 1.07 s" (part 6 item 4) cites a status pass that isn't on this branch or on `main` (`grep -rn 1.07 docs/` finds no match).

Failure scenario: a part 1 session runs its "Start when" check and can't tell whether "the fold session" has merged, or which branch it is. It then either guesses or stops. Part 6's session cites a measurement it can't find.

Fix (unverified): record the owner's 2026-12-19 ruling as a decision, amend O228 or have it defer to audit §3, and give the fold session and the lock step each a roadmap row and branch name that the briefs cite.

**D3. Audit §3 part 11 "(766–770)": the one-agent-per-worker test went to Phase 4 with the save items.**
- Checklist 769–770 ("a worker steps one agent on one thread, never a pool: a test that a worker refuses to build a second agent") is a determinism rule for the worker. It is not a restore item.
- Moving all of 766–770 to part 11 (C-S1's fold) defers it past every part that builds and drives the worker, which is parts 2, 3, 5, 8 and 9.

Failure scenario: part 3's double or part 8's host builds two agents in one worker, and nothing refuses it until Phase 4.

Fix (verified by reading 766–770): name the halves. 769–770's refusal goes to part 2 or part 3, and the ids and high-water go to part 11.

### NIT

**N1. `agents_4_log.md::Exit test`: `grep -qn 'bound' src/simcore/host/replay.py` already passes on `main`.** Line 19 reads "as bound (O191, O195)", so the step can't fail. Fix (verified): grep for a symbol part 4 adds, or drop the line.

**N2. `agents_0_design.md::Exit test`: `grep -q 'purge' docs/design/npcs_and_sem.md` already passes.** There are three matches today. Only the `agent_down` half can fail (zero matches in `sem_stimuli.md`). Fix (verified by count): grep the `codec.kinds` contract marker at `npcs_and_sem.md:707` for `purge` and `hello`. That marker is also the vocabulary `lint_contracts.py` registers, which part 0 has to update anyway.

**N3. `audit.md::§1 point 4` and `memory_hub.py:57`.** "Off by default (`memory_hub.py:57`)" points into a docstring. At `2f6aeb16d` the function `body_state_prompt_enabled` is at `:55` and the environment read is at `:78`. The claim itself holds.

**N4. Residual overlaps with no named halves in audit §3's table** (the halves are named in the briefs except where noted):
- 692 sits in part 2's "latch (689–694…)" and in part 5's `_offline (692)`. Part 2's brief does name its half.
- 707 sits in parts 6 and 7. Part 7's cache items start at 708.
- 728–732 (part 2) contains the hash exemption 729–730, which part 3 also writes.
- 601 sits in parts 4 (599–601) and 9 (601–602).

Each is a one-word edit: "689–694 but 692", "708–712", "728–732 but 729–730", "599–600".

## Checked and true (new text)

- Every brief's "Start when" matches audit §3's "Starts after":
  - part 0: now;
  - part 1: O205 and its fold, 0, 5b PR (2), 5b PR (3);
  - part 2: O205 and its fold, 0;
  - part 3: 1 and 2;
  - part 4: 1 and 5b PR (2);
  - part 5: 3;
  - part 6: O205 and its fold, 0, the lock;
  - part 7: 6.
- The roadmap row agrees.
- Every exit-test path exists: `test_tooling_config`, `test_formats`, `test_isolation`, `test_determinism`, `test_input_allowlist`, `test_replay`, `test_intent_log` and `test_validation`.
- `-k 'red_gates'` selects `test_red_gates_are_strict_and_warnings_are_errors`.
- No current `tests/` name or `tests/fixtures/` entry matches `stimuli`, `agents`, `inference` or `dial`, so those greps and `-k` selections can fail (pytest exits 5 on none collected).
- `core/lines.py` and `host/log_header.py` exist at `f55bfbbc` and `08ca758f`.
- `AGENT_DOWN = "agent_down"` is at `08ca758f:src/simcore/core/refusals.py:108`.
- 5b's PR (2)–(4) contents match O201 R4.
- `slice2_verdict.md`'s "What the scripted AI could not do" section exists, and so do `reviews/npcs_v3_1/`, `lock_135/README.md` A3 and `npc_inspector/fold_delta.md`.
- Word budgets hold: `audit.md` 2,357 and `citations_135.md` 2,949 (review reports, 3,000 maximum), and the briefs at 480–888 (plans, 2,500 maximum).
