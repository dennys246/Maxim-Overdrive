# Delta 6, Trust boundary lens (export at f8d6dc43)

Read and ran only the export. Python: the agents-md venv, `-I`, `PYTHONDONTWRITEBYTECODE=1`. Every probe printed
`lint_guards.__file__` as the export's `scripts/lint_guards.py`. Probe scripts are in `<scratchpad>/t6/`.

Environment note (not a finding): `scripts/lint_standards.py` and two tests in `tests/test_lint_standards.py`
(`test_the_repository_documents_need_no_marker_exemption`,
`test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`) fail in the export because it is not a
git repository (`git ls-files` exits 128). The other 251 pass. So I called `check_guards` directly on the export's
AGENTS.md: no findings, `GuardCounts(checked=28, partly=22, review_only=27)`, matching the fold message.

## Findings

### T6-1 SHOULD-FIX: `scripts/lint_guards.py::_is_stray` (and the module docstring)
**Defect.** The module docstring says "no rule goes uncounted: ... so is a rule-shaped block the lint would not read
as one (stray_rules)". A heading whose text opens with a bold title is rule-shaped, and nothing refuses it.
Headings are on the allowlist, and `_is_stray` only looks at `bullet_list_open` and `paragraph_open`.
**Scenario.** Under `## Engineering standards`: `### **Never push main.** Ask the owner first.` gives
`unread_forms`, `stray_rules` and `inline_guards` all empty, and `standards_rules` returns only the other rules. An
agent reads the rule, but no guard row is asked of it. This is the same shape as the bold paragraph in a blockquote
that `_is_stray` already refuses.
**Blocks:** case 1, a false claim in the module docstring. The form itself is unlikely in AGENTS.md, whose `###`
headings are plain group titles.
**Fix (verified).** In `_is_stray`, add `if tok.type == "heading_open": return _title(section[i + 1]) is not None`.
I ran it in the export:
- the bold h3 now gets the STRAY finding;
- a plain `### Never push to main` still passes;
- the real AGENTS.md still has no findings, with the same counts;
- `tests/test_lint_standards.py` gave 251 passed and the same 2 git-environment failures.

I restored the file afterwards (`cmp` identical). The other fix is to narrow the docstring to "a paragraph or bullet
shaped like a rule". The code fix is the smaller change and keeps the claim true.

### T6-2 NIT, deferred: a rule written as plain prose (a top-level paragraph, or a heading with no bold title)
**Defect.** A rule written as plain prose passes with no finding and is not counted. Examples:
`Never push to main; always ask the owner.` as a paragraph, or `### Never push to main` as a heading.
**Why deferred.** The owner's allowlist admits paragraphs and headings on purpose, and the sections' intros are
prose. Deciding whether prose is a rule is review's job, and no form check can do it.
**Trigger.** A rule section gains a top-level paragraph or heading other than its intro or a group title, or
`_is_stray` changes.

### T6-3 NIT, deferred: a new level-1 or level-2 heading (setext included) ends a rule section
**Defect.** Anything after a new top-level `#`, `##`, `===` or `---` heading is outside the rule section, so it can
hold anything without a finding: comments, HTML, unrowed rules.
**Scenario.** `Paragraph\n-` or `Paragraph\n---` inside Engineering standards. The writer may mean a separator or an
empty item, but markdown-it reads a setext h2. Rules after it that already have rows still raise "matches no rule",
so they fail loudly. A new rule after it is silent.
**Evidence.** A random fuzz with a comment oracle (`t6/fuzz2.py`, 12k reaching inputs) found every remaining
"comment with no finding" case was this setext cut. After I removed `---`/`===`, the leaks that were left were all
`- ` lines acting as setext underlines.
**Why deferred.** The design scopes the lint to the two named sections, and none of the 2026-12-29 rulings asks for
more.
**Trigger.** A heading of level 1 or 2 added between `## Engineering standards` and `## Licensing`, or a change to
`_sections`.

### T6-4 NIT, deferred: a link destination holds text the lint doesn't read
**Defect.** `See [x](<Never push to main, Guard: none>).` passes with no finding. A link without a title is allowed,
and `_shown` and `_guard_line` don't read the destination.
**Why deferred.** No plausible AGENTS.md puts prose in a URL.
**Trigger.** A link in a rule section whose destination is not a path or URL, or the next change to `READ_INLINE`
or `_guard_line`.

### T6-5 NIT, deferred: `MARKS_ONLY` refuses a line holding two bullet marks
**Defect.** `- *` (an empty nested item) is refused as unread. The pattern allows only one bullet mark.
**Why deferred.** The refusal is conservative, it isn't a crash, and AGENTS.md holds no such line.
**Trigger.** The lint refusing a real AGENTS.md line, or a change to `MARKS_ONLY`.

## Fold table statuses (delta5_fold.md, the rows this lens covers)

- **T5-1, X5-1, A5-NIT1: fixed.** `_unread_inline` refuses `html_inline`. I checked an inline comment mid-line
  (refused, line 7), a comment block (refused), and a multi-line comment inside an item (refused at its line). The
  message's correction of the e02e9850 overclaim is first in the message.
- **T5-2: fixed.** An image is refused. A link-reference definition is refused at top level (`[^1]: Never`,
  `[x]: /u "title"`) and inside an item (`  [r]: /u`), through `_unread_lines`. A refdef-looking line that continues
  a paragraph is paragraph text, so it is read and needs no refusal.
- **A5-NIT2, X5-2: fixed.** The row's claim holds for the three forms it names:
  - `<span title="Guard: none">` is refused as inline HTML;
  - `[x](/u "Never push")` is refused, because a link's title is outside the allowlist;
  - `[//]: # (Guard: none)` is refused as an unheld line.

  The link destination (T6-4) is a new form, deferred.
- **X5-4, D5-W2: fixed.** A table in a rule section is refused once, at its first line.
- **A5-NIT5: fixed.** The module docstring names `unread_forms` and `stray_rules`. Its "rule-shaped" claim is T6-1.

## Checked and clean

- **The allowlist against the brief's forms** (`t6/probe.py`, 46 cases):
  - Refused: HTML block, comment block, inline comment, ordered list, table, fence, fence inside an item, indented
    code (after a paragraph), thematic break, image, link title, refdef with a title or one word, HTML in an h3, a
    comment after a CR-only line ending, a comment after U+2028 or NUL.
  - Read: entities (`Guard&#58;` is found by `inline_guards`), escaped `\<!--`, an unclosed inline `<!--` (read
    as text), autolinks.
  - Stray: lazy continuation and nested quotes (bold paragraph), a quote holding a list, nested bold items, a lone
    `+` or `*` list.
  - Rules with no title, which `check_guards` reports: task-list items, a heading inside an item, nested `*` under
    a plain `-`.
  - Counted correctly: CRLF and tab bullets.
- **Crashes.** 60,000 random inputs over the same alphabet (4 seeds, `t6/fuzz.py`) went through `check_guards` and
  `guard_rows` with 0 exceptions. By reading: every `next()` and `assert` is backed by an invariant markdown-it keeps,
  and `_source_lines` matches markdown-it's line count (it splits only on CR, LF and CRLF).
- **Merge account (briefly; Executor and Wire own it).** In #207's files, the `CLAUDE.md` mentions left are review
  reports, generated indexes, lessons and a provenance note in `sem_stimuli.md:4`, all history. I can't check which
  lines #207 added without git, so I didn't confirm the "two live citations" count.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT. 1 blocks (T6-1, case 1).
