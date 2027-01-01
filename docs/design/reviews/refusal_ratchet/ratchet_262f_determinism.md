# Determinism and replay delta: refusal ratchet fold (262fe656)

Lens: Determinism and replay (`docs/code_review.md`), delta round on fold 262fe656 (parent d41ae1c3). Read from the
read-only export and the fold-only diff. Mutations ran in a scratch copy, with the worktree's venv,
`PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH` set to the copy's `src/` (checked: `simcore.__file__` resolved into
the copy). Baseline in the copy: `tests/test_digest_numbers.py` and `tests/test_lint_digest_numbers.py`, 19 passed.

## 1. Status of round 1's findings (reviewer-set, O25)

| Id | Sev | Status | Evidence |
|---|---|---|---|
| Dt1 | SHOULD-FIX | **fixed** | Nothing parses the enum now. `scripts/digest_numbers.py::numbers` reads `tick_digest.REFUSAL_NUMBER` (the dict `outcome_row` indexes) and `AgentFailed.reason_number` (what `simulation._lifecycle` writes), so the table is the digest's own numbering. Round 1's probe rerun (`FUEL: str = "fuel_x"` after `BAD_JSON` in `refusals.py`): red were `test_digest_numbers.py::test_the_committed_table_is_the_digests_numbering` and four `test_refusals.py` tests (append-only pin, own-name, class-table artifact, class order); with the table regenerated, `check_number_ratchet(regenerated, committed)` returned 64 findings, starting `refusal 'unknown_kind' is number 2 on the base and number 3 here`. The residual half of round 1's point holds by design: with the table *not* regenerated, the lint alone returns `[]` (it reads the file, not the code), so a resolver running only `lint_standards.py` mid-merge still sees nothing. That split is now stated: the lint's module docstring says a test holds the table to the code, and the byte test runs on every machine. Accepted. |
| Dt2 | SHOULD-FIX | **rejected per the owner's ruling; the tree matches it** | `scripts/lint_standards.py::published_at` compares only with `merge_base(base, HEAD)` and, mid-merge, `merge_base(base, MERGE_HEAD)`; never `MERGE_HEAD`'s own table. So a value only on an unmerged stack parent may still move, which is the ruling "agreed stack codes stay unfrozen" (frozen once on main). The lint's docstring says it too ("A value that exists only on an unmerged branch is not yet published and may still move"). Nothing tests the unfrozen side, and the `published_at` docstring's wording can be read the other way (Dt10). |
| Dt3 | NIT | **fixed in effect (superseded)** | The defect was that the only independent pin on refusal numbering was the replay golden, which compares only where `cpu_features` match. The byte-for-byte table test now pins every refusal and failure-reason number on every machine, with no environment gate. The remaining part (a log's header doesn't name the vocabulary, so replay can't name the cause of a divergence) is Wi2's deferral, which has a trigger (the next intent-log header version). The fold row's own "deferred, pre-existing" has no trigger; with the table in, none is needed. |
| Dt4 | NIT | **fixed** | No `ast` reader remains (`scripts/lint_refusals.py` deleted). Aliases and `_order_` never reach `REFUSAL_NUMBER`, since iterating a `StrEnum` skips aliases. |
| Dt5 | NIT | (a) **fixed**; (b) **deferred, accepted** | (a) `published_at` deduplicates the merge bases with `dict.fromkeys`, and `number_problems` deduplicates findings; `test_a_finding_both_merge_bases_share_is_reported_once` holds it. (b) `Git.merge_base` with no shared history is still a traceback. It is loud, not silent, the same as `record_problems`, and its trigger (a change to how `lint_standards` builds `Git`) is concrete. |
| Dt6 | NIT | **deferred, accepted** | The new tests (`_numbered`) still call `number_problems` under the inherited environment, the same pattern as `record_problems`. Same trigger as Dt5 (b). |

## 2. New findings

### Dt7 SHOULD-FIX: `scripts/lint_standards.py::number_problems` / `scripts/lint_digest_numbers.py::check_number_ratchet`: a base table the tree can't read turns the ratchet off with only a note

**Defect.** `check_number_ratchet` returns `[]` whenever `digest_numbers(base_text)` is `None`, and
`number_problems` then prints a note. `None` covers two different cases: the merge base has no table (true only until
this branch lands), and the merge base has a table with one row this tree's `ROW` regex can't read. The second
case fails open, and it lasts after the table is on main. The reader comes from the tree being checked, so the tree
decides whether the base is readable.

**Evidence.** In the copy, a tree table with `unknown_kind` and `busy` swapped:
- against the committed table: 2 findings;
- against the same base with one row given an extra column (`| \`refusal\` | 1 | \`bad_json\` | raw-3 |`): `[]`.

Notes don't fail `prepush.sh` or CI.

**Failure scenario.** After this lands, a branch changes the table's format: it adds a column for the scheme (see
Dt8), or puts a digit in a vocabulary name, which `[a-z_]+` refuses. It changes `render` and `ROW` to match. Against
its merge base, the new `ROW` can't read main's table, so the ratchet prints "has no ... it can read ... nothing to
compare there yet" and passes. A renumbering on that branch, or on a merge resolved on it, reaches main. Logs
recorded before it then diverge at the first refused tick. The note's text ("yet") is also wrong for that case.

**Proposed direction (unverified):** a note only when the file is absent at the merge base, and a finding when it is
present but unreadable. A deliberate format change then needs its own stated route, the same one Dt8 needs.

**Status:** open.

### Dt8 NIT: `scripts/digest_numbers.py::render` / `scripts/lint_digest_numbers.py`: a deliberate renumbering under a new digest scheme has no stated route

**Defect.** The table doesn't name `tick_digest.SCHEME` (`sha256/raw-3`), and the lint holds every base row
whatever the scheme. A versioned renumbering (raw-3 to raw-4, say stable ids instead of positions) is a legitimate
format change under "every format is versioned". It would change the table, and the lint would refuse it with "a
published number keeps its value", which is the wrong reason. Deleting the table doesn't help either: it gives "this
tree has no table it can read". Nothing in the lint, the generator, `refusals.py` or `sim_core.md` §9 says what a
future author does. The only routes left are the Dt7 hole or a hand-edited exception, which would be a band-aid.

**Failure scenario.** A raw-4 author can't pass the gate honestly, and either reaches for Dt7's format trick or
quietly special-cases the lint.

**Proposed direction (unverified):** the table carries the scheme, and the lint holds rows only where the base's
scheme equals the tree's; a scheme bump is then the stated way to renumber. Whether that belongs to `sim_core` §9 (its
owner) is the Architecture lens's question.

**Status:** open.

### Dt9 NIT: `tests/test_digest_numbers.py::test_a_refusal_number_swapped_in_the_digest_changes_the_table` and `::test_a_failure_reason_moved_changes_the_table`: compared against the file, not against the unmutated render

**Defect.** Both tests assert `numbers.render() != (ROOT / numbers.ARTIFACT).read_text()`. `read_text()` uses the
locale's encoding, and the rendered header contains `§`.
- On a non-UTF-8 locale (Windows' default cp1252), the file never equals the render: checked in the copy,
  `open(ARTIFACT, encoding='cp1252').read() == render()` is `False` with no mutation at all. So both guards pass
  whatever `render` does.
- They pass in the same way whenever the committed file is stale. The byte test is red then, so this case is only
  noise.

**Failure scenario.** On the planned Windows development machine (no Windows job runs pytest today), a change that
makes `numbers()` ignore `REFUSAL_NUMBER` leaves both "changes the table" guards green. Only the byte test would
catch it.

**Proposed direction (unverified):** compare `render()` under the monkeypatch with `render()` before it, or read the
file with `encoding="utf-8"`.

**Status:** open.

### Dt10 NIT: `scripts/lint_standards.py::published_at`: docstring reads as if a stack parent's values are held

**Defect.** The docstring ends "(review Dt2; held by adding `MERGE_HEAD` itself here)". That reads as "they are held,
by adding `MERGE_HEAD`", which is the opposite of the code and of the ruling. It means "would be held if one added
`MERGE_HEAD`". No test pins the ruling's side: that `MERGE_HEAD`'s own new values aren't held.

**Failure scenario.** A later reader "restores" `MERGE_HEAD` to match the docstring, and stack parents' values become
frozen against the owner's ruling. Nothing goes red.

**Status:** open.

## Checked, no finding

- **The table is deterministic.** `numbers()` sorts `(number, value)` tuples. Numbers are unique within a vocabulary,
  so the order never falls to a string compare. The vocabularies come out in a fixed dict-literal order;
  `REFUSAL_NUMBER` is built by `enumerate` over the enum, and `FAILURE_REASONS` is a tuple. There is no `hash()`, set
  iteration, locale-sensitive formatting or clock. The byte test encodes with `str.encode()` (UTF-8), and
  `.gitattributes` pins `docs/generated/* text eol=lf`.
- **The table and the digest can't disagree while the byte test passes.** `render` reads
  `simcore.core.tick_digest.REFUSAL_NUMBER` at call time from the module global that `outcome_row` indexes. It is one
  object, with no import-time copy. Reasons come from the shipped `reason_number` property. Numbers needn't be
  contiguous: a hole, a duplicate number or a 0 either renders as a different table, or reads as `None` (a row
  `[1-9]` refuses, a pair read twice), which is a finding against a base that has the table. The 0s ("no refusal",
  and `AgentReady.reason_number`) aren't table rows; `tests/test_tick_digest.py:92` and
  `tests/test_intent_log.py:337` pin them.
- **The lint is deterministic.** It runs `dict.fromkeys` over the merge bases, compares in base-row order and
  deduplicates with `dict.fromkeys`. It has no clock, and reads no ref other than `--base` and `MERGE_HEAD`.
- **The CI base is deep enough.** `test.yml`, `nightly.yml` and `drift.yml` check out with `fetch-depth: 0`. On a PR,
  HEAD is the synthetic merge ref, so the merge base is main's tip. Before this branch lands, every gate prints the
  no-table note: expected, and said aloud.
- **Scope.** Item type numbers (`item_types.type_numbers`, 1-based, in member 9) are also numbered by position, but
  they come from a data file and sit outside member 5, which the owner's ruling scopes the table to. They aren't
  covered here, and this round doesn't judge them.

Tally: 0 BLOCKER, 1 SHOULD-FIX (Dt7), 3 NIT (Dt8, Dt9, Dt10), all open; round 1: Dt1 fixed, Dt2 rejected per the
owner's ruling (tree matches), Dt3 fixed in effect, Dt4 fixed, Dt5 (a) fixed and (b) deferred accepted, Dt6 deferred
accepted.
