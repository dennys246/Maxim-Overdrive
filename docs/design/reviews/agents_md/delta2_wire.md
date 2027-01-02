# Delta 2 (on c8da66a1, 246c8c96, 52ca9522): Wire integrity

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

# Delta 2, Wire integrity: phase1/agents-md, c8da66a1 + 246c8c96 + 52ca9522

Reader: Wire integrity. Read in the worktree with the sealed pathspec on every content-printing command. I ran code in
a git-initialised copy of the export (`wire_repo`, now deleted) and narrow tests in the export itself. A
`PYTHONPATH=src:scripts` import printed the export's `scripts/lint_guards.py` and `lint_repo.py`.

## Contracts the delta touches

| Contract | Producer | Consumers | What each gets, before → after |
|---|---|---|---|
| Guards table (`docs/standards_guards.md`, rows keyed by AGENTS.md bold title) | table + `lint_guards.guard_rows` | `check_guards` ← `lint_standards.main` (gate) | Rows in a backtick fence or an HTML comment are now skipped. A malformed `|` line is refused. The new `CI reruns need the owner's go | B96` row joins (proved below) |
| Name list for check 11 | `lint_repo.tracked_names(root, ignored=True)` | `lint_standards.main` → `check_agent_docs` | Before: tracked and untracked only. After: ignored names too, and a wholly ignored folder as `dir/` |
| Inline-guard vocabulary | `INLINE_GUARD` | `check_guards` | Before: only `Guard:` was refused. After: any spelling is refused. Real AGENTS.md: PASS, no false positive |
| Backlog row B96 | record + generated index | guards row, O292, AGENTS.md rule | Consistent. The `rule:` text matches the bold title exactly |
| Citations rewritten in the merge | world_model.md (1), 3 gaps (4), known_gaps.md (4), test_tissue (2→1 plus a bodies §8.2 cite), test_warmth (1) | readers | See "Citations" below |

## Proofs on the shipped path

- **Baseline.** `scripts/lint_standards.py` on the copy prints `PASS (0 finding(s)); 28 (21 … partly), … 27`. That
  matches the counts claimed in D-A3, c8da66a1 and the merge message.
- **Mutation.** I added `CLAUDE.local.md` to `.git/info/exclude`, created the file, and deleted the `CI reruns` row
  from the guards table. The lint then gives `FAIL (2 finding(s))`: `AGENTS.md:241: 'CI reruns need the owner's go'
  has no row …` and `CLAUDE.local.md: a second instructions file …`, and review-only drops to 26. So both new pieces
  run through the gate's own `main`, not only through unit calls.
- **Probe of `git ls-files -oi --exclude-standard --directory`.** A folder holding only an ignored file
  (`sub/CLAUDE.local.md`) is listed as both `sub/` and the file, so the check catches it. A folder ignored by a
  folder pattern (`.claude/`) is listed only as `.claude/`, so `.claude/rules/a.md` and `.claude/CLAUDE.md` escape.
  The docstring admits this. The owner's global ignore (`**/.claude/settings.local.json`) does not trigger it.
- **Tests.** `tests/test_lint_standards.py -k` over the delta's new tests: 19 passed. `tests/test_lint_agent_docs.py`
  and `tests/test_records.py` run alone: 159 passed and 2 failed. Both failures are `git ls-files` exiting 128,
  because the export is not a git repository. That is an artifact of the export, not the branch. `test_records.py`
  now loads on its own (D-N1).

## Citations (merge 246c8c96 and 52ca9522)

#206 added 24 lines citing `CLAUDE.md`. Counted with `git diff <merge-base> 05556530`, 12 are in
`docs/design/reviews/bodies_code/pr3_heat/` (history) and 12 are live, matching the fold table. In those files no
live `CLAUDE.md` is left at 52ca9522 (`git grep`). Each rewrite points at text that says what it claims:

- world_model.md says "`AGENTS.md` … link here". AGENTS.md:34 links `world_model.md` §1.1.
- The gaps header cites "Known-broken behaviour gets a strict red gate" (AGENTS.md:105). The fires gap cites
  "Reconstruct, decide at the point, integrate upward" (AGENTS.md:42).
- "outcome bars" (×3 gaps) refers to the three-kinds rule's Validation clause (AGENTS.md:110).
- "a future bar (AGENTS.md)" refers to AGENTS.md:120.
- test_tissue and test_warmth "(AGENTS.md, B30)" refer to "derived from its source's error … written before the
  measurement … B30" (AGENTS.md:117–118).
- test_tissue's quote, "a cross-grid test when it reads or writes cells", is verbatim at `docs/design/bodies.md:294`,
  in §8.2 (lines 273–341).

#206 did not touch `CLAUDE.md`, AGENTS.md, the guards table or the lint scripts. A bullet-by-bullet comparison of
origin/main's `CLAUDE.md` with AGENTS.md (whitespace normalised, `Guard:` tails stripped) shows no moved rule
changed. The only new bullets are "CI reruns…", "Sealed sets stay unread" and "One instructions file". That makes
O292's "Every rule sentence stays, apart from this record's own two rules … and the standards preface" true.

## Findings

**W2-1, NIT. `bodies.md` §8.2 vs AGENTS.md "The verification rule". The "no owner question" claim is overstated.**
52ca9522 and row M-N1 say there is no owner question. The citation is now accurate. But AGENTS.md:36–37 says "Any new
physics ships with a closed-form test … and a cross-grid test", with no exemption. Its named owner, world_model §1.1,
states no scope for the cross-grid test either. `bodies.md` §8.2 scopes it to "when it reads or writes cells". Two
accepted texts state the scope of one requirement differently, and the merge commit's observation about this was
correct.
- Failure scenario: a reviewer applying AGENTS.md demands a cross-grid test for tissue or warmth. Another reviewer
  points to §8.2. Neither text owns the answer.
- Not introduced by this branch: both texts are on main.
- Proposed fix (unverified): leave this branch as it is, drop "No owner question" from M-N1's fold cell, and file the
  scope question as a one-owner item (a B36-style row or an owner question). The trigger is the next law that reads
  no cells.

**W2-2, NIT. `scripts/lint_agent_docs.py::check_agent_docs` (line 77): the finding message is stale.** It still says
"a tool that finds it reads it instead of AGENTS.md". The D-W4 fold changed the rule (AGENTS.md:276) and the
docstring to "instead of `AGENTS.md`, or beside it". This message is a third copy, and the edit missed it.
- Failure: the gate output in my mutation run printed the old claim.
- Proposed fix (unverified): change the message to "instead of AGENTS.md or beside it", and update the asserting
  test strings.

**W2-3, NIT. O292 overclaims what the lint covers.** It says the lint holds "no second instructions file, by name,
case-folded, tracked, untracked or ignored". A file inside a folder ignored as a whole escapes. My probe shows
`.claude/` ignored by a folder pattern hides `.claude/rules/a.md` and `.claude/CLAUDE.md`. The module docstring says
so. The record does not.
- Failure: a reader of O292 believes an ignored `.claude/CLAUDE.md` is refused.
- Proposed fix (unverified): add "(a file in a wholly ignored folder escapes)" to O292, or have
  `check_agent_docs` refuse a listed `dir/` whose path is one of `OTHER_INSTRUCTION_DIRS`' parents.

**W2-4, NIT. O292's `owner_section` names only "One instructions file".** O292 also creates "CI reruns need the
owner's go", and AGENTS.md:241 cites O292 for it. It also places the Licensing section. The record's list form
allows a second entry.
- Failure: a search by owner section misses that O292 owns the CI-rerun rule.
- Proposed fix (unverified): add `Working, "CI reruns need the owner's go"` to `owner_section`.

**W2-5, NIT. `tests/test_lint_agent_docs.py::test_the_repository_passes_both_checks` (line 21) tests a different
call than the gate's.** It calls `tracked_names(ROOT)`, but the gate calls `tracked_names(root, ignored=True)`. The
gate is covered by `test_an_ignored_instructions_file_is_still_refused` and `test_main_runs_the_agent_docs_checks`.
So the repository-level test checks a narrower list than the shipped path.
- Proposed fix (unverified): pass `ignored=True`.

**W2-6, NIT. `scripts/lint_guards.py::_shown_lines` handles only one fence and comment shape.** It treats only a
column-0 backtick line as a fence. A row inside a `~~~` fence is read as a real row:
`guard_rows("…~~~\n| R. | B1 |\n~~~\n…")` returns `R.`. A real row with a trailing `<!-- note -->` is dropped. That
fails loud as "no row", so it is not silent. D-E5's "hidden rows are skipped" holds only for the backtick form.
- Proposed fix (unverified): also treat `~~~` and indented (up to 3 spaces) fences as fences, and drop only the part
  of a line that a comment covers.

## Statuses set (Wire)

| Row | Status | Read |
|---|---|---|
| D-E1 | fixed (Wire) | Comparing main's CLAUDE.md with AGENTS.md bullet by bullet bears out O292's text. c8da66a1's message corrects bb4666cd's first |
| D-E2, D-W1, D-A4 | fixed (Wire) | A3, A4 and A6's author cells match the tree (`MAX_BYTES = 31_744`; O292 gives only CLAUDE.md's 44,670). The deletion-proof paragraph is dated "before `moves` was removed" |
| D-E4, D-T3, D-W3 | fixed (Wire) | `check_guards` refuses a second title. Test passes |
| D-A1, D-W2 | fixed (Wire) | `_header.md` and the generated `standards_backlog.md` name the rule's row in `docs/standards_guards.md` |
| D-A2 | fixed (Wire) | records_layout §5 names `docs/standards_guards.md`. `lint_guards` resolves B-refs there (`BACKLOG_REF` in `_rule_problems`) |
| D-A3 | fixed (Wire) | The sentence is gone from "One instructions file". The guards row is `check_sealed_ignore (rg-based tools only), B95`. The lint prints 28/21/27, as claimed |
| D-A5 | fixed (Wire) | The table header points at the preface and names Codex |
| D-W4 | fixed (Wire), with the residue in W2-2 | The rule and the docstring are corrected. The finding message is not |
| D-E8, D-T1, D-A7 | fixed (Wire), with the residue in W2-3 | The gate wiring is proved by mutation. The wholly-ignored-folder escape is documented in the module but not in O292 |
| D-N1 | fixed (Wire) | `test_records.py` loads and runs alone (the only failure needs a git repository) |
| M-N1 | fixed (Wire) for the citation; see W2-1 | The quote is verbatim at bodies.md:294 (§8.2). The "No owner question" in its cell is not established |

Rows outside my lens (D-E3, D-E5, D-E6, D-E7, D-T2, D-A6, D-A8) I left `open`. I saw nothing in them that
contradicts the tree. D-E5's backtick case holds, and its `~~~` gap is W2-6.

## Checked and clean

- The 5 merge conflicts were all generated-index headers, and the merge resolved them with regenerated hashes.
- No AGENTS.md, guards or lint change came from #206.
- B92 and B93 (#206) are cited by no guard row, the same as main's CLAUDE.md.
- AGENTS.md is 29,346 bytes, against a 31,744 ceiling.
- O292's index row matches its record.
- The B96 record, the generated index row, the guards row and the AGENTS.md rule agree.
- The Licensing section is back in AGENTS.md and gone from `agents_reference.md`. The AGENTS.md pointer sentence no
  longer promises the licence.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 6 NIT.
