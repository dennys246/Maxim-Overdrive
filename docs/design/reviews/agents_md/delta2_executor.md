# Delta 2 (on c8da66a1, 246c8c96, 52ca9522): Executor

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

# Delta 2, Executor lens (c8da66a1, 246c8c96, 52ca9522)

Runs: export copied to `scratchpad/d2x` with a fresh `git init` (the export has no `.git`, so every test that calls
`tracked_names` fails there with `CalledProcessError 128`: an export artefact, not a defect), mutations in a second
copy `scratchpad/d2m`. Every import checked to come from the copy (`lint_guards.__file__`). Each mutation applied
alone and restored from its backup.

## Findings

**N1, NIT, `scripts/lint_guards.py::_shown_lines`.** Only a backtick fence at column 0 hides rows. A `~~~` fence and
an indented backtick fence (one to three spaces) are code blocks in Markdown, but the lint still reads the rows inside
them. Scenario: `~~~\n| R. | B1 |\n~~~` in `docs/standards_guards.md` gives `{'R.': (4, 'B1')}` with no finding
(probe `scratchpad/probe_d2.py`). The rule counts as guarded while the rendered table shows no row, which is the
D-E5 defect for those fence forms. Fix (unverified): open and close a fence on
`re.match(r"^ {0,3}(`{3,}|~{3,})", line)`, matching the closing run to the opening one.

**N2, NIT, `scripts/lint_guards.py::stray_rules` / `standards_bullets`.** Three rule shapes still slip through without
a finding:
- `1. **S.** A rule.` (an ordered list) and `-\t**S.** A rule.` (a tab after the dash): `stray_rules` returns `[]`
  for both, and `standards_bullets` doesn't read them.
- A lazy-continuation line at column 0, such as `Guard: B1` directly after a rule bullet. Markdown renders it as part
  of the rule, but it is neither joined (it doesn't start with two spaces) nor flagged, so the inline-guard refusal
  misses it. `check_guards` returns `([], ...)` (probe `scratchpad/probe3.py`).
- `standards_bullets` reads a rule inside an HTML comment, `<!--\n- **Hidden.** ...\n-->`, and counts it as checked
  (`GuardCounts(checked=3)` with one invisible rule).

D-E6's claim, "refuses the other bullet forms", is true only for the forms the finding listed. Fix (unverified): run
the rule scan through the same shown-lines filter, and widen `STRAY` to `^(?:\d+[.)]\s|-\t|[*+]\s|\s+[-*+]\s+\*\*|\t)`.
For lazy continuations, either join a non-blank, non-bullet line at column 0 to the current bullet or refuse it.

**N3, NIT, `AGENTS.md`:276.** The fold that claims "Rewrapped" (D-E7) adds a new 147-character line: "finds one reads
it instead of `AGENTS.md`, or beside it. Claude Code reads ...". The file's other over-120 lines (42, 185, 263) are
older; they are in `CLAUDE.md` at 05556530 too. Fix: rewrap that paragraph.

**N4, NIT, `tests/test_lint_standards.py::test_rows_markdown_hides_are_not_rows`.** The case `"<!-- | R. | B1 | -->\n"`
can't fail. The line doesn't start with `|`, so it is skipped with or without `_shown_lines`. When I replaced
`_shown_lines` with plain `enumerate`, three of the four cases went red and this one stayed green. Fix: drop the case,
or make it `| R. | B1 | <!-- -->` together with a decision on N5.

**N5, NIT, `_shown_lines`.** A real row that carries an inline comment, `| R. | B1 <!-- n --> |`, is dropped whole
(`({}, [])`). It fails loudly (the rule is reported as having no row), but the finding says "no row" while the row is
plainly visible. This is noted rather than proposed: it is only a confusing message.

## Mutation proofs (each red, each restored)

| Mutation | Result |
|---|---|
| ceiling `>` → `>=` | `test_the_ceiling_is_exact` 1 red |
| ceiling `> MAX_BYTES + 1` | 1 red |
| duplicate-title check off | 1 red |
| `INLINE_GUARD` → `"Guard:" in text` | 4 red |
| `stray_rules` unwired | 4 red |
| `STRAY` narrowed to `[*+]\s` | 2 red (indent, tab) |
| `_shown_lines` → `enumerate` | 3 red (N4) |
| malformed-row finding off | 1 red |
| `ROW` back to the old regex | 1 red |
| `lint_standards.main`: `ignored=True` dropped | 2 red |
| `tracked_names`: the `-oi` list off | 2 red |
| `.claude/rules/` dropped | 1 red |
| `.clinerules/` dropped | 1 red |
| `tests/_records.py` without `lint_agent_docs` | `test_records` and `test_records_branches` red **only with `PYTHONPATH=src`** (the pytest config's `pythonpath`); with the brief's `PYTHONPATH=src:scripts` both pass, so that recipe masks D-N1. With the fold in place both pass alone (111 and 51) |

At head in `d2x`: `test_lint_agent_docs` (50), `test_lint_standards` (188, 1 skip) and `test_records` pass, with both
PYTHONPATH settings, and so does `test_tissue` (22). `lint_standards`: PASS, 28 checked (21 partly), 27 review-only,
which matches D-A3 and the commit. I could not run `lint_records` there (no `origin/main` in the copy).

## Statuses (Executor)

| Row | Status | Read |
|---|---|---|
| D-E1 | fixed (Exec) | O292 now lists the changes. Comparing `CLAUDE.md`@05556530 with `AGENTS.md`@52ca9522 bullet by bullet (guards stripped): no rule changed, and the three new rules are O292's two plus the CI-rerun rule. Every old `Guard:` appears word for word in `standards_guards.md`. c8da66a1's message opens with the correction |
| D-E2, D-W1, D-A4 | fixed (Exec) | A3, A4 and A6 author cells corrected; the deletion-proof paragraph is qualified "before `moves` was removed" |
| D-E3 | fixed (Exec) | both off-by-one mutations red |
| D-E4, D-T3, D-W3 | fixed (Exec) | refusal present; mutation red |
| D-E5, D-T4 | open (Exec), narrowed | malformed rows, spacing and the third cell are tested and proved; the claim "hidden rows are skipped" fails for `~~~` and indented fences (N1) |
| D-E6, D-T5 | fixed (Exec) for the listed forms | `*`, `+`, indented, tab-indented and the five inline spellings are refused (mutations red); the residual forms are the new N2 |
| D-E7 | open (Exec) | the rewrap introduced a 147-character line (N3); the wording rejection is accepted |
| D-E8, D-T1, D-A7 | fixed (Exec) | wiring and implementation both proved; tests cover `.gitignore` and `info/exclude`; `git ls-files -oi --directory` on the worktree lists no instructions-shaped ignored name, so the gate isn't newly red there |
| D-T2 | fixed (Exec) | two of the three new folders mutated red; the test parametrises all three |
| D-N1 | fixed (Exec) | see the last mutation row; proved only under the pytest config's path |
| M-N1 | rejected, agreed (Exec) | `bodies.md` line 294, under `### 8.2` (line 273), reads "a cross-grid test when it reads or writes cells"; the restored quote matches it |

## Clean

- The merge's remerge diff: only regenerated index headers and union keeps (O292 and B95/B96 rows); no conflict
  markers left.
- The eleven other `CLAUDE.md` → `AGENTS.md` citations each name a rule that exists in `AGENTS.md`; `git grep` finds
  no `CLAUDE.md` left in those five live paths.
- 52ca9522 is text-only: the docstring and one fold-table row.
- `check_sealed_ignore` is cited by the sealed rule's row and still runs from `main`.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 5 NIT.
