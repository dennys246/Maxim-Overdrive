# agents_md: delta 3 and its fold

Delta 3 reviewed bfac448e, the delta-2 fold, with the same four readers. Each worked in its own copy of an export made
without `spikes/specgen1b/`. Totals: 0 BLOCKER, 6 SHOULD-FIX, 14 NIT. All four found the same regression: delta 2
moved the rule readers onto `lint_guards::_shown_lines`, a hand-written CommonMark reader, and it dropped a visible
line holding `<!--`, so a rule written that way left the count with no finding. The statuses of delta 2's rows, as
these readers set them, are in `round1_fold.md`; this table holds delta 3's own, so that one stays under its budget.
Ids are the reports' own: T3 (Trust), A3 (Architecture, SF and N in order), D3-W (Wire), X (Executor).

The owner ruled the root fix (2026-12-29): "yes, move lint_guards onto markdown-it". The rule sections and the
guards table are now read from markdown-it's tokens, through `lint_markers.MARKDOWN`, so `lint_guards` holds no
Markdown rules of its own.

| Id | Lens, severity | Finding | Author: fold | Status |
|---|---|---|---|---|
| T3-1, A3-SF1, D3-W2, X1 | all four, SHOULD-FIX | A rule a reader sees drops out with no finding: a line with `<!--`, a closing fence with an info string, a fence in a list item, a `` ```x``` `` code span, a blockquoted rule | `lint_guards` reads markdown-it's tokens: sections, rules, stray blocks, inline guards and table rows. A test for each probe | open |
| A3-SF2, A2-4 | Arch, Trust, Wire, Exec | Root cause: a hand-rolled reader beside the repository's markdown-it; the A2-4 deferral named the wrong trigger | `_shown_lines`, `FENCE`, `ROW`, `STRAY` and `_plain` are gone. `lint_contracts`' two fence trackers are B98, landing with its next block or marker change | open |
| D3-W1, A3-N1 | Wire SHOULD-FIX, Arch NIT | O292's second `boundaries` entry never renders: the index shows a log's first | One entry naming both rules; `lint_records::_owner_sections` refuses a log named twice, with a test | open |
| T3-2, D3-W4, X (correction) | Trust, Wire, Exec NIT | E2-5's fold claim was false: a row with a comment in a cell was dropped as "no row" | A comment hides itself only, so the row and its shown guard stand; a test pins it | open |
| T3-3, X3 | Trust, Exec NIT | Inline guards spelled with a zero-width space, a soft hyphen, a tag, a code span, a link or a comment pass | Searched in the shown text, without code marks or format characters; a test for each. A homoglyph can't be caught by a pattern; the table row still holds the rule | open |
| T3-4, D3-W3 | Trust, Wire NIT | The table reader's fences disagree with CommonMark | Rows come from the parser's table tokens; a third cell or a padded one is still refused from the raw line | open |
| T3-5 | Trust, NIT | A tracked symlink to a folder hides the instruction files in it | B97 now names it; its trigger is an event | open |
| T3-6 | Trust, NIT | The second-file list misses other tools' rule folders | Checked against each tool's documentation (2026-12-29) first: Antigravity's is `.agents/rules/` (`.agent/rules/` its legacy one), Junie's is `.junie/`. Added those, `.kiro/steering/`, `.roo/rules*`, `.continue/rules/`, `.augment/rules/`, `.roorules` and `.augment-guidelines`, with tests. Not added: Aider's `CONVENTIONS.md`, loaded only when passed; Copilot's `.github/agents/`, agent profiles, not instructions; Trae's, which no page of its own confirmed | open |
| A3-N2 | Arch, NIT | `stray_rules` did two jobs | Split: `stray_rules` and `inline_guards` | open |
| A3-N3 | Arch, NIT | B97's trigger was a fix, not an event | "An instructions file found inside an ignored or symlinked folder, or the next change to the name list" | open |
| A3-N4 | Arch, NIT | `lint_repo.tracked_text_files` reads untracked files too | Not folded (author's status): older than this branch, and the reader marked it optional | open |
| A3-N5 | Arch, NIT | The fold table was near its 3,000 words | This file | open |
| X2 | Exec, NIT | Five mutants of the old reader survived | The reader is gone; the new one's mutation proofs are in the commit | open |
| X (gate) | Exec | No counted PASS for bfac448e | bfac448e is not handed over; its queued gate was cancelled, and the gate runs on this fold's commit | open |
