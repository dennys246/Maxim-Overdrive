# Fold of round 1: the author's claims

The author's claim for each round-1 finding. The statuses below are the delta reviewers' (O25), each with its lens, read from
`delta_*.md` beside this file. Pre-fold text: the branch at `90262af9` plus round 1's working tree, kept as `prefold/branch.patch` in the
author's scratchpad. `audit.md` §3 now holds one parts table in place of the groups table, so most rows point there.

| Finding | Claim | Status |
|---|---|---|
| A1, E2, C-B2: formats freeze across parts | part 0 settles every format's field set (codec kinds with `purge`, snapshot and cancel; pid; `caused_by`; `Receipt` with `agent_down`; log segment and `session_id`); one part freezes each; `hello` and red-first 3 in part 3; later parts add behaviour only (§3) | A1 open, the log only (Arch); E2 fixed (Exec); C-B2 fixed (Conc) |
| A2, E3: no part moves the agent half | part 0 accepts `npcs_and_sem.md` §2–§7 and `boundaries.md` §7, §5.3, §8.3 (O202, O204), Bio-faithful among its lenses; O36 closed on the record; the 1.3.5 citation re-read in `citations_135.md` (§1 point 3) | fixed (Arch, Exec) |
| E1, C-S2: step 9 saves no agent state | part 11 waits on save v1 (Phase 4, O43) unless the owner rules otherwise; §1 point 2 and §5 | fixed (Exec, Conc) |
| C-B1: the host side of the channel has no part | part 8 owns the barrier, pump, outbox, ceiling and `hung`, D10's merge, host-level bounds and the overlap hooks; part 3 keeps codec-level bounds; §1 point 2 | fixed (Conc) |
| BF-1: OD-I15 misstates what Maxim knows | the row splits the new substring false match from the known compounding (`sim_teardown.py:752–756`, the archived follow-up), and searched `src/` too | fixed; residual raised as delta D1 (Bio) |
| BF-2: OD-I15's reach unshown | "on each teardown that has an imagination trigger"; reach waits on OD-A11's roster (§4, OD-I15) | fixed (Bio) |
| BF-3: lesson 83 overclaims "can't step" | retitled and reworded: callable, but one model call, and `propose_intent`'s goals come from `ExecAgent`'s thread (`maxim_agent.py:343`, `exec_agent.py:2003–2005`) | fixed (Bio) |
| BF-4: body-speech gap unfair; ids not in the tree | the Body State prompt stated, off by default; the upstream rows cited by name, not id (coordinator, 2026-12-19) | fixed (Bio) |
| BF-5: two B2s | the OD-A18 row names #1150's 1.3.7 placement and scope, and the split as a question to #1150 | fixed (Bio) |
| BF-6: "worker-only swap" promise | "built to v7 … reopens under S-S2 when B1's design lands" (§2) | fixed (Bio) |
| BF-7: slice 2's gaps have no gate; arrival shape | part 0 records the gaps as Phase 4 bars (Phase 1 has no NPCs) and puts the arrival record on `publish_arrival`'s `origin` and `addressed` | fixed; arrival half raised as delta D2 (Bio) |
| A3: no files or contracts per part | the table's "Files and contracts" column | open, the `maxim` import surface only (Arch) |
| A4: no caller for parts 1–7 | O19 cited; the idle cost stated (§3) | fixed (Arch) |
| A5, E10: line numbers | stated as `checklists.md` at `e48e5176` (header) | fixed (Arch, Exec) |
| A6: state paragraph restates the audit | cut to a pointer and the inspector items | fixed (Arch) |
| A7: "second half of 2027" | "after April 2027, with no upper bound Maxim records" | fixed (Arch) |
| E4, A8: totals | 16,400–21,300, the part sum; parts 1–7 10,000–12,900 | fixed (Exec, Arch) |
| E5: "O113's 1,500 to 2,500" | removed | fixed (Exec) |
| E6, C-N1: items in two parts; 713–722, 669–670 | each range has one part, or each half is named; 713–722 in part 7, 669–670 in part 5 | fixed, small residuals as delta N4 (Exec); fixed (Conc) |
| E7: items outside the section | each in a part (198, 211–213, 252–253, 257, 436–438, 826, O82) and listed in §1 point 5 | fixed (Exec) |
| E8: waits missing | 6.0b and 5b PR (3), (4) carried into "Starts after" | fixed (Exec) |
| E9, N1, N2: wall reads, `:430` | 10 per turn, 9 to build; `agent_pool.py:423` | fixed (Exec, Bio) |
| E11: W8/D6's line | `README.md:136` | fixed (Exec) |
| E12: `__init__.py` | named | fixed (Exec) |
| E13: size method | stated in the header | fixed (Exec) |
| C-S1: parts 7 and 9 hold save items | moved to part 11 | fixed (Conc) |
| C-S3: shared files | listed, with the split rule for `gate_rows.py` and `loaders.py` (§3) | open (Conc) |
| C-S4: 5b PR (2)'s head | `AGENT_DOWN` read at `08ca758f`; its receipt kind settled in part 0 | fixed (Conc) |
| C-S5: part 4 against step 7 | part 4 takes its log version from `main` at merge, as step 7 does | open (Conc) |
| C-S6: held rows' owner | part 1, after 5b PR (3) | fixed (Conc) |
| C-N2: the clock seam | part 0 names its one owner | open (Conc) |
| A9, C-N3: "S9, CS, 9" | "part 9" | fixed (Arch, Conc) |
| A10: "filed" | "recorded as OD-I15, not filed upstream" | fixed (Arch) |
| A11: the marker | part 8 removes `bridge.py:192`'s marker | fixed (Arch, Exec) |
| N3: experience clock row | "#1361's NAc move"; `ExperienceClock` noted | fixed (Bio) |
| N4: two causes | both named (§2, lesson 83) | fixed (Bio) |
| N5: `tool_dispatch.py:1419` | corrected in the checklist and §1 point 5 | fixed (Bio, Exec) |
| B's corrections (relayed 2026-12-19): addressing; the legible-refusal row | the listener's half is Maxim's (lesson 79); #1743's decline stated (§2) | author's |

## The delta round's findings: the author's folds

No BLOCKER in any lens. By the stop rule (README), no third round: these folds are the author's, unreviewed, and
whoever picks up a brief reads it against `delta_*.md`. Statuses are the author's.

| Finding | Fold | Status (author's) |
|---|---|---|
| Exec D1: deferrals 713–722 in the wrong part | split: D8, D9, D-5, C12 to part 6; D11 to part 8; D-S3, D-S5, E-S9, N1 to part 7; Phase 4 ones stay named | fixed |
| Exec D2, Arch N9, Bio N1, Conc N-N1: the fold ruling unrecorded, O228 stale | O229 (`phase1/inference-status`, unmerged) cited; branches `phase1/inference-fold`, `phase1/openai-lock`; O228 defers the triggers to §3; a Lock roadmap row; 1.07 s cites `status_pass.md` | fixed |
| Exec D3: one-agent refusal moved to Phase 4 | part 2 item 5 (769–770); part 11 keeps 766–769 | fixed |
| Exec N1, N2: exit greps that pass on `main` | part 4 greps its test module; part 0 reads the `codec.kinds` marker | fixed |
| Exec N3: `memory_hub.py:57` | `body_state_prompt_enabled` is defined at `:57` at `2f6aeb16d` (`git grep`) | rejected |
| Exec N4: residual overlaps | 689–694 but 692; 708–712; 728–732 but 729–730; 599–600 | fixed |
| Bio D1: OD-I15's "New" | a question to `substrate_learns_from_experience.md` Phase 2 (`:152–163`, revive trigger `:5`); §4 likewise | fixed |
| Bio D2: arrival record drops `source`, `origin`'s trust | part 0 names all three keywords and maps each speaker to an `InputSource`, trust stated | fixed |
| Bio D3: double's pid | part 0: `PhysicalEventId` shape, null legal; part 3: null-pid mode and golden; part 5: its red gate | fixed |
| Bio D4: part 5's future bars | each gate classed; rows mapped; missing rows added by part 5 | fixed |
| Arch N1: part 4 restates the lane key | defers to `sem_stimuli.md` §5 | fixed |
| Arch N2, A1 (log): log fields unowned | `sim_core.md` §14 owns them (part 0); part 4 carries them in its one bump | fixed |
| Arch N3, A3: `maxim` importers | parts 2 and 6 add allowlist rows, contracts and CLAUDE.md's line | fixed |
| Arch N4: code parts edit accepted contracts | the three 1.3.5 changes go to `phase1/inference-fold` (coordinator, 2026-12-19); parts 6–7 errata only | fixed |
| Arch N5, Conc N-N2: the lock step unscheduled | the Lock row | fixed |
| Arch N6: part 0's size; no file for items 3–4 | roadmap Phase 3 and 4 rows added to its files; size left to its first round | deferred (trigger: part 0's round 1) |
| Arch N7, C-S3: split order | no part grows `gate_rows.py` or `loaders.py`: `gate_rows_agents.py` (part 2), `gate_rows_inference.py` (part 6), loaders as own modules in `INPUT_GATES`; step 7 in the shared list | fixed |
| Arch N8: B34 exists | part 5 cites B34 | fixed |
| Conc N-S1, C-N2: two clock seams | part 2 builds the designed module (`npcs_and_sem.md` §1) with its exemption; part 6 waits on part 2 | fixed |
| Conc N-S2: part 1's contract before its package | part 1 starts after part 2 | fixed |
| Conc N-S3, C-S5: part 4 against step 7 | the rule in both briefs: `agents_4_log.md` and `7_protocol.md` item 1 (A13 against part 4's items 3–5; the coordinator found no branch changing that file) | fixed |
| Conc N-S4: two worker lifecycles | exit status refusals only; part 3 moves success to `hello`, re-points the tests, owns 725 | fixed |
| Conc N-N3: `lint_inputs.py` | listed in parts 2 and 3 | fixed |
| Conc N-N4: byte-at-a-time | the decoder's reassembly; the non-blocking writer is part 8's | fixed |
| Conc N-N5: `5b_code.md:12` stale | line 12 now says the agent line waits only as O228 orders (coordinator: no branch changes that file) | fixed |
| Inference fold's NW1 (coordinator relay) | checklist's rerun line and part 7 item 5 carry the per-request rule | fixed |

