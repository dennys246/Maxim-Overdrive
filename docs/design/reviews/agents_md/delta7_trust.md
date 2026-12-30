# agents_md delta 7: Trust boundary

Scope: the delta-6 fold (7714dd95) code change to `scripts/lint_guards.py::_is_stray` and its test case in
`tests/test_lint_standards.py::test_a_rule_the_lint_would_not_read_is_refused`, read in export `export_d7_trust`.
I confirmed the import with `lint_guards.__file__`, which was the export's `scripts/lint_guards.py`.

## T6-1 status: fixed (read from the tree)

`_is_stray` now returns `_title(section[i + 1]) is not None` for `heading_open`. This is the fix delta 6 verified.
The module and function docstrings now name "a heading opening in bold", so the claim and the code agree.

## Findings

### T7-1 NIT, deferred: `scripts/lint_guards.py::_sections`. A bold level-1 or level-2 heading ends the rule section, and the rules after it go uncounted
**Scenario.** Under `## Engineering standards`, the text `## **S.** h2` followed by `- **T.** z` gives empty
`stray_rules` and `unread_forms`, and `standards_rules` returns only `R.`, so `T.` is never counted. A setext
heading (`**S.**` underlined with `---`) behaves the same way.
**Why it doesn't block.** This predates the diff. The docstring's claim covers blocks *in* a rule section, and a
level-1 or level-2 heading is a section boundary, not a block in the section, so the claim is not false. AGENTS.md is
also unlikely to hold this: inside its rule sections, its subsection headings are all plain `###` group titles
(`Fix root causes`, `Testing`, `Review before push`, `Game engineering`, `Code`, `Working`).
**Trigger.** AGENTS.md gains a level-1 or level-2 heading between or inside the rule sections, or `_sections` changes
how it ends a section.

## Checked and clean

- **The fix does what T6-1 asked.** These now give the STRAY finding: `### **S.** A rule.`, `#### **S.**`,
  `### **S.**` with no text after it, `### __S.__` (underscore bold), `> ### **S.**` (a heading in a quote) and
  `### **S.**` inside a rule's list item (indented under `- **R2.**`). Refusing the heading in a list item matches how
  nested bold paragraphs are already treated.
- **It refuses nothing AGENTS.md plausibly holds.** No finding for `### Plain heading`, `### Plain then **bold**`,
  `### *em* first` or ``### `code` **b**``. The section headings themselves never reach `_is_stray`, because
  `_sections` consumes level-0 h1 and h2 headings as boundaries. On the real AGENTS.md, `stray_rules` and
  `unread_forms` are both `[]`, with 55 rules and no missing section.
- **No crash.** Empty and malformed headings give no finding and raise nothing: `###`, `### `, `###  **`, `### **`
  and `### ****`. `_title` sees no children, or a text first child, and returns None. A `heading_open` is always
  followed by its `inline` token, so `section[i + 1]` cannot go out of range.
- **The test can fail.**
  - Mutation 1 deleted the two new lines. `test_a_rule_the_lint_would_not_read_is_refused[### **S.** A rule.]` went
    red, and the other 14 selected cases stayed green.
  - Mutation 2 replaced the condition with `return True`. Three tests went red:
    `test_what_the_lint_reads_passes_the_allowlist[### A subheading...]`,
    `test_a_rule_markdown_shows_is_read[> ## A heading in a quote...]` and
    `test_a_heading_inside_a_list_item_ends_no_section_and_crashes_nothing`. So over-refusal is guarded too.
  - After each mutation I restored the file from a copy, and `cmp` reported it byte-identical. A final `cmp` was
    identical too.
- **Module run.** `tests/test_lint_standards.py` gave 252 passed, 1 skipped and 2 failed. The 2 failures are the
  tests that need git (`test_the_repository_documents_need_no_marker_exemption` and
  `test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`), which raise `CalledProcessError` in
  this export that is not a git repository. With them deselected, the module passes. I ran it with
  `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` and no PYTHONPATH.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 1 (T7-1, deferred). None block.
