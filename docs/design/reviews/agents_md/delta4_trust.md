# Delta 4, Trust boundary lens (phase1/agents-md, bfac448e..688d33ef)

Ran in my own copy, `<scratchpad>/export_d4_trust` (the d695f57e export), with the worktree's venv and
`PYTHONDONTWRITEBYTECODE=1`. Probes:

- `<scratchpad>/trust3/probe.py`, rerun unchanged.
- `<scratchpad>/trust4/probe.py`, new cases. It takes an optional scripts directory, so the same cases run against a
  fix.
- `<scratchpad>/trust4/fuzz.py` (Hypothesis plus seeded random) and `trust4/rfuzz.py` (random only).
- `<scratchpad>/trust4/mini.py`, a shrinker.
- `<scratchpad>/trust3/agent_probe.py` over the throwaway repo `<scratchpad>/trust3/r`.

Fixes were tried in `<scratchpad>/trust4/fixcopy` and `<scratchpad>/trust4/fullfix`.

Results on the real tree and the narrow tests:

- `check_guards` on the real tree returns no problems and `GuardCounts(checked=28, partly=22, review_only=27)`, the
  same as round 3. That is 55 rules, and `standards_rules` finds 55.
- `tests/test_lint_standards.py` and `tests/test_lint_agent_docs.py`: 278 passed, 1 skipped, 3 failed. All 3 failures
  call `git ls-files` and exit 128, because the export has no `.git` by construction. They are not findings.

## Round-3 probes, rerun

- **T3-1.** All six inputs now report `'S.' has no row`: the trailing comment, a `<!--` in a code span, a
  `` ```x``` `` line, a fence in a list item, a closer with an info string, and an info string holding a backtick.
  The setext and four-space cases behave as CommonMark does.
- **T3-3.** Every spelling is now refused: a zero-width space (raw and as `&#8203;`), `&shy;`, `<span>`, `<b></b>`, a
  code span, a link and `<!-- -->`. `&#x3A;`, `&colon;` and the no-break space are still caught. Only the Cyrillic
  `а` passes. The fold states that homoglyph limit, and I accept it.
- **T3-2.** `| R. | B1 <!-- n --> |` now stands as a row with no problems. `| R. | B1 | <!-- note -->` is refused as
  "not a row of two cells". GitHub would show it as a row and drop the third cell, so the refusal is stricter than
  the renderer, but it is loud and its message is now accurate.
- **T3-4.** The row inside the fence is hidden. The `| S. |` line after the fence is refused as a pipe line, which is
  right: with no header there, neither CommonMark nor GFM shows it as a table.
- **Agent probe.** The results are the same as round 3. `.claude/` ignored and `.cursor -> elsewhere` still pass. The
  rest are refused.

## Findings

### F1 SHOULD-FIX: `scripts/lint_guards.py::_sections`: a nested heading ends a rule section. A quoted one drops every later rule with no finding; one in a list item crashes the gate. Both are regressions from this fold.

`_sections` treats any `heading_open` with tag `h1` or `h2` as a section boundary, including a heading inside a
blockquote or a list item (`tok.level > 0`). Two things follow.

- **A quoted heading drops rules silently.** Input: the two-rule AGENTS.md from my probe, plus `> ## Aside`, a blank
  line, and `- **S.** A rule with no row.`, all inside "Engineering standards". `check_guards` returns
  `problems=[]` and unchanged counts. The section is still found, because it held rules before the quote, so no
  "missing" finding fires either. A reader sees S under "Engineering standards", since no top-level heading changed,
  and an agent reads it there too. The old line reader ended a section only at a line starting `## `, so this case
  is new. `> # Aside` behaves the same way.
- **A heading in a list item crashes the gate.** Input: `- #` (or `- # x`, or `- ## Aside`) in a rule section. The
  section is cut right after `list_item_open`, and `_rules` reads `section[i + 1]`, which raises `IndexError: list
  index out of range` out of `check_guards`. The seeded random fuzz found it (1 crash in 50,000; Hypothesis's 20,000
  found none), and `trust4/mini.py` shrank it to `'## Engineering standards\n- #'`. A crash is loud, so the gate goes
  red rather than green. Still, a lint at a trust boundary should report a finding, not raise.

**Fix, verified.** Only top-level headings delimit a section: add `and tok.level == 0` to the `heading_open` test in
`_sections`. In `trust4/fixcopy` and `trust4/fullfix`:

- the two quoted-heading probes report `'S.' has no row`;
- the three list-item cases report "a rule with no bold title has no row" and no longer crash;
- the real tree is unchanged (no problems, 28/22/27);
- the narrow tests are unchanged by this edit;
- `trust4/rfuzz.py` runs 50,000 seeded cases with 0 crashes, against 1 on the fold's code.

A test should pin both cases. A no-crash property test over `check_guards` would also fit the B9 rule. Hypothesis's
default strategy missed this case, so seed it with block-opening pieces as `fuzz.py` does.

### F2 SHOULD-FIX: `scripts/lint_guards.py::stray_rules`: a rule in a comment block or a fence reaches every agent but is never counted, and in one form GitHub shows it too

The fold rests on one premise: "a rule a fence or a comment hides is in none of them" (the `_sections` docstring), so
hidden text needs no finding. For AGENTS.md the readers that bind are the agents, and at least those that load the
file as text, as Codex does by concatenating it, read the raw bytes, comments and fences included. I could not check
each tool without network, so whether every tool reads comments is unverified. Probes, each inside "Engineering
standards", each with `problems=[]` and unchanged counts:

- `<!--` / `- **S.** Never push main.` / `-->`;
- a backtick fence holding `- **S.** A rule in a fence.`;
- `- **Q.** Rule.` followed by an indented `<!--` / `- **S.** Hidden.` / `-->`, a comment nested in a rule's own item;
- `<!-- x --> - **S.** Shown text after the comment.` This case matters even under the fold's own premise. CommonMark
  HTML block type 2 runs to the end of the line holding `-->`, so the text after the comment is part of the
  `html_block` and is passed through raw. The browser, on GitHub included, then shows "- **S.** Shown text after the
  comment." The `<!--` exemption in `stray_rules` (`not tok.content.lstrip().startswith("<!--")`) skips it, so a
  reader-visible rule is neither counted nor reported.

The failure scenario is the one this lint exists to stop. A session adds a rule as a commented-out draft, or inside
an example fence. Every agent follows it, and the gate never asks for its guard row. The real AGENTS.md rule
sections hold only `-` lists, paragraphs and `###` headings (token census: no `html_block`, `fence` or `code_block`),
so refusing these costs nothing today.

**Fix, verified.** In `stray_rules`, report every `html_block`, `fence` and `code_block` in a rule section, comments
included: `shown_html = tok.type in ("html_block", "fence", "code_block")`. In `trust4/fullfix` the four probes above
are refused, and the real tree gives no problems at 28/22/27. Three tests go red because they encode the opposite
premise, and would have to be rewritten as refusals:

- `test_a_rule_markdown_hides_is_not_a_rule`;
- `test_a_rule_markdown_shows_is_read[… fence …-12]`;
- `test_a_fence_closed_by_a_line_with_an_info_string_stays_open`.

The message "write a rule as a '- **Title.**' bullet" fits these cases poorly, and a message of their own would read
better (unverified wording). This reverses the "hidden is not a rule" direction that delta 2's executor finding set,
so the author or the owner should decide it explicitly rather than fold it silently. Link-reference definitions
(`[Guard: B1]: /x`) and footnote definitions emit no token at all. Catching them needs a line-coverage check of the
section's source lines against token maps. That part is unverified, and N1 covers it.

### N1 NIT: `scripts/lint_guards.py::_shown` / `_guard_line`: guards in text the parser drops still reach agents

These pass with no finding: `Rule text <!-- Guard: B1 -->` (the content of an `html_inline` comment),
`![Guard: B1](x.png)` (image alt text, which `_shown` ignores), `[^g]: Guard:B1` (a CommonMark link-reference
definition that GitHub renders as a visible footnote under GFM) and `[Guard: B1]: /x`. The harm is low, since the
rule still needs its table row and these are stale copies. The first one is the likeliest to happen by accident.
Fix, unverified: search the `html_inline` content and the image children too, and treat lines no token covers as
F2 does.

### N2 NIT: `scripts/lint_guards.py::_title`: a nested bold run truncates the title

`- **A **B.** C.** text` parses as one strong run holding a second. `_title` stops at the first `strong_close`, so
the title is `A B.`, while a reader sees `A B. C.` in bold. The probe passes against a row titled `A B.`. The
mismatch is visible in the table, so the harm is small. Fix, unverified: close at the `strong_close` whose nesting
matches the first `strong_open`.

### N3 NIT: `scripts/lint_guards.py::_title` / `guard_rows`: titles keep format characters and strikethrough

The inline-guard search drops Unicode `Cf` characters, but titles and cells keep them. With `R.` and `R\u200b.` as
two rules and two rows, `check_guards` returns no problems. A reader sees two rules and two rows, all titled "R.",
which defeats the "a second rule titled" check. Likewise `| ~~R.~~ | B1 |` counts as R's row, though a reader takes a
struck-through row as removed. Fix, unverified: drop `Cf` from titles and cells as `_guard_line` does, and refuse
`s_open` in either place.

### N4 NIT: `scripts/lint_guards.py::guard_rows`: the raw-line cell check can read the wrong line

`source = table.splitlines()` also splits on U+2028, U+0085, `\x0b`, `\x0c` and `\x1c` to `\x1e`. markdown-it splits
only on `\n`, after normalizing `\r\n` and `\r`. One such character above the table shifts every `source[line - 1]`.
Probe: `'<!--\u2028x\n| a | b -->\n'` followed by a table whose R row has a third cell. `guard_rows` returns both rows
and no problem, and the junk cell is never checked. On the plain table it is refused. Since the guard now comes from
the parser's cells, a silent third cell is inert, so the only real effect is misreported line numbers. Fix,
unverified: index lines split on `\n` after the same normalization markdown-it applies.

### N5 NIT: `scripts/lint_guards.py::_table_rows`: every table in the file counts

A row in a second table (header `| X | Y |`), or in a table inside a `<details>` block that GitHub shows collapsed,
counts as a guard row with no finding. A reader can expand the block, so this is inflation, not a hole. Fix,
unverified: read only the first table, or refuse a second.

### N6 NIT: `scripts/lint_agent_docs.py::OTHER_INSTRUCTION_DIRS`: `.roo/rules` and `.junie/` reach past instructions

The prefixes are matched with `startswith` or `"/" + d in path`. Probes on `_second_file`:

- refused, though Roo reads only `.roo/rules/` and `.roo/rules-<mode>/`: `.roo/rulesbook.md` and `.roo/rules.json`;
- refused: `.junie/mcp/mcp.json`, a config file and not instructions (in my knowledge Junie's instructions are
  `.junie/guidelines.md`; unverified here);
- not refused, as expected: `.kiro/steering` as a file and `.kiro/steeringx.md`.

There are no false positives on the tree itself. I ran `_second_file` over the 4,980 names in the export, excluding
the sealed folders, and none was refused. The overreach fails loud, so it is a NIT. Fix, unverified: list
`.roo/rules/` and match `.roo/rules-` as its own prefix, and name Junie's file or folder exactly.

Out of scope, for the list's owner: Claude Code's `.claude/skills/*/SKILL.md` (the name and description load into
every session) and `.claude/agents/` are Claude-only instruction channels. The comment says the list is never
complete, so this is a note, not a finding.

### N7 NIT: B97, the guards row and the module docstring describe the symlink hole unevenly

B97 now names the symlink case, and the agent probe confirms it: `.cursor -> elsewhere` with `elsewhere/rules/a.mdc`
tracked still passes. Its `lands_with` now names both events. It is accurate in substance, with three small points:

- "passes the same way" is loose. When the target is inside the repository, git does name its file
  (`elsewhere/rules/a.mdc`); it passes because its real path is not a tool folder. Only a target outside the
  repository is never named. A symlink placed inside a real tool folder, `.cursor/rules -> ../docs`, is the same
  hole.
- `docs/standards_guards.md` ("B97 (a file inside a wholly ignored folder)") and the `lint_agent_docs` module
  docstring still name only the ignored case.
- B97's new sentence runs past the 120-column wrap.

## Fold statuses (rows in the Trust lens, read from the tree)

| Id | Status | From the tree |
|---|---|---|
| T3-1, A3-SF1, D3-W2, X1 | **fixed** for every named probe | All six of my round-3 inputs and the blockquote form are reported. F1 and F2 are new holes through other mechanisms, not reopenings of these. |
| A3-SF2, A2-4 | **fixed** (lint_guards); **deferred** (lint_contracts) | `_shown_lines`, `FENCE`, `ROW`, `STRAY` (as a pattern) and `_plain` are gone from `lint_guards`. B98 holds `lint_contracts`, whose trigger is its next block or marker scan change. I accept the deferral, though my round-3 trigger also had "the next finding against it". |
| T3-2, D3-W4, X | **fixed** | A comment in a cell leaves the row standing, with no problems. A comment after the last pipe is a refused third cell, with an accurate message. |
| T3-3, X3 | **fixed** | Every listed spelling is refused. The homoglyph limit is stated. N1 (comment content, alt text, definitions) is new. |
| T3-4, D3-W3 | **fixed** | Rows come from table tokens, and a fenced row is hidden. N4 (line indexing) is new and inert. |
| T3-5 | **deferred** | Reason: the same walk as B97. Trigger: B97's `lands_with`, which is now an event. Its wording points are N7. |
| T3-6 | **fixed** | Antigravity's `.agents/rules/` and the other tools' folders are listed and tested. The overreach is N6. |

Counts: 0 BLOCKER, 2 SHOULD-FIX (F1, F2), 7 NIT (N1 to N7).
