# agents_md: delta 4 and its fold

Delta 4 reviewed 688d33ef, the delta-3 fold that moved `lint_guards` onto markdown-it, and d695f57e, its merge of
origin/main (#205), with the same four readers. Each worked in its own copy of an export made without
`spikes/specgen1b/` (and, until spec-gen confirmed it isn't sealed, without `spikes/specgen/runs/`). The counted gate
passed on d695f57e first. Totals: 0 BLOCKER, 5 SHOULD-FIX, 19 NIT. Three readers found the same new hole, a heading
nested in a quote or an item ending a rule section. The statuses of delta 3's rows, as these readers set them, are in
`delta3_fold.md`. The statuses here are delta 5's readers' (2026-12-29, on e02e9850). Ids are the reports' own: F and N (Trust), A4-N (Architecture), D4-W (Wire), X4 (Executor).

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| F1, D4-W1, X4-1 | Trust, Wire, Exec SHOULD-FIX | An h1 or h2 inside a blockquote or a list item ends a rule section: a quoted one drops the rules after it with no finding, and one in a list item raises IndexError | `_sections` ends a section at a top-level heading alone; a test for each | fixed (Trust, Wire, Exec, Arch) |
| F2 | Trust, SHOULD-FIX | A rule in an HTML comment, a fence or an indented code block reaches every agent, which reads the file's bytes, but is never counted; `<!-- x --> - **S.**` is even shown | The owner's ruling (2026-12-29, relayed by the coordinator), which reverses delta 2's "hidden is no rule", and its scope, ruled on delta 5's T5-1 ("agreed, refuse every comment"): every HTML comment, an inline one too; then "allowlist for agents-md": a rule section holds only headings, paragraphs, '-' bullet lists and quotes (`delta5_fold.md`). `raw_blocks` refuses any code or HTML block in a rule section, comments included. The rule sections hold none today. The tests that held the old premise now hold refusals | fixed for every block form (Trust, Exec, Arch); an inline comment still hides a rule (T5-1, X5-1), open on the owner's ruling |
| X4-2 | Exec, SHOULD-FIX | `tests/_records.py` loads `lint_guards` without `lint_markers`, so `test_records.py` and `test_records_branches.py` fail when run alone | `lint_markers` is in its load order; both modules pass alone | fixed (Exec, under the repository's own path; Trust, Arch) |
| D4-W2, A4-N1, A4-N2 | Wire, Arch NIT | `> **Q.**` and text after a comment on an HTML block's line pass | A paragraph opening in bold is stray anywhere but as a top-level item's first; the HTML block is F2's | fixed (Arch, Exec, Wire) |
| N1 | Trust, NIT | A guard inside a comment or an image's alt text passes | The guard search reads the shown text, then what an agent reads: a comment's text and alt text | fixed for comment and alt text (Trust, Exec); link-reference definitions deferred (T5-2) |
| N2 | Trust, NIT | A nested bold run cuts a title short | The title runs to the bold close that matches its open | fixed (Trust, Exec) |
| N3 | Trust, NIT | Format characters let two rules share a title unseen; a struck-through row counts | `_shown` drops format characters everywhere; a struck row is refused | fixed (Trust, Exec) |
| N4 | Trust, NIT | `splitlines` and markdown-it count lines differently | The table's lines are split as markdown-it splits them | fixed (Trust, Exec) |
| N5 | Trust, NIT | A row in a second table counts | A second table is refused | fixed (Trust, Exec) |
| N6 | Trust, NIT | `.roo/rules` and `.junie/` reach past instructions | `.roo/rules/` and `.roo/rules-`; Junie's `guidelines`, `rules/` and `playbook.md`; tests that `.roo/rulesbook.md`, `.roo/mcp.json` and `.junie/mcp/` pass | fixed (Trust, Exec, Wire) |
| N7 | Trust, NIT | B97, the guards row and the module describe the symlink hole unevenly | All three name it; B97 says which link escapes how | fixed (Trust, Arch, Wire) |
| D4-W4 | Wire, NIT | `.roorules-<mode>` is not matched | Matched as a prefix, as Roo's documentation names it | fixed (Trust, Wire; Roo's documentation unverified, no network) |
| A4-N3 | Arch, NIT | Two inline renderers both say "what Markdown shows" | Each docstring says how it differs; B98 says `MARKDOWN` moves to its own module with a third reader | open (Arch): `lint_markers._inline_text`'s docstring wasn't changed |
| A4-N4 | Arch, NIT | `.junie/` claims all of Junie's folder | As N6 | fixed (Arch, Exec) |
| A4-N5 | Arch, NIT | `_owner_sections`' docstring; `section[i - 1]` at 0; a long line in B97 | The docstring names the refusal; `_is_stray` checks `i > 0`; B97 rewrapped | fixed (Arch) |
| D4-W3 | Wire, NIT | B98 names a "table scan" `lint_contracts` hasn't | "Its block scan and its marker scan" | fixed (Arch, Wire) |
| D4-W5 | Wire, NIT | 688d33ef's message says `STRAY` is gone; the name stays, as the message string | Noted in this fold's message; a commit message isn't amended | fixed (Arch, Wire), as the author's note |
| X4-3 | Exec, NIT | Two mutants survive: a title's trim, an h1 ending a section | A test for each | fixed (Exec) |
| X4-4 | Exec, NIT | A guard after a code span or image spanning two lines is reported a line early | Not folded (the author's status): the finding still fires, and markdown-it folds a code span's break into a space, so its tokens can't count it | deferred (Exec): trigger, a change to how `_shown` counts lines, or B98 |
| X4-5 | Exec, NIT | A guards table in a blockquote is refused row by row | The quote marks are taken off before the cells are counted | fixed (Exec) |
| Trust (scope) | Trust, note | `.claude/skills/` and `.claude/agents/` are Claude-only instruction channels | Not folded (the author's status): they are skills and agent definitions a session invokes, not instructions every session loads; the list's owner decides with B97 | deferred (Trust), the author's status accepted |
