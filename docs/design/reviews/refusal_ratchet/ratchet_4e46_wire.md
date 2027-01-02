# Wire integrity delta 2: refusal ratchet fold 2 (4e463f86)

Lens: Wire integrity (`docs/code_review.md`), last delta round on fold 4e463f86 (parent 262fe656), under the owner's
stop rule: block only on a false claim, a broken gate or a shipped-behaviour defect; anything else deferred with a
trigger. Read from my own read-only export of 4e463f86 and the fold-only diff. Ran single test files only, with the
worktree's venv, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<export>/src` (checked: `simcore.__file__` resolved into the
export). No full suite, whole-tree mypy or `lint_standards`.

Runs: `tests/test_digest_numbers.py` 5 passed; `tests/test_lint_digest_numbers.py` 18 passed;
`tests/test_item_types.py` 24 passed; `tests/test_records.py` 111 passed, 1 failed
(`test_lint_records_runs_alone_on_this_repository`: `git ls-files` exit 128, because the export is not a git
repository; an export artifact, not the fold). `python scripts/digest_numbers.py` (the documented regeneration
command, run as a script so the new `from lint_digest_numbers import marker` resolves through `scripts/` on the path)
is byte-identical to the committed `docs/generated/digest_numbers.md`.

## 1. Statuses (reviewer-set, O25)

| Id | Severity | Status | Evidence |
|---|---|---|---|
| Wi5 | SHOULD-FIX | **fixed** | The overclaim is gone from every live claim my finding named. `docs/standards_guards.md` Replays row now reads `scripts/lint_digest_numbers.py::check_number_ratchet` "(digest member 5's numbers, O296)", plus B101; it no longer says "a number the tick digest writes". The table's header (`scripts/digest_numbers.py::render`, committed file) now says "the numbers digest member 5 writes for refusal codes and agent failure reasons (`docs/design/sim_core.md` §9)". That is exact: `numbers()` reads only `tick_digest.REFUSAL_NUMBER` and `AgentFailed.reason_number`. The lint docstring and O296 point to the same scope. Archetype, posture, debris-pool and cell-order numbers are no longer claimed. A residual imprecision ("member 5's numbers" where member 5 also writes index, counts and `actor_id`) is Wi7 below. It is not a false claim of the kind Wi5 was, because none of those is a position-numbered vocabulary that could be renumbered. |
| Wi6 | NIT | **deferred, accepted (B101)** | `docs/standards_backlog/B101-item-type-numbers-are-held-only-by-self-pins.md` exists, its index row was regenerated into `docs/standards_backlog.md`, and the guards row cites it. I checked its text against the tree. The files it names exist: `tests/fixtures/items/type_index_golden.txt` (`torch`, `extinguisher`), and the literal `{"torch": 1, "extinguisher": 2}` in `tests/test_item_types.py::test_the_shipped_item_types_load_with_their_numbers_acts_and_consumables`. "Swapping two lines in the index and the golden left the order test green" matches my round-1 run: only the literal failed, and a resolver edits it too. "A move is loud": `core/inputs.py` builds `_entry(ITEM_TYPE_INDEX, index)` into the world's entries, and a mismatched world part is refused `content_mismatch` (`host/replay.py`, `core/simulation.py`). "Digest member 9" matches `sim_core.md` §9 item 9 (`items`). The trigger, "the next change to the item type index", is a real event (6.x tool work adds types). The fix direction is stated as an option, not a design. |

## 2. New findings

### Wi7: NIT, deferred (reviewer): "member 5's numbers" is broader than the two vocabularies the table holds

**Where.** `docs/standards_guards.md` (Replays row, "digest member 5's numbers, O296"); O296's title ("Digest member
5's numbers are held by a generated, versioned table"); `scripts/lint_digest_numbers.py` docstring line 1;
`docs/agents_reference.md` ("the numbers digest member 5 writes"). Also the generator's own first docstring line,
which the fold left as it was: `scripts/digest_numbers.py` ("The numbers the tick digest writes for its
position-numbered vocabularies"). Item type numbers are position-numbered and written by member 9, so that line still
carries Wi5's old scope. The test module docstring of `tests/test_digest_numbers.py` ("the numbers the tick digest
writes") has the same scope.

**Defect.** `sim_core.md` §9 member 5 writes a batch index, the refusal number, effect counts, destroyed cells,
volume, absorbed energy, `actor_id` and the reason number. The table holds only the refusal and reason numbers. O296's
body and the table's header say exactly that, so a reader who follows the row's pointer gets the right scope. Read
alone, though, the label overstates it.

**Failure scenario.** Narrow. A later reader takes "member 5's numbers" literally and assumes a new number added to
member 5's lifecycle line (a second reason vocabulary, say) is held without adding it to `numbers()`. The read-back
test `test_the_table_reads_back_as_every_number_the_digest_writes` catches only the vocabularies already in the table.

**Why not a BLOCKER.** It is not false in the way Wi5 was. Wi5's claim covered numbers that move by design. Member 5's
other values are counts, quantities and ids, not vocabulary numbers, and the commit's own claim is that these places
"name member 5's two vocabularies and point to O296", which O296's body does.

**Status:** deferred. Trigger: B101 landing, that is, the next vocabulary added to `digest_numbers.numbers()`. An item
type vocabulary is member 9, so that change must rewrite the row's, O296's and the docstrings' "member 5" scope
anyway. Scope them to the vocabularies the table lists then.

### Checked, no finding (the blocking questions)

- **The version line and the wire and replay surface.** `git diff --stat 262fe656 4e463f86` over `src`, `client`,
  `content`, `data` and `tests/fixtures` is empty. `<!-- digest-numbers: v1 -->` lives only in a generated document,
  read by a lint in `scripts/`. No digest member, log header, checkpoint `Identity`, wire message or fixture changes,
  and `tick_digest.SCHEME` is untouched. Old logs replay as before.
- **The lint docstring and O296: "a base table this reader can't read, or of a version it doesn't know, is a finding,
  never a pass".** True in code. `check_number_ratchet` returns `[]` only when `base_text is None`. Otherwise
  `digest_numbers(base)` returns `None` for a missing marker, two markers, a wrong version, no row, an unreadable row
  or a row read twice, and the function returns a finding. `number_problems` notes only `text is None`. Held by
  `test_a_base_table_this_reader_cannot_read_is_refused_never_passed` (three cases) and
  `tests/test_lint_standards.py::test_an_unreadable_table_on_main_is_a_finding_not_a_note`, and the author reports a
  4-red guard proof.
- **The table header: "holds every row on main to its number (O296)".** True on the shipped path. `published_at` uses
  the merge bases of `--base` (`prepush.sh` defaults it to `origin/main`) with HEAD, and with `MERGE_HEAD` during a
  merge. It never uses `MERGE_HEAD`'s own table, and `test_a_stack_parents_own_values_stay_unfrozen` holds that
  ruling.
- **O296's text.** Its quotes and their mapping match the fold note. The SCHEME deferral and the item type deferral
  (B101) each have a trigger that will occur. Its owner section is `sim_core.md` §9, where member 5's numbering lives.
  That §9 still says "`refusals.py`'s enum order from 1" is true today, because `REFUSAL_NUMBER` is
  `enumerate(RefusalCode, start=1)`. That is pre-existing and not a finding.
- **The commit message.** Each listed fold matches the diff. "B101 records the item type numbers (member 9, O176)" is
  accurate. I did not rerun the suite counts it states (outside this lens's allowed runs).
- **The fold note's Ex4 trigger** names `scripts/check_ruleset.py`, which exists in the export.

Tally: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT new (Wi7, deferred with trigger); Wi5 fixed; Wi6 deferred, accepted (B101).
