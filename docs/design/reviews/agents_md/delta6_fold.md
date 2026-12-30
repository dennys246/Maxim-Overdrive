# agents_md: delta 6 and its fold

Delta 6 reviewed two commits, each reader in its own export made without `spikes/specgen1b/`: 56e8fdbe, the delta-5
fold (the owner's allowlist), and f8d6dc43, the signed merge of `origin/main` at db24b7b6 (#207, agent line part 1),
by its combined diff. It ran under the stop rule (owner, 2026-12-29): a finding blocks only when it is a false claim
(1), a broken gate (2) or a defect in shipped behaviour (3); its reader defers anything else to a named trigger. Totals:
0 BLOCKER, 4 SHOULD-FIX, 11 NIT; the four SHOULD-FIX block, all case 1, and no reader found a hole in a gate on the
real tree (AGENTS.md: no findings; 28 checked, 22 partly, 27 review-only). The statuses of delta 5's rows, as these
readers set them, are in `delta5_fold.md`. Ids are the reports' own: A6 (Architecture), T6 (Trust), X6 (Executor),
D6-W (Wire).

Delta 7 (one Trust reader, `delta7_trust.md`) reviewed T6-1's fix and its test in 7714dd95: 0 BLOCKER, 0 SHOULD-FIX,
1 NIT, deferred (T7-1).

The brief ran tests on the repository's own `pythonpath`, as delta 5's fold promised. Without git in the exports,
`scripts/lint_standards.py` and two tests that list files with git could not run there; Wire ran the lint after a
`git init` it removed, and the others called `check_guards` directly.

The merge's message overcounts (D6-W1): #207 added one live `CLAUDE.md` citation, `tests/test_stimuli_wire.py`'s
docstring, not two. The tissue gap's gate line came in with #206 and this branch had renamed it in its #206 merge
(c8da66a1); #207 changed only its `closes_at`. The signed merge is not amended: this fold's message opens with the
correction.

| Id | Lens, severity | Finding | Blocks? | Author: fold | Status |
|---|---|---|---|---|---|
| A6-1 | Arch, SHOULD-FIX | `lint_guards`' module docstring and 56e8fdbe's message say a rule section holds "'-' bullet lists"; a nested `*` or `+` list passes both checks (its items are still read) | Case 1 | The docstring names what the code does: bullet lists, with a top-level one marked other than '-' stray; `delta5_fold.md`'s account of the ruling likewise. The code is not tightened: nothing goes uncounted through a nested list | open |
| T6-1, X6-3, A6-2 | Trust SHOULD-FIX; Exec, Arch NIT | A heading opening in bold (`### **S.** A rule.`) is neither counted nor stray, though the docstring says a rule-shaped block the lint would not read is refused | Case 1 (Trust); deferred by Exec and Arch: the next `_is_stray` change | Trust's verified fix: `_is_stray` refuses a heading whose inline opens in bold; a test case in `test_a_rule_the_lint_would_not_read_is_refused`, red with the branch removed | fixed (delta 7, Trust) |
| D6-W1 | Wire, SHOULD-FIX | f8d6dc43's message says #207 added two live `CLAUDE.md` citations; it added one | Case 1 | Corrected first in this fold's message and above; signed commits are not amended | open |
| D6-W2 | Wire, SHOULD-FIX | `_shown`'s docstring says markdown-it folds a break inside an image into a space; it keeps the break, and `_shown` loses it only by dropping the image without `raw` | Case 1 | Wire's wording: a break in a code span is folded; without `raw` an image's text is dropped | open |
| A6-3 | Arch, NIT | A refused table or ordered list holding an inline form is reported at its first line and again at the form's | Deferred by Arch: the next change to `unread_forms` or `_unread_inline` | Not folded | deferred |
| A6-4 | Arch, NIT | One UNREAD message for a link title, an image and inline HTML | Deferred by Arch: a change to the findings' wording, or B98 | Not folded | deferred |
| T6-2 | Trust, NIT | A rule written as plain prose (a paragraph or a heading without a bold title) is uncounted; the allowlist admits both | Deferred by Trust: a rule section gains a paragraph or heading beyond its intro and group titles, or `_is_stray` changes | Not folded | deferred |
| T6-3 | Trust, NIT | A new h1 or h2 (setext too) between Engineering standards and Licensing ends the rule sections | Deferred by Trust: such a heading added, or a change to `_sections` | Not folded | deferred |
| T6-4, X6-2 | Trust, Exec NIT | Text in a link's destination isn't read | Deferred by both: a destination that isn't a URL or path in a rule section, or a change to `READ_INLINE` or `_guard_line` | Not folded | deferred |
| T6-5 | Trust, NIT | `MARKS_ONLY` refuses an empty nested item (`- *`): over-refusal | Deferred by Trust: it refuses a real AGENTS.md line, or `MARKS_ONLY` changes | Not folded | deferred |
| X6-1 | Exec, NIT | No test removes `_source_lines`' CR handling; with it gone an old-Mac AGENTS.md raises IndexError | Deferred by Exec: the next change to `_source_lines`, or a CR in AGENTS.md or the guards table | Not folded | deferred |
| X6-4 | Exec, NIT | 56e8fdbe's message says it "converts" a test whose case it deleted | Deferred by Exec, no fold: other tests hold the refusal | Not folded | deferred |
| T7-1 | Trust (delta 7), NIT | A bold `##` heading (or a bold setext one) inside the rule region ends the section, so a rule after it goes uncounted with no finding; older than delta 6, near T6-3 | Deferred by Trust: AGENTS.md gains an h1 or h2 in or between the rule sections, or `_sections` changes how a section ends | Not folded | deferred |
