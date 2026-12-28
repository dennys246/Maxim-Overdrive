# phase1/agents-md: round 1 and its fold

Round 1 reviewed 19d2cc9c with four readers: Executor, Architecture, Wire integrity, Trust boundary. Each worked in
its own export of the commit, made without `spikes/specgen1b/` (checked absent with `test -e`). Totals: 3 BLOCKER
(all Architecture), 11 SHOULD-FIX, 13 NIT. The author's fold follows; per the charter, the **Status** column is
the delta readers', and until they set it, every row reads `open`. "Author:" marks what the author did or claims.

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| A1 | Arch, BLOCKER | Claude Code may not load AGENTS.md; a parent `CLAUDE.md` (the main checkout's) wins in every worktree (also W1, Wire SHOULD-FIX) | Unverified by probe: two headless runs of Claude Code 2.1.358 loaded neither file, so the method proves nothing. The docs' rule (AGENTS.md only when no CLAUDE.md in the folder or above, from v2.1.277) is now in AGENTS.md ("One instructions file") and O292: the main checkout moves to the merged `main` at once. The owner ruled (2026-12-28): keep a root `CLAUDE.md` holding only `@AGENTS.md`; `check_agent_docs` allows it and refuses any other content (three mutations red) | open |
| A2 | Arch, BLOCKER | Rule sentences of "Stack dependent branches" and "Assume other agents" moved to the reference; "No rule moved" false | Both bullets restored word for word from origin/main; the reference's two sections deleted; O292 corrected | open |
| A3 | Arch, BLOCKER | `records_layout.md` grew 28 words | Back to 3,931 (the `moves` bullet tightened, the Scope's restated problem and "Step 4 builds it" cut) | open |
| A4 | Arch, SHOULD-FIX | A 36 KiB ceiling sanctions staying over Codex's 32 KiB | Not folded: reaching 32 KiB means rewording ruled rules; asked of the owner. Now 35,456 bytes | open |
| A5, W2, X2 | Arch, Wire, Exec SHOULD-FIX | Live text still names CLAUDE.md: the backlog, gap and lesson headers, two gaps, B67's body, prepush.sh's Commands pointer | Fixed; B16's title and B67's `rule` stay (§4 lets a backlog row change only body, lands_with, status, done_in); the closed slice spikes stay as history | open |
| A6, X6 | Arch, Exec NIT | Byte count 34,380 is 34,395 | O292 states the current 35,456; the `MAX_BYTES` comment says 34,395 at the move | open |
| A7, T4, X5 | Arch NIT, Trust SHOULD-FIX, Exec NIT | `moves`: duplicate `from` collapses; absolute, `..` and sealed paths accepted; a path moved back is red forever | Moot after the owner's pointer ruling (2026-12-28): `moves` lost its caller, since `CLAUDE.md` stays as a pointer, and was removed (records.py and lint_records.py back to `main`) | open (author proposes moot) |
| T1 | Trust, SHOULD-FIX | The charter's diff and the rule's command list don't exclude the sealed tree from git diff, log -p, show | Charter step 1 now excludes it; the rule names every git command that prints content | open |
| T2, X7 | Trust SHOULD-FIX, Exec NIT | The sealed rule counted as checked by a check that only reads `.ignore`; commit and O292 overstated; date 2026-12-18 cited as O292 | Its guard is B95 alone (27 checked / 27 review); `.ignore`'s check guards "One instructions file"; O292 says review alone holds it; dated "owner, 2026-12-18; written here by O292" | open |
| T3, X3 | Trust SHOULD-FIX, Exec NIT | Second files missed: non-UTF-8, dangling links, case variants, `AGENTS.override.md`, `.cursor/rules/`, `.github/instructions/` | Names come from git (`lint_repo.tracked_names`), case-folded; the three kinds added | open |
| T5 | Trust, SHOULD-FIX | `moves` refusals untested; max_items unguarded | Moot: `moves` and `tests/test_records_moves.py` removed with it | open (author proposes moot) |
| X1 | Exec, SHOULD-FIX | Nothing tests check 11 is wired into the lint | The reader's verified test added (`test_main_runs_the_agent_docs_checks`) | open |
| X4, T-N2 | Exec, Trust NIT | A `!` line in `.ignore` (or `.rgignore`) reopens a folder | Refused in both files | open |
| T-N1 | Trust, NIT | The gate's corpus check reads the sealed folders | Named in the rule as the one reader (counts and hashes) and in B95's body | open |
| T-N3 | Trust, NIT | Size measured after CRLF conversion | Rejected (author): the gate runs on Linux and macOS, where the checkout is LF | open |
| W3 | Wire, NIT | prepush.sh points at a Commands section AGENTS.md no longer has | Points at `docs/agents_reference.md`, Commands | open |
| W4 | Wire, NIT | README doesn't link AGENTS.md | Quick start names both files | open |
| W5 | Wire, NIT | An untracked `CLAUDE.local.md` fails the local gate | Kept on purpose, now said in the check's docstring: it takes over Claude Code as a tracked file does | open |

Guards proven by deletion on the fold (PYTHONDONTWRITEBYTECODE=1; tests/test_records_moves.py,
tests/test_lint_agent_docs.py, tests/test_lint_standards.py): case-folding removed -> 11 red; `AGENTS.override.md`
dropped -> 2; the rules folders dropped -> 2; names read from the text map -> 17; the negation check off -> 8; the
path check off -> 6; the duplicate check off -> 1; moved-back allowance removed -> 1; check 11's call removed from
`lint_standards.main` -> 1; `max_items` raised to 100,000 -> 1.

The gate run on 19d2cc9c passed every test (10,831) but read files the fold was editing, so its coverage figure
(99.28%) is no result; the gate reruns on the fold commit.
