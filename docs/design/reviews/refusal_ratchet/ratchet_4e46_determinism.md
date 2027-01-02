# Determinism and replay delta 2: refusal ratchet fold 2 (4e463f86)

Reader: Determinism and replay lens, last delta round (stop rule: BLOCK only on a false claim, a broken gate or a
shipped-behaviour defect). Read from a private export of 4e463f86. The seven files the fold touches in code, tests
and the table are byte-identical to `HEAD` of `phase1/refusal-ratchet` (checked with `cmp`), and so is
`ratchet-fold2.diff` (parent 262fe656). Every mutation below was made in the export and restored byte for byte;
`cmp` against the branch confirmed each restore.

Runs (venv of the branch, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`):
`tests/test_digest_numbers.py` 5 passed; `tests/test_lint_digest_numbers.py` 18 passed;
`tests/test_lint_standards.py -k "numbered or table or stack_parent or digest or published or merge_base or base_with_no"`
22 passed.

## 1. Statuses

| Id | Status (reader) | Evidence |
|---|---|---|
| Dt7 | **fixed** | My round-1 probe, rerun against a tree that swaps `a` and `b`: a base table with an extra column on one row, or on every row, now gives "the base's table can't be read here (a row it can't read, or none)". A `v2` base gives "(version v2, this reader's is v1)". A base with no marker, two markers, a marker with a trailing space, an empty file, or a marker and no rows each give a finding. Only `base_text is None` (no file at the merge base) returns `[]`, and `number_problems` now notes only that case (`if text is None`). Guard proof: replacing the base-unreadable return with `return []` turns 3 tests in `test_lint_digest_numbers.py` red and `test_lint_standards.py::test_an_unreadable_table_on_main_is_a_finding_not_a_note` red (4, the author's count). |
| Dt8 | **deferred, accepted** | O296 records it and the trigger is in the `lint_digest_numbers` docstring: "the next `SCHEME` change" (`tick_digest.SCHEME`, now `sha256/raw-3`). That change will happen, and no one has to remember it. The lint fails closed, so a renumbering under a new scheme turns into a finding on that branch. Nothing can pass silently in the meantime. |
| Dt9 | **fixed** | The two tests I named, and the new `test_a_failure_reason_renumbered_in_the_digest_changes_the_table`, read with `encoding="utf-8"`. `test_lint_digest_numbers.py::test_it_reads_the_committed_table` still uses `read_text()` with no encoding. That is not a Dt9 case: the only non-ASCII bytes in the file are the `§` on line 5 (C2 A7, both defined in cp1252), and `digest_numbers()` gives the same rows from a cp1252 read as from a UTF-8 read (checked: `True`). Not a finding. |
| Dt10 | **fixed** | The `published_at` docstring now reads "Only ``base`` publishes, so ``MERGE_HEAD``'s own table is never held (O296)", which agrees with the ruling. The new `test_a_stack_parents_own_values_stay_unfrozen` holds that ruling. Guard proof: making `published_at` also return `MERGE_HEAD` turns that test red (1 failed). |

## 2. Blocking-only check of the fold

**The version check is deterministic and fails closed in every branch.** `table_version` is a pure function of the
text. It returns the one marker that matches whole-line, or `None` for zero or several markers, and nothing in it
depends on order or hashing. `digest_numbers` returns `None` for any version other than `VERSION`. Each branch, probed
in the export:
- no marker in the base: finding;
- two markers in the base: finding;
- unknown version in the base: finding;
- marker in the tree only (base has no file): `[]` plus the caller's note. This is the O296 "nothing on main yet" case;
- marker in the base only (the tree's file has none, or is `v2`): finding "this tree's table can't be read (...)";
- both at `v1` with the same rows: `[]`.

A CRLF base still parses correctly, because `splitlines` removes `\r\n`, and the swap is still reported. A marker
indented or inside a code fence doesn't match, and a second marker fails closed.

Turning the version check off by deleting the `!= VERSION` guard turns 3 tests red. The author claimed 3.

**`render` is still byte-deterministic.** `marker()` is a constant string. The rows are `sorted` lists built from
`REFUSAL_NUMBER` (an insertion-ordered dict) and `FAILURE_REASONS` (a tuple). `sha256(render())` was identical under
`PYTHONHASHSEED` 0, 1 and 7, and equal to the committed file's hash (`d2b19a4d…`). The byte test
(`read_bytes() == render().encode()`) passes.

**CI on this branch's own PR.** Neither `main` nor `origin/main` has `docs/generated/digest_numbers.md` (`git show`:
"exists on disk, but not in 'main'"). So the merge base's `cat-file` spec comes back `missing`, and `texts_at` returns
`None`. The result is a note and no finding, which is O296's "frozen once on main". CI runs `test.yml` and
`nightly.yml` with `fetch-depth: 0`, so `merge_base` resolves. A shallow clone would make `Git.run` raise, which is a
loud failure, not a pass.

The fold changes the note's condition from "missing or unreadable" to "missing" only. That cannot fail this PR, since
`main` has no file to be unreadable. It cannot wrongly pass this PR either: there is nothing on `main` to hold. After
the merge, `main` carries a `v1` table, and every later branch is held to it at its merge base.

**New findings: none.** I found no false claim, broken gate or shipped-behaviour defect. The author's guard-proof
counts for the unreadable base (4 red), the version (3 red) and `MERGE_HEAD` (1 red) match my runs. I did not rerun
the marker-dropped (2) or the reason-by-place (1) proofs.

Tally: 0 BLOCKER, 0 SHOULD-FIX, 0 NIT new; Dt7 fixed, Dt8 deferred (accepted), Dt9 fixed, Dt10 fixed.
