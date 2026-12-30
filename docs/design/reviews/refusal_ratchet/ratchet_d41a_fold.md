# Fold: refusal ratchet round 1 (d41ae1c3)

The round's four reports: `ratchet_d41a_executor.md`, `ratchet_d41a_architecture.md`, `ratchet_d41a_wire.md` and
`ratchet_d41a_determinism.md`. 0 BLOCKER, 6 SHOULD-FIX (Ar2 and Wi1 are one defect), 15 NIT. Every status below is
the author's claim, for the delta round's readers to confirm or set (O25), except where it records the owner's ruling.

**The author's correction.** d41ae1c3's message and its guards row said the lint holds a published refusal code "to
its number in the tick digest". It held the order of `RefusalCode`'s assignments as `ast` reads them, a stand-in for
that number: Ar1 and Dt1 moved the number without the lint seeing it. The fold replaces the stand-in.

**The owner's rulings.** On the shape of the fix, "also agreed with b": a generated, committed table of every
position-numbered vocabulary digest member 5 writes, held to the code by a test and held append-only by the lint. On
Q2 (Dt2), "agreed stack codes stay unfrozen": a value is frozen only once it is on main.

## The fold

- `scripts/digest_numbers.py` renders `docs/generated/digest_numbers.md` from `tick_digest.REFUSAL_NUMBER` and
  `AgentFailed.reason_number`, the numbers the digest writes. `tests/test_digest_numbers.py` holds it byte for byte.
- `scripts/lint_refusals.py` became `scripts/lint_digest_numbers.py`: it reads the table at each merge base, never the
  code. A row it can't read, or a number read twice, is no table.
- `scripts/lint_standards.py`: `number_problems` and `published_at` (each merge base once; findings deduplicated); a
  note when a merge base has no table. Until this branch is on main, every gate prints that note.

| Id | Severity | Claim (author) | Where |
|---|---|---|---|
| Ar1 | SHOULD-FIX | fixed: the table is rendered from `REFUSAL_NUMBER`; a swap there changes it | `tests/test_digest_numbers.py::test_a_refusal_number_swapped_in_the_digest_changes_the_table` |
| Ar2, Wi1 | SHOULD-FIX | fixed: failure reasons are rows of the same table | `tests/test_digest_numbers.py::test_a_failure_reason_moved_changes_the_table` |
| Dt1 | SHOULD-FIX | fixed: nothing parses the enum; a member in any spelling changes the rendered numbers | `scripts/lint_digest_numbers.py` |
| Ex1 | SHOULD-FIX | fixed: the stacked case only HEAD's merge base catches | `tests/test_lint_standards.py::test_an_upper_branch_merging_a_stale_lower_one_is_held_by_its_own_merge_base` |
| Dt2 | SHOULD-FIX | not a defect, the owner's ruling "agreed stack codes stay unfrozen" | `scripts/lint_standards.py::published_at` docstring |
| Ar3 | NIT | fixed: module list item 12, `--base` help, the no-table note | `scripts/lint_standards.py` |
| Wi4 | NIT | fixed: the no-table note | `tests/test_lint_standards.py::test_a_base_with_no_table_is_said_aloud` |
| Ex2, Dt5 (duplicates) | NIT | fixed: merge bases and findings deduplicated | `tests/test_lint_standards.py::test_a_finding_both_merge_bases_share_is_reported_once` |
| Ex5 | NIT | fixed: the step label names the ratchet | `scripts/prepush.sh` |
| Ar6 | NIT | fixed: the docstring points to the table and no longer describes the lint | `src/simcore/core/refusals.py` |
| Wi3 | NIT | fixed: "a value that exists only on an unmerged branch is not yet published and may still move" | `scripts/lint_digest_numbers.py` docstring |
| Dt4 | NIT | fixed: aliases and `_order_` are no longer read; the table holds what the digest writes | `scripts/digest_numbers.py` |
| Ar4 | NIT | deferred: the third "is `--base` a commit" check and two comparison points predate this; trigger: the next ratchet added to `lint_standards` | `scripts/lint_standards.py` |
| Ar5, Dt6 | NIT | deferred: the inherited `GIT_DIR` is `record_problems`' pattern too; trigger: a change to how `lint_standards` builds `Git` | `tests/test_lint_standards.py` |
| Ex3, Dt5 (no shared history) | NIT | deferred: a traceback, loud, as `record_problems` already does; trigger: the same | `scripts/lint_standards.py::number_problems` |
| Ex4 | NIT | deferred: on a push to main base equals HEAD; the PR run and the textual conflict hold it; trigger: the next read of the main ruleset | `.github/workflows` |
| Wi2 | NIT | deferred: a log's header doesn't name the table's digest; trigger: the next intent-log header version | `src/simcore/host/log_header.py::WORLD_KEYS` |
| Dt3 | NIT | deferred, pre-existing: the replay golden pins only three refusals and only on CI Linux; the table now pins every number on every machine | `tests/fixtures/replay/v2/alley.log` |

## Guard proofs (the author's runs, each file restored byte for byte)

- A real swap in `tick_digest.py`'s `REFUSAL_NUMBER`, the table untouched: the byte-for-byte test goes red. The table
  regenerated from it, in a temp repository whose base has the table: the lint names `agent_down` (64 to 65) and
  `bindings_invalid` (65 to 64).
- Red: rendering from the enum's order instead of `REFUSAL_NUMBER` (1 test); the ratchet returning nothing (9); no
  `MERGE_HEAD` (1); `MERGE_HEAD` only, Ex1's case (1); no deduplication (1); no note (1); a number read twice accepted (1).
- Survives, equivalent today: `digest_numbers.numbers` looping over a hard-coded `('hung', 'crashed', 'protocol',
  'build')` instead of `FAILURE_REASONS`. Each row's number still comes from the shipped `AgentFailed.reason_number`,
  so the rows are the same and a swap still renumbers the table. It would matter once a reason is added: the loop would
  leave it out while the digest writes its number. `test_the_table_reads_back_as_every_number_the_digest_writes` holds
  that case, as the table's reasons must equal `FAILURE_REASONS`. A vocabulary added to the table needs the same
  read-back, or a hard-coded loop over it is live.
