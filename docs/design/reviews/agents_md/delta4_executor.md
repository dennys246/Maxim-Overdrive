# Delta 4 (on 688d33ef): Executor

Totals: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.

## How I ran it

- I copied `export_d4` to `scratchpad/export_d4_exec` and ran `git init` with one commit there. I used the agents-md
  venv with `PYTHONDONTWRITEBYTECODE=1` and no `-n`. I changed nothing in the worktree. Each experiment in the copy was
  restored byte-identical afterwards, and `git status` was clean at the end.
- I ran `lint_standards` on the real tree. It printed `PASS (0 finding(s))` with 28 checked (22 partly) and 27
  review-only, so **the commit's counts hold.**
- `tests/test_lint_standards.py` gave 221 passed, 1 skipped.
- Running `tests/test_records.py` and `tests/test_lint_agent_docs.py` together gave 171 passed and 1 failed (X4-2).
- `ruff check` and `ruff format --check` are clean on the six changed Python files. My mypy run reports only
  `import-untyped` on `simcore`, which comes from the export: the venv's editable install points at the worktree.
  That is not a finding.
- Probes: `scratchpad/d4exec/probe*.py`, about 60 Markdown cases run through `check_guards`.
- Fuzz: `scratchpad/d4exec/fuzz.py`, 20,000 random documents built from 55 hostile fragments.
- Mutations: `scratchpad/d4exec/mutate.py`, 16 mutants (6 from the commit's list, 10 of my own), each run against
  all of `test_lint_standards.py`. The file came back byte-identical (`restored byte-identical`).
- One caution about my own run: probes 3 to 5 first ran while the mutation run had the file mutated. I reran all
  three on the clean file, and every result below comes from the clean file.

## Findings

### X4-1. SHOULD-FIX: an h1 or h2 inside a list item or blockquote ends the rule section. Later rules drop out silently, and `- ## x` crashes the lint

**Where:** `scripts/lint_guards.py::_sections`, plus `::_rules` for the crash.

`_sections` treats every `heading_open` tagged h1 or h2 as a section boundary, at any nesting level.

**Silent drop.** The text was `HONESTY + "## Engineering standards\n\n- **B.** y\n- **C.** z\n\n  ## Note\n\n- **D.** w\n"`,
where D has no row in the guards table:

- The lint gives `rules=[A, B, C]` and no finding for D.
- D sits in the same `<ul>` as B and C on the rendered page.
- The same thing happens with `> ## Note` as a top-level blockquote before D.

The table side catches D only if D already has a row ("matches no rule"). A new rule with no row escapes. That is
the case the fold set out to close: "no rule drops out of the count without a finding".

**Crash.** `- **B.** y\n- ## **C.** z` (also `- # x`) cuts the section off right after a `list_item_open`. Then
`_rules` reads `section[i + 1]` and raises `IndexError` (`lint_guards.py:98`). The fuzz hit this 436 times in
20,000 documents. It is the only crash class it found: no `StopIteration` from either `next(...)`, and no failure of
`_line`'s assert.

**Fix (verified):**

```python
if tok.type == "heading_open" and tok.tag in ("h1", "h2") and tok.level == 0:
```

With it:

- The fuzz ran 20,000 documents under a new seed and found 0 crashes.
- D is counted and gets its "no row" finding.
- `- ## **C.**` becomes a "no bold title" finding.
- `test_lint_standards.py` still gives 221 passed. No test pins this behaviour, so add the two probes above as cases.

### X4-2. SHOULD-FIX: `test_records.py` and `test_records_branches.py` fail when run alone, because `lint_guards` now imports `lint_markers`

**Where:** `tests/_records.py::_load` / `M`, and `scripts/lint_guards.py` line 23 (the new import).

`tests/_records.py` loads scripts by file path, without `scripts/` on `sys.path`. It preloads only the modules in
`ORDER`. That is why `lint_agent_docs` is first, with the comment "so a test that loads lint_guards alone works".
`lint_markers` is not in `ORDER`.

- `pytest tests/test_records.py` gives 1 failed:
  `test_lint_guards_reads_backlog_ids_from_the_tracked_records`, `ModuleNotFoundError: No module named 'lint_markers'`.
- With `-n 2` it fails the same way.
- `pytest tests/test_records_branches.py` fails
  `test_two_branches_adding_backlog_rows_conflict_in_its_table_and_the_duplicate_is_caught` for the same reason.

The full gate passes only because another collected module puts `scripts/` on the path first. The result depends on
which modules are collected and in what order. AGENTS.md says "run the module you touched first", and that is now red
for these two modules. At bfac448e `lint_guards` didn't import `lint_markers`, so this is a regression from this fold.

**Fix (verified):** add `_load("lint_markers")` before the `M = {...}` line in `tests/_records.py`. Adding it to
`ORDER` instead breaks the 12-name unpacking. With the line added, `tests/test_records.py` alone gives 112 passed.

### X4-3. NIT: two of my mutants survive the whole module

These mutants of `lint_guards.py` leave `test_lint_standards.py` at 221 passed:

| Mutation | What breaks unseen |
|---|---|
| `_title` drops `.strip()` | `- **B. <!-- c -->** y` gives the title `'B. '`, which matches no row. A loud false finding, not a silent pass. On the clean code the probe matches `B.` correctly. |
| h1 no longer ends a section (`tok.tag == "h2"` only) | A rule under a later `# Appendix` would be counted as a standards rule. That is over-strict and loud. Today's AGENTS.md has no h1 after its rule sections. |

**Fix (unverified):** one case each. Neither surviving mutant can hide a rule.

### X4-4. NIT: an inline guard after a code span or image that spans lines is reported one line early

**Where:** `scripts/lint_guards.py::_shown` / `::_guard_line`.

- `- **S.** \`a\n  b\` c\n  Guard: B1` is reported at `AGENTS.md:9`. The guard is on line 10.
- `![a\n  b](x)` behaves the same way.

markdown-it turns a code span's newline into a space, and `_shown` drops `image` tokens, so the newline count comes
up short. The docstring's claim, "a newline counts the source lines", is therefore not quite true. The finding still
fires. Only its line number is off.

Every other line I checked is right:

- CRLF input;
- lazy continuation lines;
- a multi-line comment;
- hard breaks;
- a guard split across lines;
- nested items;
- table cells in the rule section (their inline tokens carry `map`, so the assert holds);
- fences in list items (S1 at line 10, S2 at line 12).

**Fix (unverified):** count newlines in the source slice, or say in the docstring that the line can be early after a
multi-line span.

### X4-5. NIT: the raw-line cell check misfires on a table nested in a blockquote

**Where:** `scripts/lint_guards.py::guard_rows`.

`> | Rule | Guard |…` produces three "not a row of two cells" findings for valid rows. The `>` stays on the raw line,
so the pipe split counts three cells. This is loud and has no practical risk, because the real table is top-level.
Record it only.

## Questions from the brief, answered

- **Setext headings:** read correctly. A setext `Engineering standards` opens its section, and a setext h2 ends one.
- **h3 vs h2:** an h3 stays inside the section, as the real file needs. An h2 or h1 ends it, but at any nesting level
  (X4-1).
- **Heading inside a list:** crash or silent drop (X4-1).
- **Loose vs tight lists:** loose lists are read the same as tight ones.
- **First block not a paragraph** (code, blockquote, heading, or an empty item): "a rule with no bold title". Loud.
- **HTML:**
  - A comment block hides its rule (correct).
  - A shown `<div>` or `<p>` is stray (correct).
  - `- <!-- x --> **C.**` gives "no bold title", although a reader sees C bold first. Loud, so acceptable.
- **CRLF and tabs:**
  - CRLF line numbers are right.
  - `-\t**C.**` is a rule.
  - `\t- **C.**` is stray.
- **Double counting:** none found. Two `## Engineering standards` sections merge, and each rule is counted once.

## The commit's mutation claims

I re-ran 6 of the 15 claimed mutants. Each was red with exactly the claimed count:

| Mutant | Tests red |
|---|---|
| Code spans shown without backticks | 9 |
| Format characters kept | 3 |
| Any bullet mark a rule | 2 |
| Inline comment keeps no line count | 1 |
| Third cell not read raw | 2 |
| Header rows counted | 58 |

My own mutants that went red:

| Mutant | Tests red |
|---|---|
| Nested items counted as rules | 3 |
| Guard line offset dropped | 1 |
| Pipe lines ignored | 2 |
| HTML comment blocks counted as stray | 1 |
| Duplicate-title check off | 1 |
| Empty-text filter in `_title` off | 47 |
| `html_inline` shown as text | 5 |
| Nested bold not stray | 3 |

Survivors are listed under X4-3. I did not re-run the `lint_records` log-named-twice mutant. Its test,
`test_an_owner_section_naming_its_log_twice_is_refused`, asserts both the refusal and its absence for a single entry,
and it passes.

The other claims check out:

- On the real tree there are 55 rules (28 + 27), as claimed.
- All five of my delta-3 X1 probes (S1 to S5) now give findings.
- The `` `<!--` `` code-span case gives findings for both rules.

## Fold statuses (rows in my lens, read from the tree)

| Row | Status | Basis |
|---|---|---|
| T3-1, A3-SF1, D3-W2, X1 | **fixed** | S1, S2 and S3 each get "no row"; S4 is stray; S5 gets the inline-guard finding; the code-span `<!--` case is read; there is a test per probe. The new hole X4-1 is a separate finding, not this row. |
| A3-SF2, A2-4 | **fixed** (lint_guards) / **deferred** (lint_contracts) | `_shown_lines`, `FENCE`, `ROW`, `STRAY` and `_plain` are gone from the tree. B98 holds lint_contracts: its reason is that the move changes how every design doc is read, and its trigger is "the next change to lint_contracts.py's block or marker scan". |
| T3-2, D3-W4, X (correction) | **fixed** | `\| B. \| B1 <!-- n --> \|` stands as a row with guard `B1`. `test_a_row_is_read_as_markdown_shows_it` pins it. |
| T3-3, X3 | **fixed** | `` Guard`:` B1 `` and `<b>Guard</b>: B1` are refused, and both are parametrised cases. The X3 over-strict cases are gone: the 4-space fence in an item is read, and `a \| b` is two cells. |
| X2 | **fixed** | The old reader is gone. 14 of 16 mutants of the new reader are red; the 2 survivors are X4-3. |
| X (gate) | **open** | No `prepush: PASS` for the handed-over SHA is in the tree or the message. The message says the counted gate runs on the merge (d695f57e). The pre-slot run was `ALLOW_DIRTY=1`, so it doesn't count. |

D3-W1 and A3-N1 are not in my lens. Still, I confirmed that `test_an_owner_section_naming_its_log_twice_is_refused`
passes, and that O292 now has one entry.
