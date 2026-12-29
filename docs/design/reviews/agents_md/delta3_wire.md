# Delta 3, Wire integrity: phase1/agents-md, 52ca9522 → bfac448e

Reader: Wire integrity. I read `d3.diff` and the export of bfac448e (made without `spikes/specgen1b/`). I ran code in
my own copy, `export_d3_wire`, git-initialised with one local commit and no network, using the agents-md venv with
`PYTHONDONTWRITEBYTECODE=1`. Probes are in `<scratchpad>/wire_probe.py`. Nothing in the worktree was written.

## Correction to my own round-2 report first

W2-4's proposed fix was mine, marked unverified: "add `Working, \"CI reruns need the owner's go\"` to
`owner_section`". The author followed it, and it does not work. See D3-W1. I should have read `records_index.py`
before proposing it.

## Proofs on the shipped path

- **The gate runs the changed checks.** `scripts/prepush.sh:107` runs `scripts/lint_standards.py --base "$BASE"`.
  `lint_standards.main` calls `check_guards` (line 81), which calls `stray_rules`, `standards_bullets` and
  `guard_rows`, all now reading through `_shown_lines`. Line 85 calls
  `check_agent_docs(files, repository_names(root, ignored=True))`.
- **Baseline.** `lint_standards.py` on the copy prints `PASS (0 finding(s)); … 28 (22 of them partly …), … 27`.
  That matches the commit message and the guards row's new B97 citation (21 → 22 partly).
- **Mutation through `main`, in one run.** I added a third cell to the `CI reruns` guards row, put a bare
  `**Guard**: B1` line after that rule in AGENTS.md, added an ignored `.claude/CLAUDE.md` (with `.claude/` in
  `.git/info/exclude`), and added an untracked `GEMINI.md`. The result was `FAIL (4 finding(s))`:
  `standards_guards.md:51: not a row of two cells`, `AGENTS.md:243: write a rule as a '- **Title.**' bullet`,
  `AGENTS.md:241: … has no row`, and `GEMINI.md: … instead of AGENTS.md, or beside it (O292)`. Review-only dropped
  to 26. `.claude/CLAUDE.md` passed, which is the escape B97 records. So the T2-1 refusal, the new STRAY form, the
  W2-2 message and the wiring all run in the gate's own `main`. I restored the copy afterwards.
- **`repository_names(ignored=True)`.** The shipped check uses it (`lint_standards.py:85`), and so does the
  repository test now (`test_lint_agent_docs.py:21`). `tracked_text_files` keeps `ignored=False`, which is right: it
  reads contents, and ignored contents would include `.venv/`. The isolation allowlist key moved with the rename.
  No caller of `tracked_names` is left.
- **Generated indexes.** `scripts/records.py index` in the copy reported 17 files and 592 records, and
  `git status` was clean. Both `docs/standards_backlog.md` and `docs/design/decisions/boundaries.md` match a
  regeneration.
- **Citations.**
  - B97's file exists, parses, and its `rule:` is exactly the AGENTS.md title "One instructions file".
  - The guards row cites `check_agent_docs` and B97, and the lint resolves both.
  - O292's new owner-section path `AGENTS.md` exists. Its cell names a real rule (AGENTS.md:241).
  - Every AGENTS.md rule title has exactly one guards row (lint PASS, 55 rules).
  - The module docstring cites B97.
- **Tests.** I ran `test_lint_standards.py`, `test_lint_agent_docs.py`, `test_isolation.py` and `test_records.py`
  together: 432 passed, 1 skipped, 1 failed. The failure is
  `test_isolation.py::test_the_allowlist_names_only_sites_that_exist`, which tries to open
  `spikes/specgen1b/scorer.py`. That file is missing only because the export leaves out the sealed set, so it is not
  the branch's failure.

## Findings

**D3-W1, SHOULD-FIX. `docs/design/decisions/boundaries/O292-…md::owner_section` together with
`scripts/records_index.py` line 142: the W2-4 fold adds an entry that never renders.**
The format is "each log's own cell" (records_layout §4, RL16). The index reads it as
`next(e["cell"] for e in owner_section if e["log"] == log)`. O292 now has two entries for log `boundaries`, so only
the first is ever shown. The regenerated row's owner column still reads `Working, "One instructions file"`. In the
decision tree, every other multi-entry record (O5, O172, O171, T2 and others) has one entry per log, and cites
several places within one cell (`§3.1, §6.2`).
- Failure scenario: exactly W2-4's. A reader of the boundaries index searching for the CI-rerun rule's owner finds
  no decision. Once the record merges it never changes, so the dead entry stays for good.
- Second defect: `scripts/lint_records.py::_owner_sections` says "a stray entry never renders", yet it accepts a
  second entry for the same log. That is a lint gap of the same kind it was written to close.
- Proposed fix (unverified): one entry, with the cell `Working, "One instructions file", "CI reruns need the owner's
  go"`. Then regenerate the index. Optionally, `_owner_sections` could refuse a log named twice, with a test that
  fails without it.

**D3-W2, SHOULD-FIX. `scripts/lint_guards.py::_shown_lines`: a line that Markdown shows is dropped whole when it
holds an inline HTML comment, so a rule can leave the count with no finding.**
The branch `elif comment or "<!--" in line` drops the whole line, including the text around the comment. Delta 2
made `standards_bullets` and `stray_rules` read through `_shown_lines`, so this now reaches AGENTS.md rules.
Run with `wire_probe.py` on the real AGENTS.md and guards table:
- Baseline: `([], checked=28, partly=22, review_only=27)`.
- `- **CI reruns need the owner's go** <!-- x --> (owner …`: the only finding is that the guards row "matches no
  rule"; review-only drops to 26.
- The same edit with that rule's row also deleted: `([], …, review_only=26)`. No finding at all. One rule is gone
  from the count, and nothing holds it.
- Failure scenario: a session adds a new rule written `- **X.** <!-- draft --> Text.` and gives it no guards row.
  The gate passes, and the rule is held by nothing. That is the class T2-3 closed. The rule's continuation lines also
  join the rule above it. An inline guard written after an inline comment (`… <!-- c --> Guard: B1`) escapes too.
- The commit title says "reads only what Markdown shows". It now also drops what Markdown shows.

**D3-W3, NIT. `scripts/lint_guards.py::_shown_lines`: a fence line with an info string closes an open fence.**
CommonMark does not let a closing fence carry an info string. `guard_rows("x\n```text\n| A. | B1 |\n```python\n|
Z. | B1 |\n```\n")` returns `{'Z.': …}`, a row that GitHub shows as code. This is the T2-2 / W2-6 class (hidden rows
read), with one more spelling.

**D3-W4, NIT. Fold-table row E2-5 does not match the tree.** Its cell says a row with a trailing comment is "now
'not a row of two cells'". In fact `_shown_lines` drops the line before `ROW` sees it.
`guard_rows("…| R. | B1 | <!-- note -->\n…")` returns no `R.` and no problem. The rule then gets "has no row", so the
outcome is loud, but the stated mechanism is wrong. (This row belongs to Executor's lens. I list it because the claim
is about the wire.)

Root cause of D3-W2 to D3-W4: `_shown_lines` hand-rolls CommonMark. `scripts/lint_markers.py` in the same gate
already parses Markdown with markdown-it (`MARKDOWN = MarkdownIt("commonmark").enable(["table", …])`), and its
docstring explains why ("rather than by a hand-written approximation"). Each round has found new holes in
`_shown_lines`: delta 1 E5, delta 2 T2-2 / W2-6 / E2-5, and now D3-W2 and D3-W3. Proposed fix (unverified): have
`lint_guards` take its shown lines, or its list items and table rows, from markdown-it tokens as `lint_markers` does.
That would remove the third tracker A2-4 names, rather than adding a fourth.

## Commit message against the tree

| Claim | Read |
|---|---|
| `_shown_lines` skips fences (``` / ~~~, ≤3 spaces, closed by the same mark at least as long) and HTML comments | True for those shapes; it also drops shown text around inline comments (D3-W2) and closes on an info string (D3-W3) |
| `_plain` unescapes entities, drops emphasis and backslashes; inline guard on every section line | True (`stray_rules`); parametrised tests pass |
| ROW refuses a third cell; STRAY catches numbered, dash-tab and bare bold | True; proved through `main` |
| `repository_names(root, *, ignored=False)`; the repository test reads ignored names | True |
| O292 names its second owner section and B97 | B97 true; the second owner section is in the record but never renders (D3-W1) |
| 28 checked (22 partly), 27 review-only | True (my run) |
| All twelve reports are committed and redacted | 12 reports plus the fold table; no home path matched `/Users/`, `/home/` or `-Users-` |
| Mutation proofs in the scratchpad's `mutate_d2.py` | Not checkable from the tree; I repeated three of them through `main` (above) |
| "The counted gate runs on this commit" | No PASS line for bfac448e was given to me; not verified |

## Fold statuses (Wire), delta-2 rows that touch my lens

| Row | Status | Read |
|---|---|---|
| T2-1 | fixed (Wire) | A third cell is refused through `main` (mutation above); the real table passes |
| T2-2, W2-6, E2-1 | fixed (Wire), with the residue in D3-W3 | Tilde, indented and length-checked closers hold; three fence test cases pass. An info-string closer still closes |
| T2-3, E2-2 | fixed (Wire) for the three forms; see D3-W2 | Numbered, dash-tab and bare bold are refused (bare bold proved through `main`). A rule with an inline comment leaves the count silently |
| T2-4, E2-2 | fixed (Wire) | The inline guard is searched on every shown section line after `_plain`; the lazy-continuation test passes |
| T2-5, W2-3 | deferred (Wire) to B97 | B97 exists and is cited by O292, the guards row and the module. Reason: walking ignored folders would read `.venv/` and other sessions' `.worktrees/`. Trigger: B97's lands-with, a name list that walks only the folders a tool reads instructions from. Confirmed: `.claude/CLAUDE.md` still escapes |
| W2-2 | fixed (Wire) | Gate output prints "instead of AGENTS.md, or beside it (O292)" |
| W2-4 | open | The entry is added but never renders in the index (D3-W1) |
| W2-5, A2-3 | fixed (Wire) | The test and the gate make the same call; renamed everywhere |
| E2-5 | open | The fold cell's mechanism is false (D3-W4); the outcome is still loud |
| W2-1 | open | No owner ruling is in the tree. If none comes before merge, it needs a home that outlives this fold table (an owner question or a B36-style row, trigger: the next law that reads no cells) |

I left A2-1, A2-2, E2-3/A2-5 and E2-4 `open`: they are outside my lens. I saw nothing in them that contradicts the
tree.

## Ruling on A2-4 (author-deferred)

**Deferral rejected; open.** The deferral compares `_shown_lines` with `lint_contracts`' two backtick trackers and
waits for "the next change to its fence handling". The comparison that matters is `lint_markers`, which already
parses Markdown correctly in the same gate. `_shown_lines` is new on this branch, so it is not legacy to wait on. It
has now needed fixing in two rounds, and this round finds two more holes, one of them silent (D3-W2). A third
hand-rolled pass would be a band-aid on an approximation. The fix belongs on this branch: read through markdown-it.
Moving `lint_contracts` onto the same reader can stay deferred on the author's trigger. Owner override applies as
usual.

Counts: 0 BLOCKER, 2 SHOULD-FIX (D3-W1, D3-W2), 2 NIT (D3-W3, D3-W4).
