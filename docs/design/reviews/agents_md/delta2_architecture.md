# Delta 2 (on c8da66a1, 246c8c96, 52ca9522): Architecture

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

# Delta 2, Architecture lens: phase1/agents-md, bb4666cd..52ca9522

Reviewed: the delta-1 fold (`git diff bb4666cd c8da66a1`), the merge 246c8c96 (its citation rewrites in
`docs/design/world_model.md`, `docs/known_gaps/`, `tests/test_tissue.py`, `tests/test_warmth.py`), and 52ca9522. Every
command carried the `':!spikes/specgen1b'` pathspec or named exact paths; nothing under the sealed tree was read.

## Findings

### SHOULD-FIX 1: `docs/design/reviews/agents_md/` holds no lens report; delta-1 statuses can't be traced
`docs/design/reviews/agents_md/round1_fold.md::(round 1 table, Status column)`. The branch commits only the fold table.
The round-1 and delta-1 lens reports are in the session scratchpad (`scratchpad/delta1/`), and
`.worktrees/_durable/agents_md/` is **empty** (checked with `ls -R`). The fold file says the Status column was "set in
delta 1 on bb4666cd (each status names its reader)". But no reader's text is in the tree, so a later reader can't check
a status against its source. O25 says statuses are "read from the tree, not from the author's claim". It was written
because fold tables overstated five times.
**Failure scenario:** after a reboot clears the scratchpad (the project memory warns that this happens), a status
such as A1 "fixed (Arch; Wire for W1)" or W5 "rejected (Wire)" has no record left behind it. Other branches commit
their reports beside their fold table (for example `docs/design/reviews/bodies_code/pr3_heat/round1_*.md`,
`delta_architecture.md`).
**Fix (unverified):** commit the round-1, delta-1 and delta-2 lens reports into `docs/design/reviews/agents_md/` (each
is under 3,000 words), or at least copy them to `_durable/agents_md/` and cite them from the fold file.

### NIT 1: `docs/standards_guards.md` header says "Each rule in AGENTS.md"
The D-A5 rewrite dropped the old scope, "(its first principle and its engineering standards)". `AGENTS.md`'s "Rules
that matter here" bullets (the verification rule, scenes in metres, thin features and the rest) are rules with no row,
and `lint_guards.STANDARDS_HEADINGS` does not read them. **Failure scenario:** someone adds a row for the verification
rule because the header says every rule needs one. `check_guards` then reports "a row whose title matches no rule" and
the gate goes red. **Fix (unverified):** "Each rule in `AGENTS.md`'s first principle and engineering standards".

### NIT 2: `scripts/lint_repo.py::tracked_names` now also returns ignored names
With `ignored=True` the function returns names that git ignores and does not track. The name no longer says what it
returns. The real-tree test `tests/test_lint_agent_docs.py` (line 21) still calls `tracked_names(ROOT)` without
`ignored`, while the shipped call in `lint_standards.main` passes `ignored=True`. The test therefore checks a different
path than the one that ships. **Failure scenario:** a developer's ignored `CLAUDE.local.md` turns the gate red but
not that test. Reading the test, they conclude the check passes on the tree. **Fix (unverified):** give the call a
name that says what it lists (for example `seen_names`), and have the real-tree test use the shipped argument.

### NIT 3: `scripts/lint_guards.py::_shown_lines` is a third ad-hoc Markdown fence tracker
`lint_contracts.blocks` and `lint_contracts.markers` each track fences by hand. `lint_guards` adds a third copy that
also handles HTML comments. Each copy is a fix repeated at each call site. The next one to fix a fence edge case (for
example `~~~` fences, or a fence indented inside a list) fixes one of the three. **Fix (unverified):** move a single
"lines Markdown shows" helper into one module that all three import. This could be a backlog row and need not block.

### NIT 4: wording and wrap in `AGENTS.md`
- "CI reruns need the owner's go": "No session reruns a workflow, by `gh run rerun` or from GitHub's site, any
  workflow, …" says "workflow" twice.
- Line 276 ("One instructions file", the D-W4 fold) is 147 characters. It is the only ragged line the fold added,
  after D-E7's rewrap.

## Statuses (Architecture rows, read from the tree)

| Id | Status | What I read |
|---|---|---|
| D-A1, D-W2 | fixed (Arch) | `docs/standards_backlog/_header.md` and the generated `docs/standards_backlog.md` both name the rule's row in `docs/standards_guards.md`. In a git-initialised copy of the export, `scripts/records.py index` regenerated 17 files and left nothing changed, so the indexes are current. |
| D-A2 | fixed (Arch) | `records_layout.md` §5 now says "Backlog citations in `docs/standards_guards.md`". Word count is 3,910 at HEAD against 3,931 on origin/main. |
| D-A3 | fixed (Arch) | The `.ignore` sentence is gone from "One instructions file". The guards row is "Sealed sets stay unread \| `check_sealed_ignore` (rg-based tools only), B95". `lint_standards.py` on the export copy: PASS, 28 checked (21 partly), 27 review-only, which matches the fold. |
| D-E2, D-W1, D-A4 | fixed (Arch) | The author column now matches the tree: A3 3,931 then cut; A4 `MAX_BYTES = 31_744`; A6 no byte count stated. The proof paragraph is scoped to "before `moves` was removed". T2's author column still describes the pre-D-A3 state, but its Status cell points to D-A3, so it is accepted. |
| D-A5 | fixed (Arch) | The header points to the preface and names Codex. NIT 1 is new. |
| D-A6 | fixed (Arch) | `Held = Literal[...]` is used in `_rule_problems` and `counts`. A comment separates the local "checked" from `GuardCounts.checked`. |
| D-E8, D-T1, D-A7 | fixed (Arch) | `lint_standards.main` calls `tracked_names(root, ignored=True)`. The module docstring states the escape through a wholly ignored folder. NIT 2 covers the name and the test path. |
| D-A8 | rejected (Arch): the owner ruled to keep it | O292 records it: "the licence sentence stays, since it tells an agent what it may write". It is restored as `## Licensing` in `AGENTS.md` and removed from `docs/agents_reference.md`, so it is stated once. |
| D-N1 | fixed (Arch) | `tests/_records.py` ORDER loads `lint_agent_docs` first, which is the file's existing topological-load mechanism. Run alone with `PYTHONPATH=src` only: `test_records.py` 110 passed, with 1 deselected because it needs git; `test_records_branches.py` 51 passed. |
| M-N1 | rejected (Arch concurs): the finding was wrong | `docs/design/bodies.md:294` reads "a cross-grid test when it reads or writes cells". The `test_tissue.py` docstring at 52ca9522 cites §8.2 with that quote. |

## Checked and clean

- **Records rules.** O292 is not on origin/main (`git ls-tree origin/main`), so editing it before merge breaks no
  "a decision record never changes" rule. Its index row matches the record. B96 is new and its id is free on main (main
  holds B92 and B93 at the top). Its `rule` matches the `AGENTS.md` title and the guards row "CI reruns need the
  owner's go | B96". origin/main is an ancestor of HEAD.
- **Rules carried over, against O292's claim.** I compared origin/main's `CLAUDE.md` with HEAD's `AGENTS.md`, with
  whitespace normalised and `Guard:` tails stripped. The only rule-text differences are:
  - the standards preface;
  - "One instructions file" and "Sealed sets stay unread", both new;
  - "CI reruns need the owner's go", new (B96);
  - Commands and Layout, moved to the reference.
  This matches O292's consequences list.
- **Word budgets.**
  - `records_layout.md` shrank.
  - The `world_model.md` merge edit is a one-for-one name swap, with no growth.
  - `round1_fold.md` is 1,868 words, under 3,000.
  - `AGENTS.md` is 29,346 bytes, under `MAX_BYTES` 31,744.
- **One owner.**
  - The licence is stated once among the agent docs.
  - The sealed rule's `.ignore` half is stated once, in the rule, and guarded by `check_sealed_ignore`.
  - The guards' citation rule lives in the `AGENTS.md` preface, which the guards header points to.
- **The merge's citation rewrites.**
  - Known gaps allow edits to their `gate` and body (records_layout §4).
  - Review reports under `bodies_code/pr3_heat/` keep `CLAUDE.md` as history, consistent with O292.
- **Band-aids.** No `TEMPORARY` marker, pragma or loosened check was added. `stray_rules` and `INLINE_GUARD` fail
  closed.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.
