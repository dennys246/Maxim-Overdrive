# Review 5p, delta 4: Executor and Trust boundary on fold 4 (1832c1d)

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT. Delta 3's S-1, S-2, N-a, N-b, N-c: all fixed.**

Scope: `git diff ccd6e90 1832c1d` (the merge of #158 excluded) in `spikes/specgen1c/` and the "Fold 4" section of
`step5p_round1_fold.md`. Everything ran in my export of 1832c1d (`<scratchpad>/panel/review/delta4`), with the
author's venv read-only and `PYTHONDONTWRITEBYTECODE=1`. Every mutation was restored, and `git status` was clean after
each one.

## What I ran

1. **S-2 reproduction.** `closed.write_closed(Closed({'P': Step(('sha256/c14n-1:cd…',), {'P-b01': Seal(h, h)})}))`
   into the export's `spikes/specgen1c/state/closed.yaml`, then `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest -n 6
   specgen1c/tests`: **806 passed** (44 s). With P still closed in the tree, I removed `closed.CLOSED =
   Path(sys.argv[1]);` from `_CHILD`: `test_a_run_set_scores_and_draws_alike_under_two_hash_seeds` goes **red**
   ("pipeline … step P closed without it (O189)"). Then I restored the record (byte-identical to the original).
2. **Other spawners.** `scorer.check` is the only shipped spawner, and in tests it is reached only through the
   `_Children` stub. The round and view tests spawn probes that don't run the scorer. The all-tiers run with P closed
   covers every one of them. `tests/test_isolation.py`: 74 passed.
3. **N-a's test can fail.** I dropped the `result["closed_record"]` line, then hashed `read_bytes()[1:]` in
   `record_digest`: `test_no_flag_names_another_record_and_a_score_names_the_one_it_read` goes red both times.
4. **The operator path.** A real `python -m specgen1c.scorer --runs <P-b01 p4-b3, p5-b3> --check` from `spikes/`,
   reading the tree's record, exits 0 and prints `PASS` with equal digests. The output's `closed_record` equals
   `sha256` of `state/closed.yaml`.
5. **Leftover references.** `closed-record`, `closed_record`, `check_no_weaker`, `closed.TREE`, "parent's record" and
   "named record" over `docs/` (reviews excluded), `spikes/`, `src/`, `scripts/` and `tests/`: only the new uses
   remain. `runsets.TREE` is unrelated. O189 says nothing of the flag; its v1 and v2 text is unchanged.
6. **Two probe mutations** (finding SF-1 and N-1 below).

## Status of delta 3's findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| S-1 SHOULD-FIX: no test holds "as it closed" in `check_no_weaker` | **fixed** (removed) | The flag, `check_no_weaker` and `TREE` are gone. argparse refuses `--closed-record` (the test asserts it). No code path sets `closed.CLOSED` outside tests (`conftest.py`, `_CHILD`). |
| S-2 SHOULD-FIX: the two-hash-seed test's children read the tree's record | **fixed** | Run 1: 806 pass with P closed in the tree's record. Red with `_CHILD`'s record line removed. This costs end-to-end coverage of `--check` (SF-1). |
| N-a NIT: a named record's path in outputs, and modes disagree | **fixed** | `closed_record` is `record_digest()` in score, draw and close modes, with no path (run 3). For panel runs it digests a record nothing read (N-1). |
| N-b NIT: `--close` into a named record | **fixed** (moot) | No flag. |
| N-c NIT: "named as given" held by no test | **fixed** (moot) | No flag. |

The fold's correction stands: no caller on the shipped path passed `--closed-record`, and the parent always read the
tree's record. The other fold-4 claims match the tree.

## New findings (fold 4's diff only)

### SF-1 SHOULD-FIX: step 5's exit test no longer runs the shipped scorer, and breaking `python -m specgen1c.scorer` stays green

`spikes/specgen1c/tests/test_specgen1c_scorer_check.py::test_a_run_set_scores_and_draws_alike_under_two_hash_seeds`.

At ef378c5 this test ran `python -m specgen1c.scorer … --draw` and `… --check` as real processes. Fold 4 swaps both
for `python -c _CHILD`, which calls `scorer.main` directly. After fold 4:

- the module's `if __name__ == "__main__": sys.exit(main())` runs in no test;
- `scorer.check` runs only against the `_Children` stub, so the real `-m specgen1c.scorer` children, their `cwd` and
  their inherited environment run nowhere.

**Reproduced.** I replaced `sys.exit(main())` with `pass`. The full all-tiers spike suite still shows **806 passed**.
In the same mutated tree, the operator command (`-m specgen1c.scorer … --check`) fails with `FileNotFoundError`: each
child exits 0 having written nothing, and `check` reads a missing `out1.json`. At ef378c5 the old test ran these
processes, so it would have failed on this mutation.

**Failure scenario.** A later edit breaks the module entry, `check`'s `cwd`, or the child's import path. The gate stays
green. The owner's first scoring of step P, which is brief §9's check and plan step 5's exit test, fails on the real
run.

**Suggested fix (unverified).** Have the child keep the entry point: in `_CHILD`, set `closed.CLOSED`, then
`runpy.run_module("specgen1c.scorer", run_name="__main__")` with `sys.argv` set. That holds `__main__` without the tree's
record. `--check`'s own grandchildren still read the tree's record, which is why the stub stays.

The isolation registry's note for this test, "drawing and checking", now overstates what it runs (`tests/test_isolation.py`, the
entry for this test). Fold that wording with SF-1.

### N-1 NIT: scoring panel runs now digests a record nothing read, and a missing record crashes the scorer

`spikes/specgen1c/scorer.py::main` and `spikes/specgen1c/closed.py::record_digest`.

`load` reads the record only for batch runs (`if rs.kind != runsets.PANEL`). For panel runs, `record_digest()` is the
scorer's only contact with the record, and it hashes raw bytes without `read_closed`'s validation. Two consequences:

- a malformed record's digest is named as "the record it read";
- a missing record raises an uncaught `FileNotFoundError`. `main` catches only `FileRefused` and `FileExistsError`.
  Before fold 4, panel scoring never touched the record.

**Reproduced.** With `closed.CLOSED` pointing at a missing file, `scorer.main(["--runs", <panel run>, "--out", …,
"--rescore-on-this-tree"])` raises `FileNotFoundError` instead of returning the scorer's refusal. The record is
committed, so this is unlikely in practice.

**Suggested fix (unverified).** Digest inside `read_closed`'s gate, for example `read_closed()` before
`record_digest()`, so a missing or malformed record gets the usual refusal.

### N-2 NIT: a `--close` output names the record as it was before the close

`spikes/specgen1c/scorer.py::main` computes `closed_record` before `close()` writes the record. So a close's output names
the pre-close digest, next to `"closed": {...}`. This is literally "the one it read", but no test or comment says
which of the two records a reader gets. One comment would settle it.

No other findings in the fold's diff. Fold 4's `closed.py` change is the removal plus `record_digest`. The `scorer.py`
change is the removal plus the one line.
