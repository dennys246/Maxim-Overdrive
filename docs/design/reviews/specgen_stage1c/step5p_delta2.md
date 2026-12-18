# Delta round 2: stage 1c step 5 panel page, fold 2 (afdaaa2, on 1978d7a)

Reader: delta-2 reviewer (Executor, Architecture, Trust boundary). Export: `<scratchpad>/panel/review/delta2`, a
`git archive` of afdaaa2. I made it a throwaway git repository so the `--check` test could run; nothing else changed.

**Summary: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT. D1 fixed. D2 and D3 open.** Both D1 routes are closed on the shipped CLI
paths: I reproduced each one end to end and got a refusal at every step. All 7 of the author's mutations went RED. I
found no third route that gets around the record by accident. There are two narrower holes. First, `--closed-record`
is an ordinary CLI flag, and with it the scorer drops every O189 guard (scoring labels relabelled after the panel
exits 0). Second, a close given two directories of one set seals only the last one. A third finding is that every
`--check` output now carries an absolute record path.

## What I ran

- **The spike suite at every tier, from the export:** 804 passed, 1 failed. The failure was
  `test_specgen1c_scorer_check.py::test_a_run_set_scores_and_draws_alike_under_two_hash_seeds`, and it is
  environmental: `git status` fails in a non-repository archive. After I made the export a repository and committed
  it, that test passed. That makes 805 of 805.
- **Ruff on the 7 changed Python files:** clean. I didn't run mypy.
- **All 7 of the author's mutations, re-run** (`mut2.py` with the venv path changed and my probe files ignored), each
  across the whole spike suite. All 7 went RED (table below). The export was clean afterwards.
- **Probes** (`spikes/specgen1c/tests/test_delta2_probe.py` and `test_delta2_check.py`, in the export only). They use
  real fixture runs: p4-b3 and p5-b3 on P batch 1, a third pipeline X (`p5-t2`, step P) on batch 1, and panel runs of
  all three. Each step goes through `scorer.main`, `labelpage.main` and `panelpage.main`:
  - **Route 1.** I drew from p4 and p5, labelled every item `yes`, and ran `--close P` (exit 0). Then:
    - The panel built from p4 and p5's panel runs returned 0. Panel-run digests equal batch-run digests end to end;
      no fold test checks this, because the panel tests use a hand-built record.
    - The panel with X added returned 2 ("the step closed without it").
    - The draw from all three runs returned 2.
    - Scoring all three runs returned 2 ("pipeline …: step P closed without it").
    - Scoring X's run alone returned 2.
  - **Route 2.** After the close:
    - The redraw returned 2.
    - `labelpage.main` on the closed set's directory returned 2.
    - Relabelling the sealed directory to `not_yes` and scoring it returned 2 ("not the draw and labels step P
      closed on").
  - **`--closed-record` (third route, S1 below).**
  - **Two directories of one set at close (S2 below).**
  - **`--check` output (N1 below).**

## Status of delta 1's findings (set from the tree)

| Finding | Status | Why |
|---|---|---|
| D1 BLOCKER: the record names sets, not evidence (route 1: a third pipeline; route 2: a redraw or relabel) | **fixed** | `specgen1c-closed` v2 holds sorted pipeline digests and a per-set `Seal(draw, labels sha256)`. The draw is the key rows' digest (`labels.read_key` checks it), so it covers what scoring reads: the key's id-to-sample map plus the exact bytes of `labels.jsonl`. Route 1 is refused at the panel (`panelpage.columns` membership), the draw (`check_unlabelled`) and scoring (`check_runs`). Route 2 is refused at the draw, the label page and scoring (`check_labels`). Both were reproduced end to end through the three CLIs, and the guards' mutations went RED. The only residual is S1, a deliberate flag, not the accidental path D1 described. |
| D2 NIT: `scrollIntoView({block: "nearest"})` scrolls the page vertically | **open** | Unchanged in `panelpage.py::substitutions`. The fold table says "not folded" and gives no reason or trigger, so it can't count as deferred. |
| D3 NIT: `primR` copies the template's radius rule, pinned to nothing | **open** | Unchanged. No reason or trigger given. S6 (O192 (1), the node gate branch) would be a natural trigger if the author defers it. |

## Mutations re-run (the fold table's 7; each broken alone, full spike suite)

| Mutation | Result | Tests that went red |
|---|---|---|
| `check_runs` batch refusal → `if False` | RED | `…used_only_as_it_closed`, `…batch_it_didnt_close_on_are_refused` |
| `check_runs` pipeline refusal → `for p in []` | RED | same two |
| `check_labels` seal comparison → `False` | RED | `…used_only_as_it_closed`, `…closes_on_its_labelled_batches_once_and_only_then` |
| `check_unlabelled` in `scorer.draw` → `pass` | RED | `…closes_on_its_labelled_batches_once_and_only_then` |
| `check_unlabelled` in `labelpage.build` → `pass` | RED | `test_a_closed_steps_set_gets_no_page` |
| `panelpage.columns` membership → `if False` | RED | `test_only_closed_steps_arms_show_…` |
| `_with_out`'s `--closed-record` → `pass` | RED | `test_check_hands_its_children_the_record_…` (an argv assertion only: no test runs `--check` against a closed record) |

The fold table's "7 of 7 red" claim holds.

## The fold table's and O189's claims against the code

- **"Route 1: `check_runs` … refuses a batch or pipeline the step closed without, and `panelpage.columns` shows no
  such pipeline":** backed, and reproduced.
- **"Route 2: `check_unlabelled` in `scorer.draw` and `labelpage.build` refuses any set of a closed step, and
  `check_labels` … scores a set only as sealed":** backed when `--closed-record` is absent. With the flag it doesn't
  hold (S1).
- **"`--check` hands its children the parent's record":** backed. Side effect: N1.
- **O189's "How (1) is held":** accurate, with the S1 qualification: "a set is scored only as sealed" holds only on
  the default record. The correction-first paragraph in the fold table is accurate.
- **O189's ruling text still says "writes the step and its sets into … record (`specgen1c-closed` v2)":** the
  author changed the version inside the owner-ruled sentence. See N2.

## New findings

### SHOULD-FIX S1. `scorer.py::main` and `parse_args` (`--closed-record`): one ordinary flag switches off every scorer-side O189 guard, and the labels it lets in are scored with exit 0.

`--closed-record PATH` is a public option ("the closed record to read (O189)"). It exists so that `--check`'s
children read the parent's record. Any operator can pass it, though, and `main` rebinds `closed.CLOSED` for the
whole process. All of these then read the other file: `check_runs`, `check_labels`, `check_unlabelled` in the draw,
and `--close`, which writes the close into the other file.

**Failure scenario, reproduced** (`test_route3_closed_record_flag`):
1. Step P closes on p4 and p5.
2. The owner sees the panel.
3. The owner reopens the label page HTML built before the close. That page knows nothing of closure, so it can be
   used again. The owner relabels every item `not_yes` and the export overwrites `labels.jsonl`.
4. `scorer --runs <p4,p5> --labels <set> --closed-record empty.yaml` exits 0 and reports
   `not_yes: {placement: 6}` per arm, replacing the sealed all-`yes`.

Any `steps: {}` v2 file works as `empty.yaml`. `git show afdaaa2:spikes/specgen1c/state/closed.yaml` is one.

The same flag also allows a draw of X's 20 items under `P-b01` (exit 0). That draw is harmless only because
`labelpage.build` reads the tree's record and refuses it.

The output names `closed_record`, so this isn't silent. But it is exactly the "labels after the panel, scored" case
O189 and the fold claim to close, and it is reachable by passing one flag. Its only legitimate caller is `_with_out`.

Fix direction (unverified): hide the flag from ordinary use, or pass the record to the children some other way.

### SHOULD-FIX S2. `scorer.py::close`: two label directories of one set close successfully, but the seal keeps only the last; the closed step can then never be scored whole.

`close` builds `seals[key.label_set]` in a loop over `args.labels`, so a second directory of the same set
overwrites the first. `read_label_sets` accepts both directories when their labels are disjoint. Their keys are
equal because they come from the same draw. The "every candidate labelled" check runs over the union.

**Reproduced** (`test_two_dirs_of_one_set_at_close`):
1. A is drawn, and B is a copy of A.
2. Half the ids are labelled in A and half in B.
3. `--close P --labels A B` exits 0.
4. Afterwards:
   - `--labels A B` is refused: A doesn't match the seal.
   - `--labels B` scores with `unlabelled_candidates: 3` per arm and `c1: 0.15`.
   - The candidates labelled in A are lost for good.

This opens no bias route. But the record claims a complete close on labels it can't reproduce. Two sittings in two
directories is a plausible way to label a 12–60 item set. Refusing a second directory of the same set at close would
make the seal match what the close checked.

### NIT N1. `scorer.py::_with_out` and `main`: every `--check` output now holds the record's absolute path.

`_with_out` always passes `--closed-record <abs>`, and `main` then writes `result["closed_record"]`. So a `--check`
output carries a key a plain run doesn't, holding an absolute path, even when the operator passed no flag.
Reproduced: the check test's `r.json` held `…/spikes/specgen1c/state/closed.yaml`.

In a worktree that path is under `<home>`. Stage 1b committed its scorer outputs (`spikes/specgen1b/scores/`).
If a stage 1c `--check` result (brief §9's mode) is committed the same way, `lint_paths` refuses it, and the
operator is pushed toward hand-editing an evidence file.

There is a second problem: "named, so the choice is never unseen" now names a choice nobody made. The fix could be
to name the record only when the operator chose it, or to name it relative to the tree.

### NIT N2. O189's owner-ruled sentence was edited in place (v1 → v2).

The ruling's own clause (1) now reads `specgen1c-closed` v2 and still says the record holds "the step and its sets".
v2 is the author's change, from the delta, and v2 also holds pipelines. The "How (1) is held" paragraph is marked
as the author's, but the edit to the ruled sentence isn't.

Two small text points also go here:
- The sentence "the scorer closes a step only when every batch run of it is complete" overstates the check. It
  covers only the runs given, though under v2 any run not given is void, so the effect holds.
- One line of the record now runs past the file's wrap width.

### NIT N3 (observation, no code change asked). The guards depend on which record each machine reads.

O192 runs step P's batches on the mini, and the panel is likely built elsewhere. The runner's `check_open` reads
the mini clone's `state/closed.yaml`. Until the close commit reaches that clone, the mini runs further P batches. The
scorer would refuse them wherever the record is present (`check_runs`, batch not closed on), so they are wasted
compute rather than a bias.

Separately, the stale pre-close label page can still overwrite a sealed `labels.jsonl`. Scoring then refuses the
step permanently, which is fail-safe, but nothing recovers it except the original bytes. Keep a copy of each sealed
labels file.

## Nothing found

- The labels digest covers what scoring reads: the key through `draw`, which `read_key` checks is its rows' digest,
  and the labels through the file's SHA-256. The labels header's draw must equal the key's.
- A hand-edited record is still possible, but it is now a visible diff of digests in a committed file. That is the
  same trust as code.
- `read_closed` refuses every malformed shape I tried, and the fold's 16 parametrised refusals cover v1, empty or
  unsorted pipelines, a set of another step, and missing or extra keys. `close` re-validates its input through the
  same `_seal`, `_pipelines` and `_sets`.
- A pipeline's digest includes its step, so a closed digest can't reappear at another step. A later step's sets are
  held by their own step's record. Batch-order sorting is safe up to `max_batches: 10` (`b10` sorts after `b09`).
- `check_runs` is skipped for panel runs, which is correct: they are counted only, and the panel page holds
  membership.
