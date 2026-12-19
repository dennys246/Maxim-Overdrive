# Delta round, Architecture

Verdict: no BLOCKER. Nine of round 1's eleven findings are fixed. A1 is open but now covers the intent log only, and A3 is open but now covers the `maxim` import surface only. There are five new SHOULD-FIX findings and four NITs, all in the briefs.

Read at the worktree: HEAD `57e4cf5b`, which carries the staged part, plus the four delta diffs, the eight briefs, O228 and `citations_135.md`. I ran only `cat`, `grep`, `sed`, `wc`, `ls` and `git ls-tree` / `git cat-file` on `f55bfbbc` (a read of this repository's objects).

## Round 1 statuses (set by this reviewer, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| A1: formats freeze across PRs | **open** (log only) | **Fixed for the codec:** `agents_3_codec.md` item 1 has every kind, including `purge`, snapshot and cancel, the frame per perceiver, the pid and `caused_by`; `hello` and red-first 3 are in part 3. **Fixed for `Receipt` and `BoundFrame`:** part 1 builds "to the field sets part 0 settled". **Fixed for 638–646:** the halves are named (part 1 "638–642 but delivery", part 9 "640–641"). **Still open for the log:** part 4 bumps the log without the segment and `session_id` fields, so part 11 must bump it again (N2). |
| A2: no part moves the agent half | **fixed** | Part 0 accepts `npcs_and_sem.md` §2–§7 and `boundaries.md` §7, §5.3 and §8.3, with Bio-faithful among its lenses. O36 is closed on the record (audit §1.3), and the citations are re-read in `citations_135.md`. |
| A3: no files or contracts per part | **open** (narrowed) | The table now has its "Files and contracts" column, and part 2 names `adapters/agents/` and its sealed set. No brief names the change to the `maxim` import surface (N3). |
| A4: no caller for parts 1–7 | **fixed** | Audit §3 cites O19 and states the cost; each brief says "only callers are tests until part 8". Parts 8–11 are briefed after step 7 (O228). |
| A5: line citations | **fixed** | The header says "`checklists.md` at `e48e5176`", with the 10-line shift stated. |
| A6: state paragraph restates the audit | **fixed** | The paragraph is now a pointer plus the inspector items, which are state. |
| A7: "second half of 2027" | **fixed** | It now reads "after April 2027, with no upper bound Maxim records". |
| A8: totals | **fixed** | Summing the table gives 16,400–21,300, and parts 1–7 give 10,000–12,900. |
| A9: "S9, CS, 9" | **fixed** | It now reads "part 9". |
| A10: "filed" | **fixed** | Audit §4 says "Recorded as OD-I15, not filed upstream", which matches the roadmap row. |
| A11: the marker | **fixed** | Part 8's row says "removing `bridge.py:192`'s marker". |

## New findings

### SHOULD-FIX

**N1. `agents_4_log.md` item 1 restates the bound lane's key, and the copy is incomplete.**
- **Defect:** the brief says the key holds "the bindings' digest and the receipt version". The key's owner, `sem_stimuli.md` §5 (lines 277–278), defines it as `(npc_key, BoundFrame version, receipt-vocabulary version, bindings_digest, reduce version, bound row keys)`.
- **Failure scenario:** part 4's session builds a two-field key. Replay then accepts a log whose reduce version or bound row keys changed. That is exactly the refusal the part exists to add (item 2), and it would pass its own plants, because the plants vary only the fields the brief names.
- **Fix (unverified):** "the bound lane's key as `sem_stimuli.md` §5 defines it", with no field list. This is one owner per contract.

**N2. The intent log's agent fields have no named owner in part 0 and no freezing part.**
- **Defect:** audit §3 says "later parts add behaviour, never a field". Part 0 item 2 settles "the intent log's agent fields: per-NPC lanes, the segment number and `session_id`", but names no owner section. The log format's owner is `sim_core.md` §14, which is not in part 0's files. The segment and `session_id` are already stated in two places: `boundaries.md:452–453` and `npcs_and_sem.md:802`.
- **Defect, continued:** part 4 bumps the log (item 3) but lists segments and `session_id` only under "Not yours (part 11)". Unlike part 3's "every kind, including those whose behaviour lands later", it carries no instruction to freeze those fields now.
- **Failure scenario:** part 4 freezes log v3 without the fields. Part 11, in Phase 4, then bumps the log again and needs a migration, which is the A1 pattern for the log. Alternatively, part 0 writes the fields into `boundaries.md` §6 and part 4 writes them into `sim_core.md` §14, which gives two owners.
- **Fix (unverified):** part 0 names the owner section (give it `sim_core.md` §14, or move the text to one place). Part 4's item 3 adds: "with the segment number and `session_id` fields part 0 settled, their behaviour part 11's".

**N3. Two parts add `maxim` importers outside `bridge.py`, and no brief owns the rule they break.**
- **Defect:** part 2 builds a real-Maxim agent inside the worker in `adapters/agents/` (item 4). Part 6 builds `engine.adapters.inference`, which imports `maxim.models.language` (`inference_gateway.md` §1, line 30). CLAUDE.md's Layout says `sem/bridge.py` is "the only engine code that imports `maxim`".
- **Defect, continued:** part 2 may edit `CLAUDE.md` for "the determinism rule only", and part 6 may not edit it at all. Neither brief names the import allowlist row (`tests/test_input_allowlist.py`) or `maxim-through-adapters` (§1, line 35). That is what A3's fix asked for: name the `maxim` allowlist change in the first part that needs it.
- **Failure scenario:** part 2's gate goes red on the allowlist test, and its session edits CLAUDE.md beyond its licence. Or the allowlist is widened with CLAUDE.md left false, so the next reader trusts a claim about a trust boundary that is no longer true.
- **Fix (unverified):** part 2's files add "`CLAUDE.md` (the determinism rule and the `maxim`-importer line)" and an item naming the allowlist row and contract for `adapters.agents`. Part 6 does the same for `adapters.inference`.

**N4. Parts 6 and 7 change contracts that O205 has just accepted, inside code parts, with no design review.**
- **Defect:** part 6 item 4 rewrites `inference_placement.md` §2.5's slot rule ("fold the corrected rule into §2.5 in place before writing its tests"). Part 6 item 6 adds classification rows for `LocalModelUnavailable` and `AutRouterUnavailable` to `inference_gateway.md` §5, a closed vocabulary. Part 7 item 3 refolds IG §6.
- **Defect, continued:** these are contract edits made after the owner's acceptance (O205 plus its fold). The changes are already known: they are `citations_135.md`'s CHANGED rows. Audit §3's "part 0 settles every field once" doesn't cover them, and parts 6 and 7 have no Bio-faithful or design-review framing.
- **Failure scenario:** a code session decides the outcome class of `LocalModelUnavailable`, which decides whether a guest-present session refuses or degrades. That design choice then ships, reviewed only as code. Alternatively, O205's fold session, which is editing the same file now, accepts §2.5 with text this branch already knows is false.
- **Fix (unverified):** hand the inference CHANGED rows to O205's fold session, or to part 0 with those two files added to its list. Parts 6 and 7 then build to the accepted text and keep errata-only rights.

**N5. Parts 6 and 7 wait on an "`openai` lock step" that nothing schedules.**
- **Defect:** the step appears only in audit §1.4 and §3, in the two briefs and in the roadmap's Agents row. It has no roadmap row, no brief, no owner and no entry in audit §5's open items. Adding a dependency to `constraints/` is a lock move (O32 and O33, B66), which is the owner's decision.
- **Failure scenario:** part 6's session finds the trigger unmet with no step to wait on, and the order "0; then 2 and 6" stalls without anyone knowing it.
- **Fix (unverified):** add the lock step to audit §5 as an open item, with the owner as decider and a roadmap row as its home, or ask the owner now.

### NIT

**N6. Part 0 is unsized and holds six jobs, and two of its items have no file to write into.**
- **Unsized, six jobs:** part 0 is "paper", with no estimate. It folds three review reports (`reviews/npcs_v3_1/`) into a 15,804-word design without growth, settles five formats, makes seven rulings, records four Phase 4 bars, re-derives the citations and sets O82's statuses. That last one is a different review's business.
- **No file for item 4:** item 4 records Phase 4 bars, but part 0 may edit only "the Agents row" of `docs/roadmap.md`, not Phase 3 or Phase 4.
- **No file for Windows NPCs:** the Windows NPCs alternative, "a Phase 3 item", has no file either.
- **Trigger:** part 0's first review round. Name the roadmap sections, or split out 0b (rulings, citations, O82).

**N7. The order of the module splits contradicts itself.**
- **Defect:** the audit table splits `gate_rows.py` "here" in part 1 and `loaders.py` "here" in part 2. But the order runs parts 2 and 6 first and in parallel, and both briefs list both files with "split it first if…". Part 1 comes later.
- **Failure scenario:** two parallel sessions split `loaders.py` two different ways.
- **Fix:** name one splitting part per file that matches the order, and have the others start after it.

**N8. Part 5 item 6 asks for a standards-backlog proposal that already exists.**
- **Defect:** the item proposes a tooling test that fails on an `xfail` without `raises=`. That is B34 (`docs/standards_backlog/B34-testing-strict-red-gates.md`).
- **Fix:** cite B34, or build the check in part 5's `tests/`.

**N9. An owner ruling and a shared design section lack a record or an order.**
- **The fold-session ruling has no record:** the owner's ruling that a fold session (NW1, NF-2, TB-1) merges before acceptance gates four briefs, but no decision record in the tree holds it. NW1 appears only in this branch's files, and O228's trigger omits both it and the lock step.
- **Two sections edited in place by two steps:** part 0 and step 7 both edit `boundaries.md` §5.3 in place (`7_protocol.md:79`). Part 4 and step 7 both edit `sim_core.md` §14. Part 4 serializes the log version, but nothing orders the §5.3 edits.
- **Fix:** cite where the ruling is recorded, or add it to O228 or a new record. Say which of part 0 and step 7 merges first.

## Checked, no finding

- **Word budgets:** `audit.md` 2,357 (≤3,000); `citations_135.md` 2,949 (≤3,000); briefs 480–888 (≤2,500); O228 208.
- **O228:** it has O223's front matter, `owner_section: []`, the owner's quoted words and the relay. It is indexed (`decisions/boundaries.md:115`) and names `audit.md` §3 as the cut's one owner rather than restating the table.
- **Brief form:** each brief has one stated job and follows `rules.md`'s form: scope, files, review lenses, ids, exit test, with a link to `rules.md`. Part 0's exit test holds the no-growth rule.
- **Files part 4 names:** `core/lines.py`, `host/log_header.py` and `core/text.py` exist at `f55bfbbc`, so part 4's files exist once 5b PR (2), its trigger, merges.
- **Shared files are serialized by order:** parts 1 and 4 (`core/stimuli/`), parts 2 and 3 (`adapters/agents/`) and parts 6 and 7 (the gateway).
- **Roadmap and state:** the Agents row matches audit §3, and the state paragraph points to the audit.
- **Lesson 83:** the retitle leaves no stale citation of the old slug.
