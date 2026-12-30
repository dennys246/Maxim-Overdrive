# Delta 3 (on bfac448e): Executor

## Correction first

The fold table's E2-5 claim is false. It says a row with a trailing comment "is now 'not a row of two cells'". At
bfac448e, `guard_rows` still drops both `| R. | B1 <!-- n --> |` and `| R. | B1 | <!-- n -->` without a word: each
returns `({}, [])`. `_shown_lines` throws away any line that contains `<!--` before `ROW` ever sees it. E2-5 stays
open (see X1).

## How I ran it

- Copied `export_d3` to `scratchpad/export_d3_exec` and ran `git init` with one commit, so the tests that call git can
  run. Used the agents-md venv with `PYTHONDONTWRITEBYTECODE=1`, without `-n`.
- Touched modules: `test_lint_standards.py`, `test_lint_agent_docs.py` and `test_isolation.py` gave 321 passed, 1
  skipped, 1 failed. The failure is `test_isolation.py::test_the_allowlist_names_only_sites_that_exist`, which hits
  `FileNotFoundError` on `spikes/specgen1b/scorer.py`. That file is in the sealed set, which the export leaves out, so
  the failure comes from the export, not the code.
- Real files at bfac448e:
  - `check_guards` returns `[]` with `GuardCounts(checked=28, partly=22, review_only=27)`, which matches the commit
    message.
  - `check_agent_docs` with `repository_names(ignored=True)` returns `[]`.
  - markdown-it (`commonmark` + `table`, the same parser `lint_markers.MARKDOWN` uses) finds 55 top-level list items in
    the two rule sections, and 28 + 27 = 55. So today's `AGENTS.md` is read correctly.
- Mutations: `scratchpad/d3exec/mutate.py` makes 20 mutations, one at a time, and restores the file byte-identical
  afterwards (`restored True`).
- Probes: `scratchpad/d3exec/probe.py` runs `check_guards` on Markdown edge cases, and `scratchpad/d3exec/mdit.py`
  shows what CommonMark renders for each case.

## Findings

### X1. SHOULD-FIX: a rule that Markdown shows can still drop out of the count with no finding

**Where:** `scripts/lint_guards.py::_shown_lines` (and `::stray_rules`).

The fold says `_shown_lines` "opens a fence as CommonMark does". For opening a fence, that holds. For closing a fence,
for containers and for HTML comments, it does not.

Each case below follows `HONESTY + "## Engineering standards\n\n- **R.** x\n"`. In each one, S is a new rule with no
row in the guards table. `check_guards` returns `([], review_only=2)`: no finding, and S is not counted. markdown-it
renders S as visible text in all five (`mdit.py`).

1. **S1: a fence left open in a list item.** Text: `"  ```\n  code\n- **S.** shown rule\n"`. CommonMark closes the
   fence when its list item ends, but the lint keeps it open and hides every later line. One missing closing fence
   inside a rule silently drops every rule after it.
2. **S2: a closing line that carries an info string.** Text: `"```\ncode\n```py\n```\n- **S.** ..."`. CommonMark
   never closes a fence with a line that has an info string. The lint closes on the `` ```py `` line, then opens a new
   fence on the final `` ``` ``, so S is hidden.
3. **S3: a rule line with a trailing comment.** Text: `"- **S.** shown rule <!-- note -->"`. Every line containing
   `<!--` is dropped whole. This is the most likely accident of the five.
4. **S4: a rule inside a blockquote.** Text: `"> - **S.** shown rule"`. `STRAY` has no `>` form.
5. **S5: an inline guard on a continuation line with a comment.** Text: `"  Guard: B1 <!-- x -->"`. The inline-guard
   refusal never sees the line.

Two related behaviours:

- **A code span holding `<!--`.** `` - **Q.** quote `<!--` in code `` hides every later line until a `-->`. In the real
  repository this is loud, because every hidden rule's row is then reported as matching no rule. But a new rule written
  after such a line would slip.
- **E2-5 is the same root cause.** A row with a trailing comment is dropped whole.

**Why SHOULD-FIX, not NIT:** each case breaks exactly what the lint exists to hold. `stray_rules`' docstring promises
"no rule drops out of the count without a finding". The real file is correct today (55 = 55), so it isn't a BLOCKER.

**Root cause:** this is a line-by-line approximation of CommonMark, and this is its third round:

- delta 1 added it;
- delta 2 extended it (my own N1 and N2 asked for the extension, so part of this is mine);
- delta 3 still finds five more holes.

**Fix (unverified as code):** a parser already exists in the repository and is locked. `lint_markers` parses with
markdown-it for this very reason: its docstring says "rather than by a hand-written approximation". Read the rule
sections from markdown-it's tokens:

- top-level `list_item_open` items under the two `h2`s;
- `inline` content for the title and inline guard, with `html_inline` and `code_inline` children dropped;
- table `tr` rows for `guard_rows`, with a cell count past two refused;
- any `blockquote` or ordered list in a rule section as stray.

I verified only that markdown-it classifies all five cases correctly and counts 55 items on the real file. I have not
verified a rewrite of `lint_guards`.

### X2. NIT: five fence and plain-text paths can break while every test stays green

**Where:** `tests/test_lint_standards.py`. These mutants survived the whole module:

| Mutation | What breaks unseen |
|---|---|
| `FENCE` to `^\s*(...)` (any indent) | Your example. The code is right: a fence needs 0 to 3 spaces of indent, so a top-level line opened with 4 or more spaces is not a fence. But no test pins this, so a `\s*` regression would hide everything after an indented code block. |
| Fence close ignores the mark character | `` ``` `` … `~~~` … would close the fence early. |
| Fence opening no longer checks comment state | A fence line inside a comment would toggle the fence. |
| `_plain` keeps `_` | `__Guard__: B1` would pass. |
| `stray_rules` reads raw lines | No test has a stray-shaped line (`* **S.**`) inside a fence or comment. |

The commit's own mutation list does not claim these paths, so no claim is false. **Fix (unverified):** one
parametrised case each. All five go away if X1's parser rewrite lands.

### X3. NIT: some cases fail loudly when they shouldn't, and two inline guards still slip through

**Over-strict, but always loud:**

- A fence indented 4 spaces inside a list item *is* a fence in CommonMark, because the indent counts from the item's
  content column. The lint reads its content, so `    - **S.**` inside it raises a STRAY finding (probe S8).
- `| R. | a \| b |` has two cells on GitHub. `ROW` refuses it as "not a row of two cells".

**Still passes:** `` Guard`:` B1 `` and `<b>Guard</b>: B1`. Both are cosmetic, because the table stays the guard of
record.

All of these go away with X1's fix.

## Mutation proofs (each restored byte-identical)

| Mutation | Result |
|---|---|
| `ROW` back to `(.+?)` | 1 red (third cell) |
| `FENCE` backticks only | 2 red |
| `FENCE` with no indent | 1 red |
| Close ignores length | 1 red |
| `STRAY` drops numbered / dash-tab / bare bold | 1 red each |
| `_plain` identity | 3 red |
| `_plain` without `unescape` / `\` / `*` | 1 red each |
| Inline guard checked on bullets only | 1 red (lazy continuation) |
| `standards_bullets` reads raw lines | 1 red (hidden rules) |
| `guard_rows` reads raw lines | 6 red |
| Comment handling off | 3 red |
| `FENCE` any indent; close ignores mark; fence ignores comment; `_plain` keeps `_`; stray reads raw | 0 red (X2) |

Every mutation the commit message lists reproduces red with the count it gives:

- ROW: 1
- tilde: 2
- indent: 1
- length: 1
- numbered, dash-tab, bold: 1 each
- `_plain`: 3
- bullets only: 1
- hidden rules read: 1

Other checks on the commit message's claims:

- **Counts:** 28 checked, 22 partly, 27 review-only. Reproduced.
- **Rename:** no `tracked_names` is left outside the review reports, and `ALLOWED_SPAWNS` names `repository_names`.
- **Rewrap:** no new line over 120 characters in `AGENTS.md`. Lines 42, 185 and 263 predate this branch.
- **Not verified:** the counted gate PASS on bfac448e. The message says it runs on this commit and does not report its
  result, so the PASS line is still owed.

## Fold statuses (Executor, read from the tree at bfac448e)

| Row | Status | Read |
|---|---|---|
| T2-1 | fixed (Exec) | A third cell is refused; reverting `ROW` turns 1 test red. |
| A2-1 | fixed (Exec) | All twelve reports are in `docs/design/reviews/agents_md/`. Their content I checked only for my own report. |
| T2-2, W2-6, E2-1 | fixed (Exec) for the listed forms | Tilde, 1–3-space indent and close length are each red under mutation. Closing with an info string and closing at a container's end are new holes (X1). |
| T2-3, E2-2 | fixed (Exec) | Numbered items, dash-tab bullets and bare bold are refused, each red under mutation. A rule hidden in a comment or fence is not counted (red under mutation). The blockquote form is new (X1, S4). |
| T2-4, E2-2 | fixed (Exec) | `**Guard**:`, `Guard\:`, `Guard&#58;` and the lazy-continuation line are refused, each red under mutation. The residual spellings are X3. |
| T2-5, W2-3 | deferred (Exec agrees) | B97 exists with a trigger, and the guards row, module docstring and O292 cite it. The lint passes. The reason holds: listing inside ignored folders would read `.venv/` and other sessions' worktrees. |
| E2-4 | fixed (Exec) | The `<!-- … -->` one-line case is gone. With `guard_rows` reading raw lines, all 6 cases go red. |
| E2-5 | **open (Exec)** | The claim is false: both comment-carrying row forms still give `({}, [])`, because the line is dropped before `ROW` sees it (X1). |
| E2-3, A2-5 | fixed (Exec) | The paragraph is rewrapped and the CI rule reads "reruns any workflow". |
| W2-2 | fixed (Exec) | The message now says "or beside it". Tests check only its prefix, which is acceptable for wording. |
| W2-4 | fixed (Exec) | O292's `owner_section` lists both cells. |
| W2-5, A2-3 | fixed (Exec) | The function is renamed, and the repository test passes `ignored=True`. Note: that test can fail only when an ignored instructions-shaped file exists, so it is green in any clean clone. |
| A2-2 | fixed (Exec) | The header names the first principle and the engineering standards. |
| A2-4 | **rejected deferral (Exec): open** | See the ruling below. |
| W2-1 | open (owner) | Not in my lens. |

## Ruling on A2-4

I reject the deferral. It rests on a stated premise that is wrong, and its trigger has already fired.

**The premise.** The deferral argues that moving `lint_contracts` onto `_shown_lines` would change how every design
document is read. That is true, but it is the wrong direction. The repository already has a correct fence model:
`lint_markers` parses with markdown-it. Its tests cover fences in list items, blockquotes, info-string closers and
unclosed fences (`test_a_fence_in_a_list_item_ends_with_the_item`, `test_an_unclosed_fence_is_reported_where_it_opens`).
`_shown_lines` gets exactly those cases wrong (X1). So the hand-written tracker is the new duplicate, and the question
is not whether `lint_contracts` should adopt it but whether `lint_guards` should have been built on the existing
parser.

**The trigger.** The trigger was "the next change to fence handling". This fold *was* a change to fence handling, and
delta 3 still finds holes in it.

**What should happen:**

- Fold X1 by moving `lint_guards` onto markdown-it on this branch. That takes `lint_guards` out of the duplicate set.
- `lint_contracts`' two `startswith("```")` toggles can stay deferred, with the trigger "the next change to
  `lint_contracts`' block or marker scan". That is a separate module with its own readers.

## Counts

0 BLOCKER, 1 SHOULD-FIX (X1), 2 NIT (X2, X3), plus E2-5's false fold claim (open) and A2-4 reopened.
