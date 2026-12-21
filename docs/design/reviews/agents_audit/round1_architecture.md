# Round 1, Architecture

Verdict: not ready. The cut splits the line's formats across several PRs while saying it doesn't, and no part takes on the agent-half design acceptance that O202 and O204 give this line. Two BLOCKERs, five SHOULD-FIX, four NITs.

Read at the working tree of `phase1/agents-audit` over `e48e5176`, covering the staged and unstaged diff and the untracked `audit.md`, `README.md`, lesson 83 and O223. Nothing was run except `git show`, `sed`, `grep` and `wc`.

## BLOCKER

**A1. `audit.md` §4, "Why this cut": "no format freezes across two PRs" is false against the checklist's own items.**
The cut freezes and then reopens the same formats in later parts:
- **The channel codec.** Part 3 freezes the codec. The checklist (`checklists.md` "Precedence", base lines 672–681) says: "Before the codec's fixtures freeze, each of these is a test or a fixed codec kind". It names ATR-S6, the `purge(actor, session)` kind, and ATR-S8, snapshot save and cancel. The audit puts both in group D′ (676–678), which is part 11, after step 9. ATR-N2's `hello` kind goes to part 1 ("C's process half ... `hello`"), while the rest of the codec goes to part 3. Red-first test 3, "the codec refuses a pickle", goes to part 1, which has no codec.
- **`step_output` and `Receipt`.** Part 2 (group B) takes the version and gate rows for `welcome` and `step_output` (W13, 632–633), but `step_output` is a codec kind, and the codec is part 3. Part 9 (the efference copy, 747–770) adds the invocation pid to `step_output` and `caused_by` to "every receipt and frame event". That changes the `Receipt` and `BoundFrame` formats that part 2 froze, and the codec that part 3 froze.
- **The intent log and its header.** Part 4 bumps the log format for per-NPC lanes and fills the header slots. Part 9 (replay ids: `session_id` derived from the log header with a segment number) and part 11 (each restore opens a new log segment) change the same log and header again.
- **One item in two parts.** Group B claims checklist lines 638–646 (receipts, gates, coalescing). Group D claims 640–648 (receipt delivery, gates and coalescing). The receipt gates and coalescing therefore sit in both part 2 and part 8.

*Failure scenario.* Part 3 merges codec goldens without the purge or snapshot kinds and without the pid. Part 9 or part 11 must then bump the codec version and regenerate the fixtures, or break the precedence rule. That happens across at least three PRs for the codec, three for the log, and two for `Receipt`/`BoundFrame`, each reviewed as "final". The owner approves a cut whose stated rationale doesn't hold.

*Fix (unverified).* Settle each format's full field set in one part: all codec kinds, including `purge`, `snapshot` and `hello`, the pid and `caused_by` fields, and the log's segment and `session_id` fields, even where their behaviour lands later. Alternatively, state each later bump as a planned version change with its migration and record it in the cut. Either way, rewrite the "Why this cut" sentence to match, and give the 640–646 items to exactly one part.

**A2. `audit.md` §1, §3 group A and §4: no part takes on the agent-half design that O202 and O204 give this line, so every code part builds contracts whose design owner isn't accepted.**
- O204 says `npcs_and_sem.md` §2–§7 "stay the frozen reference (O19). `phase1/agents` moves them".
- O202 says `boundaries.md` §7 and §5.3's agent rows are "Not yet ... `phase1/agents` moves them".
- `checklists.md` "Design acceptance" line 41 says "`npcs_and_sem.md` §2–§7 and `boundaries.md`'s agent half and §8.3 (O204, O202): built by `phase1/agents`".
- The checklist's "Reopening the frozen agent half (S-S2)" (line 819) allows only errata in those sections until a named trigger fires.

The audit treats O205 as the only acceptance gate (§1 point 3, the state paragraph's "every code part starts after O205's status pass"). It never mentions O202's or O204's agent half. Part 0 lists group A's paper rulings but names no section of `npcs_and_sem.md` or `boundaries.md` that it moves or reopens. O204 also names two items for this audit itself: "O36's reopen of §6 closed on the record" and "Maxim citations re-read at the locked pymaxim (`phase1/agents`' audit)". `grep` finds neither in `audit.md`, and neither appears in the checklist's state edit. The brief's scope item 2 explicitly asks for O202's and O204's items.

*Failure scenario.* Part 8 implements `AgentPort` and the worker channel (`npcs_and_sem.md` §6.6) against text O204 calls not accepted and S-S2 freezes to errata. Either the code becomes the de facto owner of the contract (one owner per contract is broken: frozen design plus code), or each part edits frozen §2–§7 text piecemeal across ten PRs with no design review.

*Fix (unverified).* Make the agent-half acceptance a named part, or part of part 0, with the sections it moves, its review lenses (Bio-faithful integration included, per "A design that changes the architecture is reviewed before code") and its place before the first code part. Close or carry O204's two audit items in `audit.md`, and add them to the checklist's state.

## SHOULD-FIX

**A3. `audit.md` §4 table: the cut gives no files, packages or contracts per part, against the brief's scope item 3.**
`agent_line.md` scope 3 asks for "each part with its trigger, its files and the contracts it settles". The table gives groups and line ranges only. As a result, the import-layer placement is unstated:
- `boundaries.md:127–131` puts agents in `engine.adapters.agents` with "a second sealed set: the agent step path" under the core's banned list and AST scan. No part names that package, its import-linter contract or its sealed-set scan.
- Part 8 says "`AgentPort` replacing `bridge.py:192`'s marker". That places the port in `adapters/sem`, while `boundaries.md:515` has the core define it and `adapters.agents` implement it.
- Part 5 (real `NucleusAccumbens` in a spawned worker) and part 1 ("real Maxim off the test process") import `maxim` outside `bridge.py`, the only engine module CLAUDE.md allows to. Neither part says which allowlist change (`tests/test_input_allowlist.py`, `lint_inputs`) it owns.

*Failure scenario.* Part 1 and part 3 each create agent modules in different packages, and the sealed-set contract lands in whichever part trips first, or in none.

*Fix (unverified).* Add a files/packages column and a "contracts settled" column, naming the import contract and the `maxim` allowlist change in the first part that needs them.

**A4. `audit.md` §4: parts 1–7 ship code with no caller on the shipped path for months, and the cut doesn't say so.**
Parts 2, 3, 6 and 7 (the stimulus wire, the codec and double, the inference gateway) land before step 7. Their only callers are tests until part 8 connects `AgentPort`, after step 7. "A fix ships with a caller" calls such code capability. O19 ("the agent line, as tests") may sanction this, but the audit neither cites it nor tells the owner that about 10,300–13,600 lines would sit uncalled. If step 7 changes the host loop's hooks, which part 8 depends on, that code is rewritten.

*Fix (unverified).* State the test-only caller for each part, cite O19 as the ruling that allows it, and name the step-7 interfaces that parts 1–7 assume.

**A5. `audit.md` §3 and §4 line citations point at the wrong lines in the tree this branch produces.**
The audit cites `checklists.md` lines at base (585–815). This branch inserts 10 lines into that section, so every citation is off by 10 after merge. For example, "(589)" BF3 is now line 599, and "line 612's `engine.text`" is now 622 and already fixed. Each part's brief will be written from these numbers.

*Fix (verified by `sed -n` at both revisions).* Cite at `e48e5176` explicitly ("lines at base"), cite by item name, or renumber after the edit.

**A6. `checklists.md` state paragraph: it restates waits and sizes that `audit.md` owns.**
The paragraph repeats the 15,000–19,000 estimate and the step-9, content-store, 6.0b and 5b2 waits. The part briefs will restate them a third time. When a fold changes the cut (A1 or A2 will), the copies diverge. The state should point to the audit, not restate it.

*Fix (unverified).* Reduce the paragraph to the state ("no item is in the tree; measured and cut in `audit.md`; BF5 is OD-I15") plus the link.

**A7. `audit.md` §2: "The earliest real-Maxim NPC under O6 is the second half of 2027" is more precise than the evidence.**
The same paragraph says the stepped `think` comes after the April 2027 1.4.0 cut, "undated", and that "Maxim records nothing that bounds it tighter". From those premises only "after April 2027, unbounded" follows. Lesson 83 does not repeat the date, but this is the sentence the owner will act on for slice 3. The rest of §2's argument, including why relaxing O6 buys nothing, is argued from a run: `AgentPool.run_turn` makes one model call with no memory across turns, starts its own thread and reads the wall clock, and `uuid4` ids break the tier-2 rerun's bit-for-bit promise (`boundaries.md:485`). It holds.

*Fix (unverified).* Write "not before Maxim's 1.4.0 cut (April 2027) plus the undated 1.5 hybrid line", or cite the source of "second half".

## NIT

**A8. `audit.md` §4: the line total doesn't match the parts.** The parts' sizes sum to 16,200–21,300 lines; the groups' sizes sum to 16,000–20,000. The claim in §1 and the checklist is 15,000–19,000. *Fix (verified by arithmetic):* reconcile.

**A9. `audit.md` §4, part 11, "Starts after": "S9, CS, 9" is ambiguous.** It reads as step 9 twice, or part 9. *Fix:* "S9, CS, part 9".

**A10. `audit.md` §3, BF5 paragraph: "the Phase 3 item is filed here as OD-I15" while the roadmap row says "Not filed; filing is the owner's go".** The two readings of "filed" conflict. The audit also restates OD-I15's numbers, which now belong to the roadmap row. *Fix:* "recorded as OD-I15 (not filed upstream)" plus a link.

**A11. The marker `TEMPORARY(phase1/agents)` at `bridge.py:192`.** The cut renames the line into `phase1/agents-*` parts but doesn't say which part removes the marker (presumably part 8) or that the roadmap's Phase 1 bullet stays the marker's listed step until then. *Fix:* name it in part 8's row.

## Checked, no finding

- **Scope.** Every touched file is within "Files you may touch" plus the records and regenerated indexes that `rules.md` allows. `agent_line.md` is in `next_steps/`, and the edit is O223's amendment.
- **O223.** It has the stub form, `owner_section: []`, and is filed in the boundaries log as earlier plan rulings were. It is 213 words against the 400-word decision budget, and the index was regenerated.
- **Lesson 83.** It has the "Working with Maxim" section and evidence/consequence form, at 304 of 500 words.
- **OD-I15.** It sits in tier A's "Issues now" with evidence from a run (B44) and its search terms (B22).
- **Word counts.** `audit.md` is 2,437 words (at most 3,000, matching the brief's exit test); `README.md` is 186.
- **The brief's limits.** The audit writes no design, and §5 hands its open items to owners with triggers.
