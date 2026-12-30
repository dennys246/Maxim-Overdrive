# Delta 4, Wire integrity: phase1/agents-md, bfac448e → 688d33ef (+ merge d695f57e)

Reader: Wire integrity. I read `d4.diff`, both commit messages, the fold tables and the export of d695f57e (made
without `spikes/specgen1b/` and `spikes/specgen/runs/`). I ran code only in my own copy, `export_d4_wire`. It is
git-initialised with one local commit, has no network, and uses the agents-md venv with `PYTHONDONTWRITEBYTECODE=1`.
I restored every mutation, and `git status` in the copy was clean at the end. Nothing in the worktree was written.

## Proofs on the shipped path

- **Wiring.** `scripts/prepush.sh` runs `scripts/lint_standards.py --base "$BASE"`. `lint_standards.main` calls:
  - `check_guards`, which runs `guard_rows`, `stray_rules`, `inline_guards` and `standards_rules`, all on markdown-it
    tokens through `lint_markers.MARKDOWN`;
  - `check_agent_docs(files, repository_names(root, ignored=True))`;
  - `record_problems`, which runs `check_records` with base None or the merge base, and that reaches
    `_owner_sections`.
- **Baseline.** `lint_standards.py` on the unmodified copy printed `PASS (0 finding(s)); … 28 (22 of them partly …),
  … 27`. That is 55 rules, matching the commit message.
- **Mutation 1, through `main` in one run.** I made five changes:
  - added `<!-- x -->` after the bold title of "CI reruns need the owner's go" (the D3-W2 shape);
  - added a new rule `- **Probe rule.** <!-- draft --> Text, and <!-- c --> Guard: B1.` with no row;
  - added a third cell to the CI-reruns guards row;
  - created an untracked `.kiro/steering/a.md`;
  - created an untracked `.roorules`.

  The result was `FAIL (6 finding(s))`:
  - `standards_guards.md:51: not a row of two cells`;
  - `AGENTS.md:233: a rule's guard belongs in …`, so a guard after an inline comment is found;
  - `AGENTS.md:233: 'Probe rule.' has no row`, so a rule holding a comment is counted (D3-W2 closed);
  - `AGENTS.md:243: 'CI reruns …' has no row`, which follows from the refused row;
  - the `.kiro/steering/a.md` second-file finding;
  - the `.roorules` second-file finding.

  Review-only went from 27 to 26.
- **Mutation 2, through `main`.** I appended a second `log: boundaries` entry to O292's `owner_section`. The result was
  `FAIL (1 finding(s))`: `O292-…md: owner_section names log boundaries twice; …`. So lint_records' new refusal is
  reached by the gate's own records run, with no `--base` as well. `tests/test_records.py::
  test_an_owner_section_naming_its_log_twice_is_refused` holds it.
- **D3-W1 is closed.** The regenerated `docs/design/decisions/boundaries.md` row for O292 now shows
  `Working, "One instructions file" and "CI reruns need the owner's go"` in its owner column.
- **Generated indexes are current.** `scripts/records.py index` in the copy reported 17 files and 593 records (592
  plus B98), and `git status` was clean afterwards.
- **Citations resolve.**
  - **B98's file** exists and parses. Its `rule:` is "One owner per contract", which is an AGENTS.md title. The index
    lists it at `standards_backlog.md:77`.
  - **The standards_guards row** "One owner per contract" cites `check_contracts`, B36 and "B98 (its fences)", and
    the lint resolves all three (PASS).
  - **B97** now names the symlinked folder (T3-5). Its `lands_with` is an event (A3-N3), and the index row was
    regenerated.
  - **The lint_agent_docs comment** cites "agents_md delta 3, T3-6", and `delta3_fold.md` has a T3-6 row. All ten
    new names are tested in `test_lint_agent_docs.py:34-35`.
- **Tests.** In my copy, `tests/test_lint_standards.py`, `tests/test_lint_agent_docs.py` and `tests/test_records.py`
  gave 393 passed and 1 skipped.
- **Merge d695f57e.** `git diff --name-only 688d33ef d695f57e` lists 14 files, all under `spikes/specgen1c/`. None is
  sealed, and none mentions `CLAUDE.md` (a `grep -l` over those 14 files only). That matches the merge message.
  Records index: no change (above).

## Findings

**D4-W1, SHOULD-FIX. `scripts/lint_guards.py::_sections`: any h1 or h2 token ends a rule section, even one nested in a
blockquote or a list item. Rules a reader still sees under the section then drop with no finding, or the lint
crashes.**

`_sections` checks `tok.type == "heading_open" and tok.tag in ("h1", "h2")` but not `tok.level`. I probed it with
the real readers, adding to the Engineering standards section of a minimal file:
- `> ## Note\n\n- **B.** b`: `standards_rules` returns A and E only. B is missing, and `stray_rules` and
  `inline_guards` are empty. B is a rule rendered under "Engineering standards", yet it is not counted and nothing
  finds it.
- `- # Note\n\n- **B.** b`: `standards_rules` raises `IndexError` at `_rules`
  (`section[i + 1]`), because the section was cut right after a `list_item_open`. Through the gate this is a
  traceback, not a finding.
- Failure scenario: a session writes a quoted heading (`> ## Example`) or a heading inside a list item in a rule
  section. Every rule after it leaves the count with no finding. This is the T3-1 class, which all four readers
  called SHOULD-FIX in delta 3, by a new spelling.
- Proposed fix, **verified on probes**: add `and tok.level == 0` to the heading test. With that monkeypatched in:
  - the blockquote case reads B (line 13);
  - the list case reads `(11, None)` and B, so the empty title gets the loud "a rule with no bold title" finding;
  - the real AGENTS.md still reads 55 rules.

  I did not run the test suite with the fix. Its test needs to go red with `tok.level == 0` removed.

**D4-W2, NIT. `scripts/lint_guards.py::stray_rules`: two rule shapes a reader sees still leave no finding.**
- `> **Q.** quoted rule`, a bold paragraph inside a blockquote. Its paragraph is level 1 and comes straight after
  `blockquote_open`, so it is neither "level 0" nor "nested". `> - **S.**` is caught, but this form is not.
- `<!-- c --> **H.** shown text Guard: B1`. CommonMark makes that whole line an HTML block, and GitHub shows the text
  after `-->`. `shown_html` exempts every `html_block` that starts with `<!--`, so neither the rule nor its inline
  guard is seen.

Both are the "rule drops out without a word" class, but they need an unusual spelling. The docstring's claim "a
comment hides what it holds" holds only for text inside the comment, not text after it on the same line.

Proposed fix (unverified):
- treat as stray any bold-opening paragraph that is not the first paragraph of a level-1 `-` item;
- for a comment block, test whether any non-blank text follows the last `-->`.

**D4-W3, NIT. `docs/standards_backlog/B98-…md` body: "twice (its table scan and its block scan)".**
`lint_contracts.py`'s two hand-made trackers are `blocks` (line 82) and `markers` (line 183). There is no table scan.
The record's own `lands_with` says "block or marker scan", which is correct, so the body contradicts its own
trigger. Failure scenario: the session that lands B98 looks for a table scan that doesn't exist, and may miss
`markers`. Fix (unverified): "its block scan and its marker scan". The record is new on this branch, so it may still
be edited.

**D4-W4, NIT. `scripts/lint_agent_docs.py::OTHER_INSTRUCTIONS`: Roo's per-mode fallback file `.roorules-<mode>` is not
matched.** The new comment names Roo's `.roo/rules-<mode>/` folders, and `.roorules` was added as an exact name. To my
knowledge Roo also reads `.roorules-<mode>` files as the per-mode fallback. Because names are matched exactly, a
`.roorules-code` file passes. I could not check Roo's documentation (no network), so this is **unverified**. The
author should check it against the same source T3-6 cites.

**D4-W5, NIT. Commit message 688d33ef: "`_shown_lines`, FENCE, ROW, STRAY and `_plain` are gone."**
The STRAY regex is gone, but the name `STRAY` is still there, now as the message string (`lint_guards.py:38`). The
other four are gone (grep of `scripts/` and `tests/`). Harmless, but the claim is literally false about one name. No
fix is needed beyond noting it. Messages don't change once signed.

## Commit messages against the tree

| Claim | Read |
|---|---|
| lint_guards reads sections, rules, stray blocks, inline guards and table rows from markdown-it tokens through `lint_markers.MARKDOWN` | True; D4-W1 is a gap in how it uses them |
| Rules are the top-level `-` items; a title is the bold run's shown text | True (`_rules`, `_title`) |
| `stray_rules` and `inline_guards` are two functions (A3-N2) | True |
| A third cell, or a cell a one-column header drops, is refused from the raw line; a pipe line outside a table is "not a row" | True (probes: three-cell header, one-column header, padded cell) |
| A row with a comment in a cell stands (T3-2 / D3-W4) | True: `\| R. \| B1 <!-- n --> \|` reads `R. → B1` |
| An info-string closer no longer closes (D3-W3) | True: the probe from my delta-3 report now reads no `Z.` |
| No findings, 55 rules, 55 rows, 28 checked, 22 partly, 27 review-only | True (my run) |
| O292 has one entry; `_owner_sections` refuses a log named twice | True, through `main` (mutation 2) |
| T3-6 names added with tests | True; see D4-W4 for a possible miss |
| B97 names a symlinked folder, and its trigger is an event | True. The guards row's note still reads "(a file inside a wholly ignored folder)", which is incomplete but not wrong |
| B98 records lint_contracts' trackers | True, apart from the naming slip in D4-W3 |
| Mutation proofs in `mutate_d3.py` | Not checkable from the tree. I repeated three through `main` (mutation 1) and one more for lint_records (mutation 2) |
| Pre-slot gate: 1 failure and 99% coverage, both from an uncommitted O292 | Plausible. The counted PASS on d695f57e (11,461 passed, 100%) is consistent with it |
| Merge: 14 files, all `spikes/specgen1c/`, no index change, none cites CLAUDE.md | True |

## Fold statuses (Wire), `delta3_fold.md` rows in my lens

| Row | Status | Read |
|---|---|---|
| T3-1, A3-SF1, D3-W2, X1 | fixed (Wire) for the shapes named; residue D4-W1 (SHOULD-FIX) and D4-W2 (NIT) | An inline comment, a fence in an item, a ```` ```x``` ```` code span and a blockquoted `- ` rule are all read. A rule with a comment is counted through `main`. A heading nested in a quote or an item still cuts the section |
| A3-SF2, A2-4 | fixed (Wire) | `_shown_lines`, FENCE, ROW, `_plain` and the STRAY regex are gone (D4-W5). B98 exists, resolves, and is cited by the guards row. Its trigger is an event. Body slip in D4-W3 |
| D3-W1, A3-N1 | fixed (Wire) | One entry; the index shows both rules; the log-named-twice refusal is reached through `main` and tested |
| T3-2, D3-W4, X (correction) | fixed (Wire) | A comment in a cell hides only itself (probe), and the test pins it |
| T3-3, X3 | fixed (Wire) | A guard after an inline comment is found through `main`. A guard after a block-opening comment line is not (D4-W2) |
| T3-4, D3-W3 | fixed (Wire) | Rows come from table tokens. The info-string closer, the fence after a table and an indented row are all read as GitHub shows them |
| T3-5 | fixed (Wire) | B97's body names the symlinked folder |
| T3-6 | fixed (Wire) | Ten names, tested; `.kiro/steering/` and `.roorules` are refused through `main`. Possible miss in D4-W4 (unverified) |
| A3-N3 | fixed (Wire) | B97's `lands_with` is an event |
| X (gate) | fixed (Wire) | The counted PASS is on d695f57e, the merge that contains 688d33ef. bfac448e is not handed over |

Delta-2 statuses in `round1_fold.md`: the Wire entries match what my delta-3 report set (T2-1, T2-2 with residue,
T2-3 with residue, T2-4, T2-5/W2-3 deferred to B97, W2-2 fixed, W2-4 open). With this fold, W2-4 is **fixed (Wire)**
through D3-W1.

## Summary

0 BLOCKER, 1 SHOULD-FIX (D4-W1), 4 NIT. Every new mechanism is on the shipped path: the markdown-it guard reader,
the new second-file names and lint_records' log-named-twice refusal each turned a mutation red through
`scripts/lint_standards.py` main. The generated indexes are current, and D3-W1 is closed. D4-W1 is one more spelling
of the class this fold set out to close. Its fix is one condition, verified on probes, and needs a test that fails
without it.
