# Delta 4, Architecture lens: phase1/agents-md, bfac448e..688d33ef

I reviewed `d4.diff`, the commit message, `delta3_fold.md`, the delta-2 statuses in `round1_fold.md`, and the export
of d695f57e. Everything I ran, I ran in my own copy (`scratchpad/export_d4_arch`, with a throwaway `git init` so the
repository-reading tests and lints have a tree) using the worktree's venv and `PYTHONDONTWRITEBYTECODE=1`. I wrote
nothing to the worktree. The only git command I ran against the repository was `log -1` for the commit message. I
read nothing under the sealed paths. Probes: `scratchpad/arch4/probe.py` and `probe2.py`.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 5 NIT.

## What I ran

- **Tests.** `tests/test_lint_standards.py`, `tests/test_records.py`, `tests/test_lint_agent_docs.py`: 393 passed, 1
  skipped. `tests/test_input_allowlist.py` plus `tests/test_tooling_config.py -k "allowlist or import or complexity
  or size"`: 111 passed.
- **Lints.**
  - `lint_standards.py`: PASS, with the same counts as before: 28 checked (22 partly), 27 review-only.
  - `lint_records.py --base HEAD`: PASS, 0 findings.
  - ruff check and format are clean on the four changed scripts and their tests.
  - `lint_sizes.check_sizes` reports nothing for `lint_guards`, `lint_records` or `lint_agent_docs`.
  - mypy reports nothing in `lint_guards.py`. The other errors are import-untyped noise from the editable install,
    which points at the worktree and not at my copy.
- **Sizes.** `lint_guards.py` is 298 lines. Its longest function, `check_guards`, is about 30 code lines.
- **My round-3 probes against the real `AGENTS.md`.** All three are now red, each for the right reason:
  - a new rule with a trailing comment gives "'Brand new rule.' has no row";
  - `Guard: B1 <!-- x -->` gives the inline-guard finding;
  - a guard split across a line break gives the inline-guard finding.

## Findings

### NIT 1: a comment-led HTML block hides the text shown after `-->`, so a rule or an inline guard there passes

Where: `scripts/lint_guards.py::stray_rules` (`shown_html`) and `scripts/lint_guards.py::inline_guards`.

`stray_rules` treats an `html_block` whose content starts with `<!--` as hidden. `inline_guards` searches `inline`
tokens only. But CommonMark's type-2 HTML block ends at the line that holds `-->`, and it passes the whole line
through as raw HTML. `MARKDOWN.render("<!-- note --> - **R.** Text.\n")` returns that line verbatim, and a browser
shows ` - **R.** Text.` as text.

Measured with `probe.py`, inserted before "Keep Maxim untouched" in the real `AGENTS.md`:

| Input | Findings | Counts |
|---|---|---|
| `<!-- note --> - **Brand new rule.** Text.` | `[]` | 28/22/27, unchanged |
| `<!-- note --> Guard: B1` | `[]` | unchanged |

**Failure scenario.** A visible guard, or text shaped like a rule, sits in a rule section, and the gate is green. This
is the T3-1 and T3-3 class that the fold reports closed. The form is contrived, so I rate it NIT, as T3-3 was.

**Fix, verified.** Call the block shown when it holds anything outside its comments:

```python
shown_html = tok.type == "html_block" and re.sub(r"<!--.*?-->", "", tok.content, flags=re.S).strip() != ""
```

With that change:

- both probes give the stray finding at line 279;
- the real tree still gives `[]` at 28/22/27;
- `tests/test_lint_standards.py` gives 221 passed and 1 skipped;
- ruff is clean.

A test for each form is needed. I restored the file byte for byte after the check.

### NIT 2: a bold paragraph in a blockquote isn't refused, though a blockquoted bullet is

Where: `scripts/lint_guards.py::stray_rules` (`bold`).

The new parametrised test refuses `> - **S.** A rule.`, because the nested item opens in bold. But `> **S.** A rule.`
(tokens `blockquote_open` 0, `paragraph_open` 1) is neither level 0 nor nested, so it passes with `[]`
(`probe.py`). A top-level `**S.** A rule.` is refused, so the quoted form is the only bold paragraph standing alone
that escapes.

**Failure scenario.** A rule quoted for emphasis drops out of the count without a finding.

**Fix, verified in behaviour.** Add `quoted = section[i - 1].type == "blockquote_open"` to the `bold` condition. The
probe goes red, the real tree stays clean and the module's tests pass. Ruff then flags the condition line (it needs
wrapping), so the exact form is the author's.

### NIT 3: the parser's owner, and the two "shown text" renderers

Where: `scripts/lint_markers.py::MARKDOWN`, `scripts/lint_markers.py::_inline_text`, `scripts/lint_guards.py::_shown`.

**Not a second copy of a contract.** The two renderers answer different questions:

- `_inline_text` (markers) asks what in a document is not code. Raw HTML counts as text there, on purpose, since a
  document must hold no marker even in a comment, and code spans become a space.
- `_shown` (guards) asks what a reader sees. HTML is dropped, and code spans are kept in backticks so that a title
  matches its row. `_guard_line` then strips the backticks and the format characters.

No other module depends on either function, so neither is a contract under AGENTS.md's test, and keeping both is
right.

**Two things are untidy, though:**

- **Both docstrings claim the same thing.** Both say they give the text Markdown renders or shows, yet they disagree
  on HTML (on purpose) and on image alt text (counted by markers, dropped by guards, probably without anyone
  deciding). Neither docstring says how it differs from the other.
- **The parser lives in a check module.** `MARKDOWN` is a shared fact ("how GitHub renders the docs"), but it lives
  in check 1's module, so check 3 imports check 1. With two readers that is tolerable. B98 makes `lint_contracts`
  the third.

**Failure scenario.** Someone edits `lint_markers.MARKDOWN` for a markers need, for example enabling linkify or
html-off. That silently changes what the guard lint counts, and no test of `lint_markers` would see it.

**Fix, unverified.**

- Have each renderer's docstring state its policy against the other's in one clause.
- Have B98's text say that `MARKDOWN` moves to its own small module (parser setup and `_line` only) when
  `lint_contracts` becomes its third reader.

Neither needs to happen on this branch.

### NIT 4: `.junie/` claims a whole tool folder, not just its instructions

Where: `scripts/lint_agent_docs.py::OTHER_INSTRUCTION_DIRS`.

Every other entry names a rules subfolder (`.cursor/rules/`, `.roo/rules`, `.augment/rules/`, and so on), but
`.junie/` refuses any file under it.

**Failure scenario.** As I recall Junie's documentation, its project MCP configuration lives under `.junie/`
(`.junie/mcp/mcp.json`). I have not verified this; I had no network. If that is right, committing it is refused as
"a second instructions file", and the only way out is to edit the list.

**Fix, unverified.** Name `.junie/guidelines.md` (and `.junie/guidelines/` if the documentation has it) instead of
the folder. The test case `.junie/guidelines.md` would still hold it.

`.roo/rules` has no trailing slash on purpose, to match `.roo/rules-<mode>/`. That is fine, though it also matches
`.roo/rulesX`.

### NIT 5: small leftovers

- **`scripts/lint_records.py::_owner_sections`.** The docstring does not mention the new "names a log twice" refusal.
- **`scripts/lint_guards.py::stray_rules`.** `section[i - 1]` at `i == 0` reads the section's last token. That is
  harmless, because a section never ends on `list_item_open`, but it reads as an accident. `i > 0 and …` says what is
  meant.
- **`docs/standards_backlog/B97-…md` line 15.** It is 147 characters. The added sentence was not rewrapped, which is
  the same nit as E2-3.

## Questions asked of this lens

**Module split and tripwires.** The split is right:

- `_sections`, `_rules` and `standards_rules` read rules;
- `_table_rows`, `_pipe_lines` and `guard_rows` read the table;
- `stray_rules`, and `inline_guards` with `_guard_line`, produce the two refusals;
- `check_guards` orchestrates.

Each function does one job, and A3-N2's split is clean. Sizes and complexity are within limits, as listed under
"What I ran". `check_guards` parses `AGENTS.md` three times, once each for rules, stray blocks and inline guards.
At 29 KiB that cost is negligible, and it keeps each function testable alone. I accept it.

**Importing `MARKDOWN` from `lint_markers`.** This is acceptable now. It should move to a shared module when a third
reader arrives (NIT 3).

**`_shown` against `_inline_text`.** These are two policies, not two copies of one contract (NIT 3).

**Is B98 a legitimate deferral, with a real event trigger?** Yes.

- **The defect is real.** `lint_contracts.blocks` and `lint_contracts.markers` toggle on `startswith("```")`. A
  paragraph opening with a closed code span (`` ```x``` ``), or a four-backtick fence that holds a three-backtick
  line, hides everything after it from the restatement and marker scans.
- **The exposure today is small, and measured.** 10 lines under `docs/` hold a `~~~`, indented or four-backtick
  fence. Outside `docs/design/reviews/`, the only ones are `docs/design/research/time/engine_mapping.md:468` and
  `:474`. `lint_standards` passes on the tree.
- **The fix belongs elsewhere.** It changes how every design document is read, so it belongs with `lint_contracts`'
  own change, and the owner-ruled root fix for this branch (`lint_guards`) has landed.
- **The trigger is real but narrower than the one I proposed.** "The next change to `scripts/lint_contracts.py`'s
  block or marker scan" is an event. I proposed "the next change to `lint_contracts`, or a contract marker found
  inside a `~~~` or indented fence". A change to the registry or the signature check would not trip the narrower
  wording. I don't block on it.
- **The guards row now cites B98.** The rule stays "partly", and the counts are unchanged.

**Is the new `lint_records` rule correct for every existing record?** Yes.

- `lint_records.py --base HEAD` passes over 385 decision records.
- Of the records with `owner_section`, nine name more than one log (O5, O6, O7, T2, O171–O173, O175, O201), and each
  names distinct logs.
- The rule matches the schema's meaning, one cell per log, which is the root fix. Making the index render several
  entries would only paper over that.
- The test proves both directions, and the commit reports the guard deleted and the test red.
- `# fmt: skip` follows a pattern used eleven times in `scripts/`.

**Band-aids.** None. No `TEMPORARY`, no pragma, no `noqa`, no loosened tolerance. The one remaining hand split,
`CELL` on the raw line, is the root answer for a cell that markdown-it drops by design, and the code says why.

**Is any rule restated in two places?** No.

- The `markdown-it` choice is stated in `lint_markers`' docstring. B98 and `lint_guards` point to it.
- `AGENTS.md` names no guard and no parser.
- O292's index row now shows both rules in one cell (`boundaries.md:120`).
- B97 and B98 each hold their own deferral, and the guards row cites them without restating them.

**A2-4.** Closed: fixed for `lint_guards`, deferred to B98 for `lint_contracts`. The details are in the status table.

## Statuses (Architecture rows, read from d695f57e)

| Id | Status | What I read |
|---|---|---|
| T3-1, A3-SF1, D3-W2, X1 | fixed (Arch) for the cases named; residue NIT 1 and NIT 2 | All three of my round-3 probes are red for the right reason. The five parametrised forms and the info-string fence are tests. The comment-led block and the blockquoted bold paragraph are new residue. |
| A3-SF2, A2-4 | fixed (Arch) for `lint_guards`; `lint_contracts` deferred to B98 (Arch accepts). Reason: it changes how every design doc is read. Trigger: B98's `lands_with` | `_shown_lines`, `FENCE`, `ROW`, `STRAY` (the regex) and `_plain` are gone. The only Markdown reading left is markdown-it's tokens, plus `CELL` on the raw line. B98 exists, and the guards row cites it. |
| D3-W1, A3-N1 | fixed (Arch) | O292 has one `boundaries` entry, and the index cell reads `Working, "One instructions file" and "CI reruns need the owner's go"`. `_owner_sections` refuses a log named twice, tested both ways. |
| A3-N2 | fixed (Arch) | `stray_rules` and `inline_guards` are separate functions, and each docstring names its one job. |
| A3-N3 | fixed (Arch) | B97's `lands_with` is now an event. The first half ("a file found inside an ignored or symlinked folder") is unlikely to be noticed, which is the hole itself, but the second half, a change to the name list, is a real trigger. |
| A3-N4 | rejected (Arch concurs). Reason: older than the branch, and marked optional in round 3 | `lint_repo.tracked_text_files` is unchanged. |
| A3-N5 | fixed (Arch) | `delta3_fold.md` is separate at 747 words, and `round1_fold.md` is at 2,705, under 3,000. |
| A2-4 (round1_fold.md row) | closed: fixed for `lint_guards`, deferred to B98 for `lint_contracts` (Arch) | As above. Both halves of my round-3 closing conditions are met, the trigger only more narrowly than I proposed (see B98 above). |

Rows owned by other lenses (T3-2 to T3-6, X2, X gate) are theirs to set. One note on them: T3-6's `.junie/` breadth
is NIT 4.
