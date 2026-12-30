# Delta 5, Wire integrity: e02e9850 (the delta-4 fold)

Export: `export_d5_wire`. Python: the agents-md venv. Every run printed `lint_guards.__file__` and
`lint_agent_docs.__file__` under the export first. The export is not a git repository, so I ran `git init` there
to let `lint_standards.py` list files (`git ls-files -co`). For `test_records.py`'s `--base HEAD` test I made a
throwaway unsigned commit. I removed `.git` afterwards. `AGENTS.md` and every mutated file were restored, checked
with `cmp` and `git diff --quiet`.

## Shipped path: the gate's lint on the real tree

`scripts/lint_standards.py` (prepush.sh:107 runs the same entry point) on the export's real `AGENTS.md` and
`docs/standards_guards.md`:
`lint_standards: PASS (0 finding(s)); rules enforced by a check: 28 (22 of them partly ...), held only by review
(backlog): 27`. The commit's claim is **true**. On my own count, `standards_rules` reads 55 rules with no untitled
one and no missing section. `guard_rows` reads 55 rows and no problems. An awk count of top-level `- **` bullets
in the two sections also gives 55.

Plants in the real `AGENTS.md` (under "### Fix root causes"), each run through the real `lint_standards.py`:
- `> ## Quoted`: PASS with the counts unchanged. The section no longer ends, so F1/D4-W1's blockquote case is
  fixed on the shipped path.
- `- **Listy.** x` + `  ## Nested`: one finding ("'Listy.' has no row"), no IndexError. The list-item case is
  fixed.
- `<!-- - **Secret.** do x -->`, a ``` fence and an indented code block: each gives one `raw_blocks` finding
  (line 78, 78, 80). F2 is refused on the shipped path.
- `- **No band-aids.** x <!-- Guard: B1 -->`: an inline-guard finding plus a second-title finding.

Through `stray_rules`/`raw_blocks`/`inline_guards` on the real file with a plant (`d5w_probe.py`):
- `> **Q.**`: stray. D4-W2's first case is fixed.
- `<!-- c --> **H.** ... Guard: B1`: refused as an HTML block. D4-W2's second case is subsumed by F2.
- A later bold paragraph in a rule: stray.
- `1.`, `*` and nested bold items: stray.
- `<details>` wrapping a rule: two raw-block findings.
- A comment interrupting a paragraph: refused.
- A multi-line comment holding `Guard:`: found on the right line.

## Narrow tests (export's code)

- `test_records.py` alone: 112 passed. It needs a HEAD for its `--base HEAD` test: with an unborn HEAD, 1 fails,
  which is my environment, not the branch.
- `test_records_branches.py` alone: 51 passed.
- `test_lint_agent_docs.py`: 65 passed.
- `test_lint_standards.py`: 237 passed, 1 skipped.

The X4-2 claim ("112 and 51") is **true**.

Mutations (`d5w_mut.sh`), each restored byte-identical:
- `".roorules-"` removed: 2 red (the claim says 2).
- `tok.level == 0` removed from `_sections`: 2 red (claim 2).
- The `raw_blocks` type test made `False`: 7 red (claim 7).

My `_records.py` mutation broke the tuple unpacking, so it proves nothing. I don't count it.

## Agent-docs path list against what it claims

Results from `_second_file`:
- Caught: `.roo/rules/a.md`, `.roo/rules-code/a.md`, `.roorules-code`, `sub/.roorules-code`,
  `.junie/guidelines.md`, `.junie/guidelines/x.md`, `.junie/rules/x.md`, `.junie/playbook.md`, `.junie/AGENTS.md`
  (by name), `.Roo/Rules/x.md` (case-folded).
- Allowed: `.roo/rulesbook.md`, `.roo/mcp.json`, `.junie/mcp/mcp.json`, `docs/x.roorules-a`.

This matches the module comment, the commit message and fold rows N6, A4-N4 and D4-W4. The tests at
`tests/test_lint_agent_docs.py:34-36,76-78` hold both sides. The real tree has no file the list matches.

I could not check Roo's or Junie's documentation, since I had no network. That the paths are as "each tool's own
documentation named them" is the author's claim, and I have not verified it.

## Findings

**D5-W1, SHOULD-FIX. `scripts/lint_guards.py::_shown` docstring: "each line break a newline, so a newline counts
the source lines a match sits below its block's first".**
- This commit rewrote the docstring and kept a sentence X4-4 showed to be false. markdown-it folds a code span's
  line break into a space. With `raw=False`, an image's alt text is dropped whole.
- Probe on the real file: `- **R.** x \`a\n  b\` c\n  Guard: B1` planted at line 78 is reported at line 79. The
  guard is on line 80.
- The finding fires, so this is not a gate defect. But the docstring now asserts the property the fold row
  (X4-4, "Not folded") says doesn't hold.
- Failure scenario: a later reader trusts the docstring and builds a line-exact check on `_shown`, such as a
  rewrite of `_pipe_lines`, which reads `_shown(...).split("\n")` for line numbers.
- **Blocking, case 1** (a false claim in a docstring).
- Fix (unverified, wording only): qualify the sentence, for example "...a newline counts the source lines, except
  a break inside a code span (or, unless ``raw``, an image), which markdown-it folds into a space (X4-4)".
- Alternative: the author defers X4-4 explicitly and still edits the sentence.

**D5-W2, NIT. `scripts/lint_guards.py::_is_stray`: a bold title in a table cell in a rule section is neither read
nor refused.**
- Probe: planting `| a | b |\n|---|---|\n| **T.** | c |` gives no finding, and the count stays at 55.
- It is a rule shape an agent reads, but no table exists in the rule sections, and none is plausible there.
- **Deferred.** Trigger: the first table added under "First principle" or "Engineering standards", or the next
  change to `_is_stray`/`raw_blocks`. Fix (unverified): refuse `table_open` in a rule section, as `raw_blocks`
  does.

**D5-W3, NIT. The commit message says a bold paragraph is "stray anywhere but as a rule's first".**
- The code (`_is_stray`) and fold row D4-W2 say "a top-level item's first". That includes a `*` or ordered item's
  first paragraph, which is not a rule.
- This case still gets a finding, because the list itself is stray, so behaviour is right and only the wording
  differs. A commit message isn't amended.
- **Deferred**: no fix. Trigger: none.

**D5-W4, NIT. `scripts/lint_agent_docs.py::OTHER_INSTRUCTION_DIRS`: `".junie/guidelines"` has no slash and no
`.md`, so `.junie/guidelines-old.txt` is refused.**
- It over-matches, which is fail-closed, and no file in this repository can plausibly hold that name.
- **Deferred.** Trigger: the next change to the name list (already B97's trigger).

**Note (not a finding).** B35's body still reads "at landing, 20 of the 27 checked rules were partly checked" while
the lint prints 22 of 28. That is a dated statement, and the file is outside this diff, so I make no finding.

## Fold-table statuses (Wire rows, `delta4_fold.md`)

| Id | Status | Read |
|---|---|---|
| F1, D4-W1, X4-1 | fixed (Wire) | `_sections` tests `tok.level == 0`. The shipped-path plants pass or give a finding with no crash, and the mutation turns 2 tests red |
| D4-W2, A4-N1, A4-N2 | fixed (Wire) | `> **Q.**` is stray. Comment-led lines are refused by `raw_blocks` |
| D4-W3 | fixed (Wire) | B98 reads "its block scan and its marker scan", in the record and the index |
| D4-W4 | fixed (Wire); Roo's documentation unverified offline | `.roorules-` is matched as a prefix, with tests; the mutation turns 2 red |
| D4-W5 | fixed (Wire) | Noted in e02e9850's message as stated. `STRAY` is the message string at `lint_guards.py:38` |
| F2 (Wire's read of the shipped path) | fixed (Wire) | The real tree has none; comment, fence, indented and `<details>` plants are each refused; the mutation turns 7 red |
| X4-2 (Wire's read) | fixed (Wire) | `lint_markers` is in `ORDER`; 112 and 51 pass alone |
| N6 / A4-N4 (Wire's read) | fixed (Wire) | The path probes above |
| N7 (Wire's read) | fixed (Wire) | B97, its index row, the guards row ("wholly ignored or a symlinked folder") and the module docstring all name the symlink hole. B97's in-repo-link account matches git's behaviour |
| X4-4 | Exec's row. Wire: the docstring is false (D5-W1) | — |

## Checked and clean

- The counts and no findings on the real tree.
- The index hash was regenerated: `lint_records`' generated check passes inside `lint_standards`.
- `lint_standards.py` and `check_guards`' signature are unchanged for their caller.
- `tests/test_lint_standards.py::test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`
  passes on the export.
- delta3_fold's status column matches what the readers set.
- Of the commit's mutation proofs, I re-ran three (roorules, nested headings, raw blocks), and each matched its
  stated red count.
- The full-gate numbers (11,482 passed, 100% coverage) are not checkable here.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT. Blocking: 1 (D5-W1, case 1).
