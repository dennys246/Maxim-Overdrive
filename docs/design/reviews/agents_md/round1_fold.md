# phase1/agents-md: round 1 and its fold

Round 1 reviewed 19d2cc9c with four readers: Executor, Architecture, Wire integrity, Trust boundary. Each worked in
its own export of the commit, made without `spikes/specgen1b/` (checked absent with `test -e`). Totals: 3 BLOCKER
(all Architecture), 11 SHOULD-FIX, 13 NIT. The author's fold follows; per the charter, the **Status** column is
the delta readers', set in delta 1 on bb4666cd (each status names its reader); a row no reader set reads `open`. "Author:" marks what the author did or claims.

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| A1 | Arch, BLOCKER | Claude Code may not load AGENTS.md; a parent `CLAUDE.md` (the main checkout's) wins in every worktree (also W1, Wire SHOULD-FIX) | Unverified by probe: two headless runs of Claude Code 2.1.358 loaded neither file, so the method proves nothing. The docs' rule (AGENTS.md only when no CLAUDE.md in the folder or above, from v2.1.277) is now in AGENTS.md ("One instructions file") and O292: the main checkout moves to the merged `main` at once. The owner ruled (2026-12-28): keep a root `CLAUDE.md` holding only `@AGENTS.md`; `check_agent_docs` allows it and refuses any other content (three mutations red) | fixed (Arch; Wire for W1) |
| A2 | Arch, BLOCKER | Rule sentences of "Stack dependent branches" and "Assume other agents" moved to the reference; "No rule moved" false | Both bullets restored word for word from origin/main; the reference's two sections deleted; O292 corrected | fixed (Arch) |
| A3 | Arch, BLOCKER | `records_layout.md` grew 28 words | Back to 3,931 (the Scope's restated problem and "Step 4 builds it" cut); the fold then removed the `moves` bullet | fixed (Arch) |
| A4 | Arch, SHOULD-FIX | A 36 KiB ceiling sanctions staying over Codex's 32 KiB | Folded on the owner's ruling (2026-12-28): the guards moved to `docs/standards_guards.md`; `MAX_BYTES` is 31,744 | fixed (Arch) |
| A5, W2, X2 | Arch, Wire, Exec SHOULD-FIX | Live text still names CLAUDE.md: the backlog, gap and lesson headers, two gaps, B67's body, prepush.sh's Commands pointer | Fixed; B16's title and B67's `rule` stay (§4 lets a backlog row change only body, lands_with, status, done_in); the closed slice spikes stay as history | fixed (Arch, Wire, Exec) |
| A6, X6 | Arch, Exec NIT | Byte count 34,380 is 34,395 | No byte count is stated in O292 or the `MAX_BYTES` comment now | fixed (Arch, Exec) |
| A7, T4, X5 | Arch NIT, Trust SHOULD-FIX, Exec NIT | `moves`: duplicate `from` collapses; absolute, `..` and sealed paths accepted; a path moved back is red forever | Moot after the owner's pointer ruling (2026-12-28): `moves` lost its caller, since `CLAUDE.md` stays as a pointer, and was removed (records.py and lint_records.py back to `main`) | fixed, by removal (Arch, Trust, Exec) |
| T1 | Trust, SHOULD-FIX | The charter's diff and the rule's command list don't exclude the sealed tree from git diff, log -p, show | Charter step 1 now excludes it; the rule names every git command that prints content | fixed (Trust) |
| T2, X7 | Trust SHOULD-FIX, Exec NIT | The sealed rule counted as checked by a check that only reads `.ignore`; commit and O292 overstated; date 2026-12-18 cited as O292 | Its guard is B95 alone (27 checked / 27 review); `.ignore`'s check guards "One instructions file"; O292 says review alone holds it; dated "owner, 2026-12-18; written here by O292" | fixed (Trust, Exec); delta 1 moves the check back (D-A3) |
| T3, X3 | Trust SHOULD-FIX, Exec NIT | Second files missed: non-UTF-8, dangling links, case variants, `AGENTS.override.md`, `.cursor/rules/`, `.github/instructions/` | Names come from git (`lint_repo.tracked_names`), case-folded; the three kinds added | fixed (Trust, Exec) |
| T5 | Trust, SHOULD-FIX | `moves` refusals untested; max_items unguarded | Moot: `moves` and `tests/test_records_moves.py` removed with it | fixed, by removal (Trust) |
| X1 | Exec, SHOULD-FIX | Nothing tests check 11 is wired into the lint | The reader's verified test added (`test_main_runs_the_agent_docs_checks`) | fixed (Exec) |
| X4, T-N2 | Exec, Trust NIT | A `!` line in `.ignore` (or `.rgignore`) reopens a folder | Refused in both files | fixed (Exec) |
| T-N1 | Trust, NIT | The gate's corpus check reads the sealed folders | Named in the rule as the one reader (counts and hashes) and in B95's body | open |
| T-N3 | Trust, NIT | Size measured after CRLF conversion | Rejected (author): the gate runs on Linux and macOS, where the checkout is LF | open |
| W3 | Wire, NIT | prepush.sh points at a Commands section AGENTS.md no longer has | Points at `docs/agents_reference.md`, Commands | fixed (Wire) |
| W4 | Wire, NIT | README doesn't link AGENTS.md | Quick start names both files | fixed (Wire) |
| W5 | Wire, NIT | An untracked `CLAUDE.local.md` fails the local gate | Kept on purpose, now said in the check's docstring: it takes over Claude Code as a tracked file does | rejected (Wire): kept on purpose; its wording is D-W4 |

Guards proven by deletion on the round-1 fold, before `moves` was removed (PYTHONDONTWRITEBYTECODE=1; tests/test_records_moves.py,
tests/test_lint_agent_docs.py, tests/test_lint_standards.py): case-folding removed -> 11 red; `AGENTS.override.md`
dropped -> 2; the rules folders dropped -> 2; names read from the text map -> 17; the negation check off -> 8; the
path check off -> 6; the duplicate check off -> 1; moved-back allowance removed -> 1; check 11's call removed from
`lint_standards.main` -> 1; `max_items` raised to 100,000 -> 1.

The gate run on 19d2cc9c passed every test (10,831) but read files the fold was editing, so its coverage figure
(99.28%) is no result; the gate reruns on the fold commit.

## Delta 1 and its fold

Delta 1 reviewed bb4666cd (round 1's fold, the pointer and guards-table rulings, B35) against 19d2cc9c, with the
same four readers in exports made without `spikes/specgen1b/`. Totals: 0 BLOCKER, 8 SHOULD-FIX, 12 NIT. The gate
passed on bb4666cd. Correction first: the author's claim that only `Guard:` text and the preface sentence changed in
`AGENTS.md` was checked against a snapshot taken after the round-1 edits; against the parent it is false (D-E1).

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| D-E1 | Exec, SHOULD-FIX | O292 and the commit say one sentence was reworded; this record's two rules were rewritten, A2 restored two, the pointer sentence and the blurb moved | O292 now names what changed; the next commit message corrects bb4666cd's | fixed (Exec, Wire) |
| D-E2, D-W1, D-A4 | Exec, Wire SHOULD-FIX, Arch NIT | Round 1's author column (A3, A4, A6) and its deletion-proof paragraph are stale | Corrected above | fixed (Exec, Wire, Arch) |
| D-E3 | Exec, NIT | The ceiling's boundary is untested (`> MAX_BYTES + 1` stays green) | `test_the_ceiling_is_exact`: MAX_BYTES passes, one more is refused | fixed (Exec) |
| D-E4, D-T3, D-W3 | Exec NIT, Trust SHOULD-FIX, Wire NIT | Two rules with one bold title share a row, both counted | Refused: "a second rule titled ..." | fixed (Exec, Trust, Wire) |
| D-E5, D-T4 | Exec, Trust NIT | A malformed row is invisible; rows in a code fence or HTML comment are read; nothing tests a third cell | A line starting with a pipe that isn't a row is refused; hidden rows are skipped; spacing tolerated; a third cell joins the guard (tested) | open (Exec: `~~~` and indented fences still read, N1; Trust: the third cell is T2-1) |
| D-E6, D-T5 | Exec, Trust NIT | A rule written `* **R.**`, indented or tab-indented drops out silently; `Guard :`, `guard:`, `Guards:`, `Guard：` escape the inline refusal | `stray_rules` refuses the other bullet forms; the inline check reads every spelling | fixed for the forms named (Exec, Trust); the rest are delta 2's N2, T2-3, T2-4 |
| D-E7 | Exec, NIT | The preface says the lint prints two counts; ragged and long lines | Rewrapped. Rejected (author) for the wording: it prints those two, still true, plus the third | open (Exec: the fold's rewrap added a 147-character line, N3) |
| D-E8, D-T1, D-A7 | Exec NIT, Trust SHOULD-FIX, Arch NIT | `--exclude-standard` hides an ignored `CLAUDE.local.md` (a `.gitignore`, `info/exclude` or a global gitignore) | `tracked_names(root, ignored=True)` adds ignored names, a wholly ignored folder as its name; tested with `.gitignore` and `info/exclude`; the docstring says what a wholly ignored folder hides | fixed (Exec, Trust, Arch, Wire); a wholly ignored folder is T2-5, W2-3 |
| D-T2 | Trust, SHOULD-FIX | `.claude/rules/`, `.clinerules/`, `.windsurf/rules/` pass | Refused; the module says the list is never complete | fixed (Trust, Exec) |
| D-A1, D-W2 | Arch SHOULD-FIX, Wire NIT | The backlog header says to cite a landed check in AGENTS.md | It names the rule's row in `docs/standards_guards.md` | fixed (Arch, Wire) |
| D-A2 | Arch, SHOULD-FIX | records_layout §5 still names AGENTS.md's `Guard:` lines | Names `docs/standards_guards.md`; 3,910 words, under its parent's | fixed (Arch, Wire) |
| D-A3 | Arch, SHOULD-FIX | "One instructions file" restates the sealed rule's `.ignore` sentence and carries its check | Sentence removed; `check_sealed_ignore` guards the sealed rule with B95, partly checked (28 checked, 21 partly; 27 review with B96) | fixed (Arch, Wire) |
| D-A5 | Arch, NIT | The guards table's header says "every tool" and restates the preface | Rewritten to point at the preface and name Codex | fixed (Arch, Wire) |
| D-A6 | Arch, NIT | The held kind is a bare string; "checked" means two things | `Held` is a `Literal`; a comment says which count is which | fixed (Arch) |
| D-A8 | Arch, NIT | The licence's "holds no canon (O151)" constrains `content/poc/` | The owner ruled (2026-12-28): the licence sentence stays in `AGENTS.md` | rejected (Arch): the owner ruled to keep the licence sentence, as O292 records |
| D-W4 | Wire, NIT | Claude Code loads every `CLAUDE.md` above it and adds `CLAUDE.local.md`; "reads it instead" is wrong for it | The rule says "instead of `AGENTS.md`, or beside it"; the docstring too. The double load under the main checkout predates this branch | fixed (Wire); the finding message kept the old wording, W2-2 |
| D-N1 | Author, SHOULD-FIX | Since 19d2cc9c `lint_guards` imports `lint_agent_docs`; `tests/test_records.py` and `tests/test_records_branches.py` run alone fail to load it, and the full suite passed only by file order | `tests/_records.py` loads `lint_agent_docs` first; both files pass alone | fixed (Arch, Exec, Wire); Exec: it goes red only under the configured `pythonpath`, `src` |

Folded with it, on the owner's rulings (2026-12-28): CI reruns need the owner's go, a rule under Working guarded by
B96, recorded in O292.

## The merge of main (#206)

`origin/main` at 05556530 (#206, body heat) merged into the branch on c8da66a1, by merge (owner's go, 2026-12-28).
The five conflicts were generated indexes, regenerated by `scripts/records.py index`; no record id collides. #206
added 24 lines citing `CLAUDE.md`. Twelve are in its review reports under `docs/design/reviews/bodies_code/pr3_heat/`,
history, and keep the name. The twelve live ones now cite `AGENTS.md`: `docs/design/world_model.md` (1), three gaps
(4) and the generated `docs/known_gaps.md` (4), `tests/test_tissue.py` (2) and `tests/test_warmth.py` (1).

| Id | Lens, severity | Finding | Fold | Status |
|---|---|---|---|---|
| M-N1 | Author, SHOULD-FIX | `tests/test_tissue.py` quoted `CLAUDE.md` for "a cross-grid test when it reads or writes cells"; the merge read it as no rule and removed the quote | Wrong: `docs/design/bodies.md` §8.2 states it (the coordinator found it). 52ca9522 cites §8.2 with the quote restored; only the file name was wrong. That §8.2 narrows `AGENTS.md`'s verification rule is delta 2's W2-1 | rejected (Exec, Arch); fixed for the citation (Wire) |

## Delta 2 and its fold

Delta 2 reviewed c8da66a1, 246c8c96 and 52ca9522 with the same four readers, in an export of 52ca9522 made without
`spikes/specgen1b/`. Totals: 0 BLOCKER, 2 SHOULD-FIX, 19 NIT. The gate passed on 246c8c96 and 52ca9522. Every
reader's report, from round 1 on, is now in this folder (A2-1). Ids are the reports' own: T2 (Trust), W2 (Wire),
E2-n for the Executor's Nn, A2 for Architecture's findings in order.

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| T2-1 | Trust, SHOULD-FIX | `lint_guards::ROW` joins a third cell to the guard; GitHub drops it, so a guard no reader sees counts | `ROW` takes two cells; a third is "not a row of two cells"; the test now expects the refusal | fixed (Trust, Exec, Wire) |
| A2-1 | Arch, SHOULD-FIX | No reader's report is in the tree, so statuses have no source (O25) | All twelve reports, recovered from the session's transcript, committed here with home paths redacted | fixed (Arch, Exec) |
| T2-2, W2-6, E2-1 | Trust, Wire, Exec NIT | Rows in a `~~~` fence or a fence indented 1–3 spaces are read | `_shown_lines` opens a fence as CommonMark does and closes it with the same mark, at least as long; tests for each | fixed for the cases named (Trust, Exec, Wire); residue in delta 3 (T3-1, D3-W3) |
| T2-3, E2-2 | Trust, Exec NIT | `1. **S.**`, `-<tab>**S.**`, a bare `**S.**` line, and a rule inside a comment slip past the count | `STRAY` refuses the three forms; rules are read from shown lines only, so a hidden rule is not counted | open (Trust: its fold made T3-1); fixed with residue (Exec, Wire) |
| T2-4, E2-2 | Trust, Exec NIT | `**Guard**:`, `Guard\:`, `Guard&#58;` and a guard on an unindented continuation pass | Every shown line in a rule section is read with entities decoded and emphasis and escapes dropped | fixed for the forms named (Trust, Exec, Wire); residue T3-3 |
| T2-5, W2-3 | Trust, Wire NIT | A wholly ignored folder hides the instruction files inside it | Not closed: listing inside would read `.venv/` and other sessions' `.worktrees/`. B97 holds it; the guards row, the module and O292 cite it (22 partly checked) | deferred to B97 (Trust, Wire, Exec; Arch: its trigger is weak, A3-N3) |
| E2-4 | Exec, NIT | The `<!-- \| R. \| B1 \| -->` case can't fail | Replaced by fence cases that fail without `_shown_lines` | fixed (Exec) |
| E2-5 | Exec, NIT | A row with a trailing comment is dropped as "no row" | Now "not a row of two cells": it no longer ends with a pipe | open (Trust, Exec, Wire): the fold's claim was false |
| E2-3, A2-5 | Exec, Arch NIT | A 147-character line in "One instructions file"; "workflow" twice in the CI rule | Rewrapped; "reruns any workflow" | fixed (Exec, Arch) |
| W2-2 | Wire, NIT | The finding message still says "reads it instead" | "instead of AGENTS.md, or beside it" | fixed (Trust, Exec, Wire) |
| W2-4 | Wire, NIT | O292's `owner_section` names one of its two rules | Names "CI reruns need the owner's go" too | open (Wire, Arch: the second entry never renders, D3-W1); fixed (Exec) |
| W2-5, A2-3 | Wire, Arch NIT | The repository test lists names without the ignored ones; `tracked_names` returns ignored names too | The test passes `ignored=True`; renamed `repository_names` | fixed (Trust, Exec, Wire, Arch) |
| A2-2 | Arch, NIT | The guards header's scope reads as every rule | It names the first principle and the engineering standards | fixed (Arch, Exec) |
| A2-4 | Arch, NIT | `_shown_lines` is a third fence tracker beside `lint_contracts`' two | Deferred (author): moving `lint_contracts` to it changes how it reads every design document; trigger: the next change to its fence handling | open: the deferral rejected by all four (delta 3) |
| W2-1 | Wire, NIT | `docs/design/bodies.md` §8.2 narrows `AGENTS.md`'s cross-grid rule to laws that touch cells; the contract has two statements | Both are on main; not this branch's. Put to the owner: which one owns it | open: the owner's call (Wire, Exec) |
