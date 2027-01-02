# Step P judge, delta 4: executor

Read: `<scratchpad>/fold.patch` (beeb2a89 to the staged tree), `fold-msg.txt`, the staged tree, delta 3's report and
fold table, and the charter. I ran no suite, because the export lacks stage 1b. My probes were greps over
`spikes/specgen1c/runs/panel/`. I did not open, list or search `spikes/specgen1b` or any `.worktrees/` path.

## Status of delta 3's finding (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Exec NIT (delta 3): the report-line check read the loop's leftover `name, t`, so it pinned pack 5 only through `RUNS`'s order, and pack 4's line was not pinned as text | **fixed** | `test_specgen1c_judge_evidence.py::test_the_panel_runs_chains_count_the_overlap_as_o293_records` now stores `said[name] = "\n".join(chains.report(name, t))` inside the loop and asserts both lines by name: `"- faults, of 88 attempts: parts_overlap 174 (in 31 attempts)"` in `said["p4-b3"]` and the 94/239/41 line in `said["p5-b3"]`. Reordering `RUNS` no longer changes what is checked. Both lines match O293's "in 31 of 88 attempts and 41 of 94" (`O293-step-p-drops-pack-5.md:25`). They pass on the committed data. The substring needs `parts_overlap` to lead `most_common()`, and a probe over the `"code"` fields shows it leads clearly in both runs: p4 has 174 against plan_rest 29, and p5 has 239 against 25. The other numbers in each line (88, 31, 94, 41) match the `got` tuple, which the test asserts just above. The guard can fail: if `chains.report` prints `(in {v} attempts)`, the tuple assert still passes, and the p4 line assert then fails with "(in 174 attempts)". That is the mutation the commit claims. |

## Fold claims checked against the diff

- **Commit message.** It says delta 3 set the four delta-2 findings fixed, with 0 BLOCKER, 0 SHOULD-FIX and 1 NIT. That matches the committed delta-3 report. The described fix matches the test hunk. The guard proof is consistent with the code, as shown in the table above. "Test-only change: no code outside the tests moves" holds: the patch touches only the test and two new review documents.
- **Fold table.** The finding, the fold and the "author's claim" label are accurate. It correctly says delta 3 read the delta-2 fold (beeb2a89). The relayed owner's ruling is marked as recorded by the author. I cannot check it from the tree. Its content matches the stop rule in my brief word for word.
- **The added documents.** They use `<scratchpad>`, hold no home paths and are well under the 3,000-word review budget.

## New findings

**Blocking (false claim, broken gate or shipped-behaviour defect): none.**

**Non-blocking, deferred by me:**

1. **NIT, deferred.** `got, said = {}, {}` gives two dicts with no annotations. mypy's `files` doesn't cover `spikes/`, and ruff accepts this, so no gate breaks today. Trigger: if `spikes/` is ever added to mypy's `files`, annotate both dicts then.
2. **NIT, deferred.** The new p4 assert repeats the 88/31 counts already in the tuple, so the two can drift apart only together. That costs nothing as long as O293 stays as it is. Trigger: if O293's cited counts are ever amended, update the tuple and both text lines in the same commit.

## What I checked

- The staged test file, lines 34–47, against the patch.
- `chains.py::report` (lines 158–181): the format string and the `most_common()` order.
- Fault-code counts in both committed runs, by grep.
- O293's text, in the decisions log and in its record file.
- The fold table's description of delta 3 against the committed delta-3 report.
- Ruff's line length (120): no line in the test exceeds it.
- mypy's `files` scope in `pyproject.toml`.

Status: delta 3's NIT is **fixed**. Blocking: **0**. Deferred: 2 NITs, untyped empty dicts (trigger: `spikes/` added to
mypy) and the duplicated 88/31 counts (trigger: an O293 amendment).
