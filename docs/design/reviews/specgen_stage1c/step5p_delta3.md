# Step 5p panel page, delta 3 (Executor and Trust boundary): fold 3 at ef378c5

**Counts:** 0 BLOCKER, 2 SHOULD-FIX (one in the fold's guard's test, one outside the diff that fold 3 makes harder
to fix), 3 NIT. Delta 2's findings: S1, S2, N2 fixed; N1 fixed for its scenario (a residual is new NIT N-a); N3
rejected; D2, D3 deferred.

## What I ran

All of it ran in my own export of ef378c5 (`<scratchpad>/panel/review/delta3`, with a throwaway `git init`), plus a
second export for probes (`<scratchpad>/panel/review/d3probe`). I used the author's venv read-only and set
`PYTHONDONTWRITEBYTECODE=1`. Nothing sealed was opened.

- Spike suite, all tiers, `-n 6`: **807 passed** (114 s).
- `scripts/records.py index` in the export: no change, so the `npcs_and_sem.md` index matches the O189 record.
- Mutations: the author's 4 and 3 of my own, each applied alone with the full spike suite run (below). The export
  was clean afterwards.
- Probes (`d3probe/spikes/specgen1c/tests/test_d3probe.py`, `test_d3probe4.py`):
  - P1: a named record keeps step P closed but carries a different seal, one matching a relabelled `labels.jsonl`.
  - P2: a named record that closes more than the tree's (P as the tree has it, plus a forged Q), used to score a
    relabelled P set.
  - P3: `--close P --closed-record <copy>`.
  - P4: `--check` and plain runs, with a named record, the tree's record named by a relative path, and no flag.
  - P5: a relative `--closed-record`.
- The suite with the export's tree record closing P (a valid v2 record): **1 failed, 806 passed**.

## Status of delta 2's findings (set from the tree)

| Finding | Status | Why |
|---|---|---|
| S1 SHOULD-FIX: `--closed-record` naming an empty record switched the scorer guards off | **fixed** | `scorer.py::main` runs `closed.check_no_weaker` before rebinding `closed.CLOSED`, and runs it inside the `try`, so a refusal exits 2. The `--check` children rerun it on the absolute path they are handed. Things I tried that were all refused: an empty record (the author's test); P1, the same step with another seal ("the tree's record closed step P and this one doesn't, as it did"); a missing tree record (`read_closed(TREE)` refuses, and so does a run with no flag, so this is consistent). P2, a record that closes more, is accepted, and the guards it adds only tighten: the relabelled P set was still refused, rc 2. A record that is a symlink to the tree's resolves to the tree's, so it gives the same answer. Steps are compared field by field (`Step` and `Seal` are frozen dataclasses), and the record holds nothing else. Caveat: no test guards the "as it closed" half (new S-1). |
| S2 SHOULD-FIX: two directories of one set closed, and the seal kept only the last | **fixed** | `scorer.py::close` refuses a `label_set` it has already sealed. The same directory passed twice, or a symlink to it, is refused earlier by `read_label_sets` ("labelled in two sets"), and again here if its labels file is empty. A set split some other way can't get past the set names: `_BATCH_SET` takes only two-digit batches, so `P-b1` can't alias `P-b01`, and `sets != every` refuses any extra name. Since every candidate must be labelled (`left`), the one directory per set holds all of that set's labels. Mutation A3 went red. |
| N1 NIT: every `--check` output names the record's absolute path | **fixed** for the case it reported (no flag: P4 `"plain"` and `--check` both carry no key). Residual, new NIT N-a. | |
| N2 NIT: O189's owner-ruled sentence edited to v2 unmarked; a line past the wrap | **fixed** | Ruling (1) says `specgen1c-closed` v1 again, byte for byte as the record first read at 2b8df1a, apart from the rewrap. v2 now appears only in the author-marked "How (1) is held". The body's lines are at most 120 characters; the one longer line is the frontmatter `title:`. The index is regenerated. |
| N3 observations (the mini's clone reads its own record; a stale label page can overwrite a sealed `labels.jsonl`) | **rejected** as defects | Both fail safe on the tree. An overwritten sealed file makes `check_labels` refuse the step (P1's path and the existing relabel test), and a stale record on the mini only wastes compute. The owner note ("keep a copy of each sealed `labels.jsonl`") lives only in the fold table. Worth putting in the hand-off note. |
| D2 NIT: `scrollIntoView` may scroll the page | **deferred** | Trigger: the owner's first look at a real panel, when P closes. It is cosmetic and needs a real page to judge. The code is unchanged. |
| D3 NIT: `primR` copies the template's rule, pinned to nothing | **deferred** | Trigger: the node-in-the-gate branch (O192 (1)), which first runs the page's script. The code is unchanged. |

## Mutations (each applied alone, full spike suite, all tiers)

| Mutation | Result | Red tests |
|---|---|---|
| A1 (author's): the `check_no_weaker` call removed | RED | `test_a_named_record_may_close_more_than_the_trees_never_less` |
| A2 (author's): its comparison made `if False` | RED | same |
| A3 (author's): the one-directory refusal made `if False` | RED | `test_a_step_closes_on_one_directory_per_set` |
| A4 (author's): `_with_out`'s tree check made `if True` | RED | `test_check_hands_its_children_the_record_it_reads_and_a_chosen_record_is_named` |
| X1 (mine): the comparison made `if step not in given.steps` (names only) | **GREEN** | none, see S-1 |
| X2 (mine): `closed_record` resolved again (`str(Path(...).resolve())`) | **GREEN** | none, see N-c |
| X3 (mine): `_with_out` made `if False` (never hands the record on) | RED | the `--check` test |

The author's claim of "4 of 4 red" is reproduced.

## The fold's claims against the code

- "A named record must keep every step the tree's record closed, as it closed; it may close more, never less": true
  on the code (P1 refused, P2 accepted and harmless), but only the "never less" half is tested (S-1).
- "`scorer.close` refuses a set in two label directories": true (S2 above).
- "`_with_out` hands the children a record only when it isn't the tree's, and the output names it as given": the
  first half is true. The second half holds for plain runs only. Under `--check` the parent hands its children the
  resolved path, so the output names the absolute path (N-a).
- The O189 text: accurate against the code. "A set is scored only as sealed" now holds with the flag as well.

## New findings

### SHOULD-FIX S-1. `closed.py::check_no_weaker`: the "as it closed" half has no test, so dropping it stays green.

Mutation X1 replaces `given.steps.get(step) != st` with `step not in given.steps`, which compares step names only.
The whole suite passes. `test_a_named_record_may_close_more_than_the_trees_never_less` only names an empty record,
and that fails both versions.

Failure scenario: a refactor reduces the check to `is_closed`. P closes on the owner's labels. A stale label page
then overwrites `labels.jsonl` with other labels, and someone writes a record that closes P with the new file's
seal (P1). On the real code that record is refused, rc 2. Under X1 it is read, `check_labels` passes, and the
changed labels are scored with exit 0. That is S1's own scenario, reached by a record that is "not weaker" by name.
The fix is one assertion: P1 as a test (`d3probe/.../test_d3probe.py::test_p1_same_step_other_seal`; verified:
it passes on ef378c5 and goes red under X1).

### SHOULD-FIX S-2 (outside the diff; raised because it is imminent). `tests/test_specgen1c_scorer_check.py::test_a_run_set_scores_and_draws_alike_under_two_hash_seeds` reads the tree's record, so the gate goes red once the owner closes P.

The test's scorer subprocesses have no monkeypatch and no `--closed-record`, so they read
`spikes/specgen1c/state/closed.yaml`. The conftest promises the opposite: "a step the owner closes doesn't turn the
runner's tests red."

Reproduced: I wrote a valid v2 record closing P into the export's tree record and ran the suite. Result: 1 failed,
806 passed. The `--draw` child exits 2 ("set P-b01: step P's labels closed"). The gate runs this directory
(`testpaths`) under `MAXIM_OVERDRIVE_ALL_TIERS=1`. Step P is the next real close (O192), so after it every branch's
gate goes red.

This predates fold 3, but fold 3 closes the obvious fix. Before it, the test could have passed `--closed-record
<tmp empty record>`. Now `check_no_weaker` refuses that once the tree closes P. The fix has to give the subprocess
a tree whose record is its own, or pass a record that closes what the tree closes, and not a weaker one.

### NIT N-a. `scorer.py::_with_out` and `main`: with a named record, `--check` still writes the absolute path, and naming the tree's record splits the two modes.

P4, measured:
- `--check --closed-record <tmp>/named.yaml` writes `"closed_record": "<tmp>/named.yaml"`, the absolute path. In a
  worktree that is under `<home>`, so it is N1's `lint_paths` problem again, for anyone who names a record.
- `--closed-record specgen1c/state/closed.yaml` writes the key in a plain run and leaves it out under `--check`, so
  the same arguments give two different output digests.
- P5: a relative name is written as given (`"rec.yaml"`), which says that a record was named but not which one.

A failure scenario needs a committed `--check` result with a named record, which is unlikely. Possible fix
(unverified): record the named record's digest rather than its path, the same in both modes.

### NIT N-b. `scorer.py::main` (`--close` with `--closed-record`): the close goes into the side file, and the run reports it closed with exit 0.

P3: `--close P --closed-record <copy>` exits 0 and writes `"closed": {"P": ["P-b01"]}`. The copy now closes P, but
`TREE` doesn't. The runner (`check_open`, reading the tree's record) still takes P batches, and the panel still
hides P. This fails safe for blindness, but an operator reading "closed" is wrong, and fold 3's new help text
("closing at least what the tree's ... does") invites naming a record. Delta 2 listed this route under S1, and the
fold didn't address it. Possible fix (unverified): `parse_args` refuses `--close` with `--closed-record`.

### NIT N-c. `test_specgen1c_scorer.py::test_check_hands_its_children_the_record_it_reads_and_a_chosen_record_is_named`: "named as given" isn't held.

Mutation X2, resolving the path again, stays green, because pytest's `tmp_path` is already absolute and resolved,
so `str(mine) == str(mine.resolve())`. A relative `--closed-record` in the test (P5) would hold the claim.
