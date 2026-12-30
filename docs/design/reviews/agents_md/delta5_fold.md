# agents_md: delta 5 and its fold

Delta 5 reviewed e02e9850, the delta-4 fold (counted gate `prepush: PASS e02e9850938d` first), with the four readers,
each in its own export made without `spikes/specgen1b/`. It ran under the stop rule step 3b used (owner, 2026-12-29):
a finding blocks only when it is a false claim (1), a broken gate (2) or a defect in shipped behaviour (3); its reader
defers anything else to a named trigger. Totals: 0 BLOCKER, 5 SHOULD-FIX, 12 NIT. All four readers found the same
residue of F2, a rule hidden in an inline HTML comment. The statuses of delta 4's rows, as these readers set them, are
in `delta4_fold.md`. Ids are the reports' own: A5 (Architecture), T5 (Trust), X5 (Executor), D5-W (Wire).

The owner ruled twice on this round (2026-12-29, relayed by the coordinator): "agreed, refuse every comment" on
T5-1, then, when that fold set off three readers' triggers (T5-2, X5-4 and D5-W2, A5-NIT5) and the author named the
root cause (a denylist of block kinds, which every round had found one more kind past), "allowlist for agents-md".
A rule section now holds only headings, paragraphs, bullet lists and quotes (a top-level list marked '-'), and every non-blank line belongs to
a block the lint reads.

The author's brief had a defect the Executor found: its test command put `scripts/` on the path, which hides X4-2's
defect, so the Executor checked X4-2 under the repository's own `pythonpath` instead. The next brief uses that.

| Id | Lens, severity | Finding | Blocks? | Author: fold | Status |
|---|---|---|---|---|---|
| T5-1, X5-1, A5-NIT1 | Trust, Exec SHOULD-FIX; Arch NIT | An inline HTML comment, on one line or several, hides a rule every agent reads, with no finding; the delta-4 message says the tests no longer hold the old premise, but `test_a_rule_markdown_shows_is_read` still holds "an inline comment hides only itself" | Case 1 (the message) and case 3 (the owner's reading of F2) | The owner's rulings, so case 3: `unread_forms` (the allowlist, which replaces `raw_blocks`) refuses inline HTML, a comment too, on the line it opens on. The four tests that held the old premise hold the refusal; e02e9850's message overclaimed that conversion, and this fold's message says so | fixed (delta 6: Arch, Trust, Exec, Wire) |
| A5-SF1 | Arch, SHOULD-FIX | The A4-N3 row says each renderer's docstring says how it differs; `lint_markers._inline_text`'s didn't | Case 1 | `_inline_text`'s docstring names `_shown` and how it differs | fixed (delta 6: Arch, Wire) |
| A5-SF2 | Arch, SHOULD-FIX | `guard_rows`' docstring omits the struck-row and second-table refusals | Case 1 | Both named | fixed (delta 6: Arch, Wire) |
| D5-W1 | Wire, SHOULD-FIX | `_shown`'s docstring says a newline counts the source lines, which X4-4 shows false after a code span or an image | Case 1 | The docstring names the exception and X4-4 | open (delta 6, Wire: D6-W2, its image clause); fixed (Arch) |
| T5-2 | Trust, NIT | Alt text and link-reference definitions in a rule section aren't refused | Trigger fired (this fold changed `raw_blocks`); owner: the allowlist | An image is outside the inline allowlist; a link-reference definition makes no token, so its line belongs to no block and is refused | fixed (delta 6: Arch, Trust, Wire) |
| A5-NIT2, X5-2 | Arch, Exec NIT | A guard in a tag's attribute, a link title or a `[//]: #` comment isn't found | Deferred by Arch and Exec: the next change to `_shown` or `_guard_line`, B98's move, or either construct appearing | Not folded in `_guard_line`, but the allowlist now refuses each form (inline HTML, a link's title, a link-reference definition), so none can hold a guard unseen | fixed by refusal (delta 6: Arch, Trust, Exec, Wire; a link's destination is new, T6-4/X6-2) |
| A5-NIT3 | Arch, NIT | `_shown` holds two policies behind `raw`; AGENTS.md is parsed four times a run | Deferred by Arch: B98's move of `MARKDOWN` | Not folded | deferred (confirmed in delta 6: Arch, Exec) |
| A5-NIT4 | Arch, NIT | `OTHER_INSTRUCTION_DIRS` now holds file prefixes too | Deferred by Arch: the next change to that list | Not folded | deferred (confirmed in delta 6: Arch, Exec) |
| A5-NIT5 | Arch, NIT | `lint_guards`' module docstring doesn't name the raw-block or stray refusals | Trigger fired (this fold changed the refusals) | The module docstring names the allowlist (`unread_forms`) and `stray_rules` | fixed (delta 6: Trust, Wire); open (Arch: A6-1); its claim is T6-1 |
| X5-3 | Exec, NIT | Two mutants of `_is_stray` survive; neither weakens the gate | Deferred by Exec: the next change to `_is_stray` | Not folded | deferred again (delta 6, Exec: its trigger fired; new trigger, a nested non-'-' bullet list in a rule section or the next `_is_stray` change) |
| X5-4, D5-W2 | Exec, Wire NIT | A rule in a table cell in a rule section is neither counted nor stray (older than e02e9850) | Trigger fired (this fold changed `raw_blocks`); owner: the allowlist | A table is outside the block allowlist, refused once at its first line | fixed (delta 6: Arch, Trust, Exec, Wire) |
| D5-W3 | Wire, NIT | The message says "a rule's first", the code "a top-level item's first" | Deferred by Wire, no fix: the lint is right either way | Not folded | deferred (confirmed in delta 6: Exec, Wire) |
| D5-W4 | Wire, NIT | `.junie/guidelines` has no slash, so `.junie/guidelines-old.txt` is refused too | Deferred by Wire: the next change to the name list | Not folded | deferred (confirmed in delta 6: Exec, Wire) |
