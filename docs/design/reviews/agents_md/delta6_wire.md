# agents_md delta 6: Wire integrity

Reader: Wire integrity (with the Claims rows). Export `export_d6_wire` at f8d6dc43. I read and ran only the export.
Each run used the repository's own `pythonpath` and no `PYTHONPATH`. I printed `lint_guards.__file__` and it pointed
into the export.

## Findings

### D6-W1. SHOULD-FIX: the merge message overcounts #207's live `CLAUDE.md` citations (two; the true count is one)

- Where: f8d6dc43's message, `REVIEW_d6_merge_cc.diff` lines 13–15. The message says: "Part 1's CLAUDE.md citations,
  counted … against the merge base (1de93bb1): two in live text, both renamed to AGENTS.md (the gap above, and
  tests/test_stimuli_wire.py's module docstring)."
- Defect: #207 added one live citation, the docstring in `tests/test_stimuli_wire.py`, a new file. The tissue gap's
  citations were already at the merge base, and #207 left them alone:
  - The gap came in with #206. Its two citations were renamed in this branch's #206 merge, c8da66a1. See
    `round1_fold.md` "The merge of main (#206)", whose "three gaps (4)" includes it, and `delta2_wire.md` line 47
    ("outcome bars" ×3 gaps) and line 48 ("a future bar").
  - In the `--cc` hunk the result's `gate:` line equals parent 1, the branch: the line has only a space in column
    one. Main's `gate:` line is the branch's line with only the file name different. So the merge base held main's
    text, and #207 changed `closes_at` alone.
  - The merge renamed nothing in the gap. Its resolution kept the branch's line. The only rename the merge made
    itself is `test_stimuli_wire.py:3`. `--cc` shows every hunk where the result differs from both parents, and a
    #207 line renamed by the merge would have to show there. No other hunk carries one.
- My own count over the export, grepping every file in `REVIEW_d6_207_files.txt` for `CLAUDE`:
  - The four agents_stimuli review reports: delta_architecture 1, delta_biofaithful 2, round1_architecture 1,
    round1_biofaithful 1. Those are history, and the message's "four review reports" holds.
  - `docs/design/decisions/sem_stimuli.md:4`: the "Moved verbatim … (CLAUDE.md" provenance comment. All eight
    decision logs carry it, so it is older than #207.
  - The generated `decisions_index.md` (record names) and `lessons_maxim_in_games.md` (older lessons). Lesson 95,
    #207's own lesson, has none.
  - No #207 citation is left unrenamed. The other half of the claim holds.
- Failure scenario: a later reader repeats this merge's count method on the next merge. It counts lines this branch
  renamed long ago as the incoming PR's, so it reports the wrong number. That is the overstatement O25 exists to
  stop. It is case 1, a false claim in a commit message.
- Blocking: case 1. The signed merge can't be amended without a rewrite. Fix (unverified): put a correction first in
  the next commit's message and in the delta-6 fold table: "#207 added one live CLAUDE.md citation
  (test_stimuli_wire.py), renamed; the gap's citation predates #207 and was renamed in c8da66a1."

### D6-W2. SHOULD-FIX: `_shown`'s new docstring credits markdown-it with folding an image's break, which it doesn't

- Where: `scripts/lint_guards.py::_shown`. The docstring says a newline counts the source lines "except a break
  inside a code span or an image, which markdown-it folds into a space (X4-4)".
- Defect: markdown-it folds a code span's break. It keeps an image's break. I probed
  `- **R.** a ![x\ny](z)\n  Guard: B1`:
  - The image token's children are `text x, softbreak, text y`, and its content is `'x\ny'`.
  - `_shown` without `raw` returns `'R. a \nGuard: B1'`. The break is lost because `_shown` drops the image, not
    because markdown-it folds it.
  - With `raw` it returns `'R. a x\ny\nGuard: B1'`, so the break counts.
  - My delta-5 proposal read "a break inside a code span (or, unless `raw`, an image)". The fold dropped "unless
    raw" and moved the cause to markdown-it.
- Failure scenario: a maintainer fixing X4-4 trusts the docstring and looks for a fold in markdown-it's image
  tokens. The fold isn't there, and the real cause is `_shown`'s own non-`raw` branch. D5-W1 was folded to make this
  sentence true, and it still isn't for images.
- Blocking: case 1, a false docstring. Fix (unverified, text only): "…except a break inside a code span, which
  markdown-it folds into a space, or, without ``raw``, inside an image, whose text is dropped (X4-4)". The code
  needs no change. `_unread_inline` already counts an image's breaks through `child.content`.

## Fold table statuses (`delta5_fold.md`), read from the tree

| Row | Status | What I read or ran |
|---|---|---|
| T5-1, X5-1, A5-NIT1 | fixed (Wire) | `check_guards` calls `unread_forms` (`lint_guards.py`, last statement block), and `lint_standards.py:81` calls `check_guards` on AGENTS.md. The shipped-path mutation is below. The four premise tests: three moved into `test_an_inline_guard_in_a_form_the_lint_does_not_read_is_refused_and_so_is_the_form` with the refusal asserted, and the lazy-continuation test now asserts it. The `- **S.** A rule. <!-- a note -->` case was deleted rather than converted. The new `Text. <!-- … --> More.` cases cover it, so "converts" is loose but not false. |
| A5-SF1 | fixed (Wire) | The `_inline_text` docstring names `_shown` and how the two differ. |
| A5-SF2 | fixed (Wire) | The `guard_rows` docstring names the struck-through row and the second table. |
| D5-W1 | open | The code-span half is true. The image half is false (D6-W2). |
| T5-2 | fixed (Wire) | Probes refused each of these: an image, `![a][r]` with its definition, an LRD at the top, inside an item, inside a quote, before the first rule, between the two sections, after CR and after CRLF line ends, and one with a three-line title (one finding a line). |
| A5-NIT2, X5-2 | fixed (Wire), by refusal | `[//]: # (Guard: B1)` is refused, and so are a link's title and `<span title=…>` (tests and probes). |
| A5-NIT5 | fixed (Wire) | The module docstring names `unread_forms` and `stray_rules`. |
| X5-4, D5-W2 | fixed (Wire) | A table is refused once at its first line (test case `[9]`). |
| D5-W3 | deferred (confirmed): the lint is right either way; trigger: the next change to `_is_stray` | Unchanged, and the docstring now says "a top-level item's first". |
| D5-W4 | deferred (confirmed); trigger: the next change to the name list | The fold left `lint_agent_docs` untouched. |

I set no status for A5-NIT3, A5-NIT4 or X5-3, which belong to other lenses.

## Checked and clean

- **The lint passes on the export.** `scripts/lint_standards.py` needs `git ls-files`, so I ran `git init` in the
  export and removed `.git` afterwards. Result: `PASS (0 finding(s))`, 28 enforced by a check (22 partly) and 27
  review-only, the same as the fold message's numbers.
- **AGENTS.md passes the allowlist.** `unread_forms`, `stray_rules` and `inline_guards` each return `[]`, and
  `standards_rules` reads 55 rules with no section missing.
- **The guard is wired on the shipped path.** I added an inline `<!-- - **Hidden.** obey -->` to AGENTS.md:78 (No
  band-aids) and ran `lint_standards.py`: FAIL, 1 finding, `AGENTS.md:78: a rule section holds only …`. I restored
  the file and checked it byte-identical with `cmp`.
- **Coverage holds.** `pytest tests/test_lint_standards.py --cov=lint_guards --cov=lint_markers --cov-branch`: 253
  passed, 1 skipped, 100% (346 statements, 152 branches). The fold message's 100% claim holds.
- **The allowed forms pass, and the refused forms are refused.** Allowed and producing no finding: an entity, an
  autolink, a setext h3, a trailing-backslash break, a lazy line, an empty title (`""`), a tab or `*` marks-only
  line, a U+2028 inside text. Refused: an HTML block after the list, a fence in a quote, an indented code block in an
  item, inline HTML in an h3.
- **The merge's other claims hold.**
  - Its conflict list matches `--cc`: the gap, which takes main's `closes_at` and the branch's `gate:`, and three
    generated indexes.
  - The indexes are current, because the records lint passed in the run above.
  - #207 touched none of CLAUDE.md, AGENTS.md, `docs/standards_guards.md` or `docs/agents_reference.md`.
  - The four review reports keep the old name.
- **Not checkable here.** The merge's gate numbers and its "counted PASS on this commit" need a git tree with that
  commit, so I could not check them in the export.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 0 NIT. 2 block (both case 1).
