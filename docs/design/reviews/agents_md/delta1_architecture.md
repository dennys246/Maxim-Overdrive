# Delta 1 (on bb4666cd): Architecture

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Architecture delta review: bb4666cd against its parent 19d2cc9c

No BLOCKERs. 3 SHOULD-FIX and 5 NITs. Every round-1 Arch row (A1–A7) reads fixed from the tree. Two caveats: the author column of the fold table is stale on A3, A4 and A6, and A7's "moot" is not a charter status.

### Findings

**F1, SHOULD-FIX: `docs/standards_backlog/_header.md` (and the generated `docs/standards_backlog.md`)**
- The header still says "Every rule in AGENTS.md's 'Engineering standards' names its guard… When a row's check lands, cite the check in AGENTS.md."
- The fold edited this very line (CLAUDE.md to AGENTS.md) but kept an instruction that now contradicts the AGENTS.md preface and `lint_guards.check_guards`, which refuses any rule carrying `Guard:`.
- Failure scenario: a session lands a backlog row's check, follows the header, and adds a `Guard:` to AGENTS.md. The gate goes red, or the check is cited in the wrong file.
- Proposed fix (unverified): point the header at `docs/standards_guards.md`, then run `records.py index`.

**F2, SHOULD-FIX: `docs/design/records_layout.md` §5 "Citation forms"**
- Line 206–207 still says "Backlog citations in AGENTS.md's `Guard:` lines stay `lint_guards`'". Those lines no longer exist; the citations live in the `docs/standards_guards.md` table.
- That leaves two documents disagreeing about where guard citations are.
- Proposed fix (unverified): a word swap. The fold left room: it is −46 words against its parent (counted from DELTA), so the "doesn't grow" budget holds.

**F3, SHOULD-FIX: `AGENTS.md` "One instructions file" (last sentence), and `docs/standards_guards.md` rows "Sealed sets stay unread" and "One instructions file"**
- The fold added "`.ignore` keeps rg-based tools out of the sealed folders." to "One instructions file". That restates the sealed rule's own sentence ("The committed `.ignore` keeps rg-based tools out of its folders, and nothing else does").
- It also moved `check_sealed_ignore` onto a rule whose subject is not the sealed set. So:
  - the sealed rule is counted review-only, although a check holds part of it;
  - one contract is stated twice in one file;
  - "One instructions file" gained a rule sentence that ruling (1) did not call for.
- This is exactly the case B35's new "partly checked" count was built for. Sealed sets → `check_sealed_ignore`, B95 would be counted honestly as partly checked.
- Failure scenario: someone deletes the duplicate sentence. The row for "One instructions file" then still cites `check_sealed_ignore` for a rule that no longer mentions `.ignore`, and nothing flags it.
- Proposed fix (unverified): drop the sentence and move the check to the sealed row. Counts would become 28 checked / 21 partly / 26 review.

**F4, NIT: `docs/design/reviews/agents_md/round1_fold.md`, author column of A3, A4 and A6**
- A3 says the "`moves` bullet tightened"; it was removed.
- A4 says "Not folded… Now 35,456 bytes"; the owner ruled, the ceiling is 31,744, and the file is 28,960 bytes.
- A6 says "O292 states the current 35,456; the `MAX_BYTES` comment says 34,395"; neither number appears in either place now.
- A record that misstates the fold is the overstating O25 exists to stop.

**F5, NIT: `docs/standards_guards.md` header**
- "fits the 32 KiB every tool loads" conflicts with the lint docstring ("some tools") and O292 ("Codex loads 32 KiB by default").
- The header also restates, in prose, the preface's "a document is not a check" rule and the lint's list of refusals (B36 territory).

**F6, NIT: `scripts/lint_guards.py::_rule_problems` and `::check_guards`**
- The kind is a bare `str | None` used as a dict key, so a typo is a runtime `KeyError` that mypy cannot see. `Literal["checked","partly","review_only"]` would let it (unverified).
- `counts["checked"]` means "checked and not partly", while `GuardCounts.checked` means the total. One name carries two meanings.
- Size and complexity are fine: `check_sizes` is clean, ruff passes, and `check_guards` is about 29 code lines.

**F7, NIT: O292 and `scripts/lint_agent_docs.py` docstring**
- Both claim no second file is allowed "tracked or not".
- `lint_repo.tracked_names` runs `git ls-files -co --exclude-standard`, which honours ignore files, including a user's global excludes. So an ignored `CLAUDE.local.md` is never seen.

**F8, NIT: `docs/agents_reference.md` preamble**
- It describes itself as "how to build, test and gate, and where everything lives… holds no rule of its own".
- It now also holds the game blurb and the licence, including "holds no canon (O151)", which constrains what agents may write into `content/poc/`.
- The owner should confirm the licence counts as non-rule text. O292's sentence saying it moved is the author's wording, not the ruling's.

**Observation (pre-existing, not a regression):** worktrees sit under the main checkout, so Claude Code also loads the main checkout's `CLAUDE.md`. After merge that file imports main's AGENTS.md. A branch that edits AGENTS.md will therefore have both versions loaded at once.

**Checked and clean:**
- **Rule sentences:** every line removed from a rule bullet in AGENTS.md is `Guard:` text. The other changes are:
  - the allowed preface sentence;
  - the A2 restorations;
  - this branch's own two rules ("Sealed sets", changed per T1/T2; "One instructions file", changed per ruling (1), plus F3's added sentence).
- **What moved to `docs/agents_reference.md`:** only the blurb and the licence.
- **Guards table:** the guard text matches the removed citations, apart from the intended sealed and `.ignore` change.
- **`moves` removal:** no leftover reference in `scripts/`, `tests/` or the records, `test_records_moves.py` is deleted, and records_layout lost its bullet. That the two scripts are byte-equal to main is unverified, since I ran no git.
- **Band-aids:** none apart from F3, which is an attribution workaround.

### Fold statuses (rows naming Arch)

| Id | Status | From the tree |
|---|---|---|
| A1 | fixed | Root `CLAUDE.md` is exactly `@AGENTS.md\n` (11 bytes). `check_agent_docs` allows only that and refuses other content, an empty file, a missing newline and `claude.md` in another case. The tests pass. |
| A2 | fixed | The "Assume other agents" text matches word for word the main checkout's CLAUDE.md as it loaded in my session. The "Stack" text matches the deleted reference section. The reference's Isolation and Stacked sections are gone, and O292 now says "every rule sentence included". I did not check against origin/main. |
| A3 | fixed | records_layout is −46 words against its parent, which more than undoes round 1's +28. The author note is wrong (F4). |
| A4 | fixed | The owner ruled. `MAX_BYTES` is 31,744, AGENTS.md is 28,960 bytes, and `test_the_ceiling_leaves_a_kib_below_what_codex_loads` pins it. The author note is stale (F4). |
| A5 | fixed | Grepping live text, the remaining `CLAUDE.md` mentions are the pointer, B16's title, B67's `rule`, Maxim's own file, and history in design documents. |
| A6 | fixed | The wrong figure is no longer stated anywhere. O292's 44,670 is consistent with an estimate (34,395 plus the moved reference text, about 44.7 K) but not verified. |
| A7 | fixed (by removal) | "Moot" is not a charter status. The code is gone, so the defect is gone, and there are no leftovers. |

### What I read and ran
- **Read:** all of DELTA.diff; `docs/standards_guards.md`; the AGENTS.md "Sealed sets" and "One instructions file" rules; records_layout §5 and §6; the O292 record; `round1_fold.md`; greps for `CLAUDE.md`, `Guard`, `moves` and `standards_guards`, all excluding `spikes/specgen1b`.
- **Guard counts:** ran `check_guards`, `check_agent_docs` and `check_sealed_ignore` on the export, with a file walk that skips specgen1b. No findings; `GuardCounts(checked=27, partly=20, review_only=27)`; 54 rules and 54 rows. This matches B35's "20 of the 27".
- **O292 budget:** `lint_records.words` gives 397 words against the 400 limit.
- **Lint:** `check_sizes` is clean and ruff passes on the changed scripts and tests.
- **Tests:** pytest on `test_lint_agent_docs.py` and `test_lint_standards.py`, skipping the tests that need git: 195 passed, 20 deselected.
- **mypy:** not run cleanly; the venv's simcore resolved outside the export.
