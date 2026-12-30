# Delta 3, Architecture lens: phase1/agents-md, 52ca9522..bfac448e

I reviewed `d3.diff` and the export of bfac448e. Anything I ran, I ran in my own copy
(`scratchpad/export_d3_arch`, copied without `spikes/specgen1b/`), with the worktree's venv and
`PYTHONDONTWRITEBYTECODE=1`. The worktree was used only for read-only git queries (`git show 52ca9522:scripts/lint_guards.py`,
`ls-tree`, `check-ignore`, `merge-base`). Nothing under the sealed tree was read.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 5 NIT.

## Findings

### SHOULD-FIX 1: a rule with an inline HTML comment drops out of the count without a finding (regression in this fold)

`scripts/lint_guards.py::_shown_lines`, as used by `standards_bullets` and `stray_rules`.

`_shown_lines` drops the whole line whenever the line holds `<!--`, including the text before and after the comment.
Before this fold, `standards_bullets` read raw lines. Now it reads `_shown_lines`, so a rule bullet whose first line
carries a comment is not read at all. The same goes for the inline-guard search, which moved from the joined bullet
(`check_guards`) to single lines (`stray_rules`). That move loses a guard split across a line break.

I measured both with a probe (`scratchpad/arch_probe.py`) that edits the real `AGENTS.md` and calls
`check_guards` against the real guards table and backlog:

| Input added before "Keep Maxim untouched" | 52ca9522 | bfac448e |
|---|---|---|
| `- **Brand new rule.** Text. <!-- note -->` (no row) | `'Brand new rule.' has no row` | **`[]`**, counts unchanged at 28/22/27 |
| `... untouched from here.** Guard: B1 <!-- x -->` | inline-guard finding | only "row matches no rule" (still red, for the wrong reason) |
| `... see Guard` newline `  : B1` | inline-guard finding | **`[]`** |

**Failure scenario.** A session adds a rule and leaves a review note on its first line as an HTML comment. The gate
passes and the rule has no guard row. The count printed under B35 omits the rule. The rule's continuation lines,
which start with two spaces, are appended to the previous bullet's text. This is the silent drop that T2-3 was
folded to prevent.

**Fix, verified for the first two rows.** `_shown_lines` yields each line with its comment text removed, through a
helper `_uncommented(line, comment) -> (shown, still_open)`, instead of dropping the line. With that change:

- the probe gives the 52ca9522 results for the first two rows;
- `tests/test_lint_standards.py` gives 196 passed and 2 failed, and the same two fail unpatched in the export
  because it has no `.git` (`CalledProcessError`);
- every test this delta added passes;
- ruff is clean, and mypy reports nothing in `lint_guards.py`.

The split guard (third row) needs the inline-guard search on the joined bullet as well. That part is unverified.
SHOULD-FIX 2 removes all three problems at once.

### SHOULD-FIX 2: `lint_guards` hand-rolls Markdown while the repository already parses it, the root cause of every delta-2 Trust and Executor finding

`scripts/lint_guards.py` (`ROW`, `SEPARATOR`, `STRAY`, `FENCE`, `_plain`, `_shown_lines`, `standards_bullets`).

`scripts/lint_markers.py` already reads documents "by markdown-it as CommonMark plus GitHub's tables, the way they
render, rather than by a hand-written approximation" (`lint_markers.MARKDOWN`). `markdown-it` is in the lock.
`lint_guards` instead approximates by hand fences, comments, list items, lazy continuations, emphasis, escapes,
entities and table cells. This is the third round of holes in that approximation:

- delta 1: comments and fences;
- delta 2: `~~~` fences, indented fences, numbered items, a tab after the dash, `**Guard**`, `\:`, `&#58;`, a third
  table cell;
- now: inline comments and split guards.

Each fold adds another regex special case (`STRAY` grew from 3 to 6 alternatives in this delta). The charter's
no-band-aid rule names this pattern: a fix that has to be repeated each time a new shape turns up.

The parser would also settle cases the regexes still get wrong:

- `_plain` searches code spans, so a rule can't quote `` `Guard:` `` in code;
- a closing fence with an info string closes the fence here but doesn't in CommonMark.

**Partly verified proposal.** I parsed `AGENTS.md` and `docs/standards_guards.md` with `lint_markers.MARKDOWN`:

- it finds 55 top-level list items under the two headings and 55 body rows, the same as the hand-rolled reader
  (28 + 27);
- a third cell is dropped, as GitHub drops it, so it is neither read nor counted;
- `<!-- note -->` comes back as a separate `html_inline` token;
- a guard split across lines comes back as `text, softbreak, text`, which a joined search matches.

I have not written or run the full rewrite. My rough estimate is that the reading half becomes about 40–60 lines and
`ROW`, `SEPARATOR`, `STRAY`, `FENCE`, `_plain` and `_shown_lines` are deleted. If the author judges this bigger than
the branch, the rule says to stop and ask the owner. Folding only SHOULD-FIX 1's patch is the smaller fix, and it
should not be chosen quietly.

### NIT 1: O292's second `owner_section` doesn't reach the index, and the schema means one cell per log

`docs/design/decisions/boundaries/O292-....md` (front matter), `scripts/records_index.py` line 142.

The index takes `next(cell for entry if entry.log == log)`, so it shows the first entry for each log only. The
`_OWNER_SECTIONS` comment in `scripts/records.py` says "each log's own owner-section cell". The W2-4 fold added a
second `log: boundaries` entry, and the generated `docs/design/decisions/boundaries.md` row for O292 still shows only
`Working, "One instructions file"` (this is in the diff).

**Failure scenario.** A reader of the decisions index, the view the records layout gives people, sees no owner for
the CI-rerun rule. `lint_records._owner_sections` doesn't refuse two entries for one log either, so this kind of fold
passes without a word.

**Fix, unverified.** Use one entry whose cell names both rules: `Working, "One instructions file" and "CI reruns need
the owner's go"`. Optionally, `lint_records` could refuse a log named twice, through a backlog row.

### NIT 2: `scripts/lint_guards.py::stray_rules` now has two jobs, and its docstring describes one

The function now also reports inline guards, but its name and docstring still say "lines … shaped like a rule that
the lint would not read". The module docstring still describes the inline-guard refusal as part of the rule check.
SHOULD-FIX 2 removes this. If that isn't done, split the guard search into its own function.

### NIT 3: B97's `lands_with` describes a fix, not a moment

`docs/standards_backlog/B97-...md`.

The deferral is honest and the hole is narrow. The repository doesn't ignore `.claude/` (`git check-ignore` on
`.claude/CLAUDE.md`: not ignored), so only a user's global ignore file opens the hole. But "a name list that walks a
wholly ignored folder without reading other sessions' worktrees or the venv" is a description of the fix, and
nothing will ever trigger it.

The reason given for not fixing it now also covers only the naive fix. The allowlist walk that B97 itself names
(`.claude/`, `.cursor/`, `.github/`, …) never enters `.venv/` or `.worktrees/`.

**Failure scenario.** The row stays open indefinitely, as B96's "if one is ever built" does, while a cheap closure
sits in its own text.

**Fix, unverified.** Name a real trigger, such as "the next change to `lint_agent_docs`, or a provider adding an
instructions folder", or fold the allowlist walk now.

### NIT 4: `scripts/lint_repo.py::tracked_text_files` and the module docstring still say "tracked"

This predates the branch, but the rename stopped next to it. `tracked_text_files` reads untracked files that aren't
ignored too (`-co`), and the module docstring says "the tracked text files".

`repository_names` is the right name, and the call sites, the real-tree test and the `ALLOWED_SPAWNS` key all match
it. No `tracked_names` is left in `scripts/`, `tests/` or `src/`. The `ignored` flag changes what the list holds:
with it set, wholly ignored folders appear as names ending in `/`. Its docstring says so, which is acceptable.
Renaming `tracked_text_files` to match is optional.

### NIT 5: the fold table is at 2,614 words of the 3,000-word review-report budget

`docs/design/reviews/agents_md/round1_fold.md`.

The delta-3 rows will push it past the budget (O22). Put delta 3's fold in its own file and link it.

## Statuses (Architecture rows, read from bfac448e)

| Id | Status | What I read |
|---|---|---|
| A2-1 | fixed (Arch) | `docs/design/reviews/agents_md/` holds 12 reports: round 1, delta 1 and delta 2 for four lenses. A grep for home-path and scratchpad patterns finds nothing. |
| A2-2 | fixed (Arch) | The `docs/standards_guards.md` header now says "Each rule under `AGENTS.md`'s first principle and its engineering standards", which matches `STANDARDS_HEADINGS`. |
| W2-5, A2-3 | fixed (Arch) | The function is now `repository_names(root, *, ignored=False)`. `lint_standards.main` and `test_the_repository_passes_both_checks` both pass `ignored=True`, the `ALLOWED_SPAWNS` key is renamed, and no stale name is left. NIT 4 covers its neighbour. |
| E2-3, A2-5 | fixed (Arch) | "One instructions file" is rewrapped and none of its lines exceeds 120 characters. The lines still over 120 (42, 185, 263) predate this branch. The rule now reads "No session reruns any workflow". |
| A2-4 | open (Arch): deferral rejected | See the ruling below. |
| T2-5, W2-3 | deferred (Arch concurs). Reason: listing inside ignored folders reads other sessions' trees. Trigger: weak, see NIT 3. | Trust and Wire own the final status. B97 is cited by the guards row, O292, the module docstring and the record. The gate counts 28 checked, 22 partly checked and 27 review-only. |

Arch notes on rows other lenses own:
- **T2-3 and T2-4:** their fold introduced SHOULD-FIX 1's regression.
- **W2-4:** "fixed" holds for the record but not for the index (NIT 1).

## Ruling on A2-4 (author's deferral of the third fence tracker)

**Rejected; status open.** Three reasons:

1. **The trigger has already fired, in the wrong place.** The trigger watches `lint_contracts`' fence handling, but
   this fold changed `lint_guards`' fence handling and widened the gap the deferral was meant to watch. `_shown_lines`
   now understands `~~~` and indented fences. `lint_contracts.blocks` and `lint_contracts.markers` still use
   `startswith("```")`. Such fences exist in the tree, for example `docs/design/research/time/engine_mapping.md:468`
   and `docs/design/reviews/step3a/delta.md:66`. So three readers now disagree on documents that exist.
2. **The deferral's reason describes a correction, not a risk.** "Moving `lint_contracts` to it changes how it reads
   every design document" is true, but the changes it would make are fixes. The finding was also never about
   `lint_contracts` adopting `_shown_lines`. There is already a fourth reader, a real parser
   (`lint_markers.MARKDOWN`). The single helper should come from it, not from the hand-rolled copy.
3. **No record holds the deferral.** A deferral that exists only in the fold table's author column has no backlog row,
   so nothing in the records shows it is still open. AGENTS.md defers a finding with no code to mark as a backlog row
   or a known gap.

**What closes it.**

- `lint_guards` moves to `lint_markers.MARKDOWN` on this branch (SHOULD-FIX 2).
- `lint_contracts`' two trackers become a backlog row whose trigger is an event, for example "the next change to
  `lint_contracts`, or a contract marker found inside a `~~~` or indented fence". Moving them on this branch is not
  required.

If the owner rules that SHOULD-FIX 2 is out of scope for this branch, A2-4 still needs that backlog row, and it
should cover `lint_guards` too.

## Checked and clean

- **Record rules.**
  - O292 is not on origin/main (`git ls-tree`), so editing it does not break "a decision record never changes".
  - origin/main is an ancestor of HEAD.
  - B97's `rule` matches the AGENTS.md title and its guards row.
  - The B97 row in the generated `standards_backlog.md` matches the record.
- **One owner per contract.**
  - The 31 KiB ceiling appears as a number only in `lint_agent_docs.MAX_BYTES` and in O292 (a record). AGENTS.md says
    "its byte ceiling".
  - The CI-rerun rule's text is in AGENTS.md, and O292 records the ruling.
  - The B97 escape is stated in its record and pointed to from the guards row, O292 and two docstrings. These are
    descriptions that cite the row, not second copies of a contract.
  - The guards header points to the AGENTS.md preface for what a guard may cite.
- **Size tripwires.**
  - `lint_guards.py` is 237 lines, and every function body is under 40 code lines (`check_guards` is about 30).
  - `lint_repo.py` is 54 lines.
  - AGENTS.md is 29,334 bytes, under `MAX_BYTES` (31,744).
- **Band-aids.** No `TEMPORARY` marker, pragma, `noqa` or loosened check was added. `ROW` now fails closed on a third
  cell, and a `\|` in a cell is refused, not misread. The regex pile-up is SHOULD-FIX 2.
