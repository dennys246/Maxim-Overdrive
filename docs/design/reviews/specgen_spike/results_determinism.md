# Spec-gen stage 1 results: Determinism and replay review

**Verdict: no BLOCKER.** Every committed output I regenerated came back byte for byte. Under the generation engine, the scored verdicts and M3 are unchanged. Four SHOULD-FIX findings, all about the write-up or the records rather than the numbers. The most important one: the `score.py --check` digest quoted in results.md is not the digest of a committed file. It is the dev output **without** `--m3 --m5`, so the check never covered M3 or M5.

## What I ran

All runs used the worktree's `.venv`, from `spikes/specgen/`. Outputs went to `<scratchpad>`. The tree is unchanged (`git status` is the same before and after).

| Run | Result |
|---|---|
| `posthoc.py boxes --runs runs` under `PYTHONHASHSEED=1` and `77` | Both `aeac5230…e2b2`, equal to the committed `posthoc_boxes.json` |
| `posthoc.py slack` under `PYTHONHASHSEED=5` and `9`. Labelling dir from `score.py --labelling-dir` in scratch; an all-"yes" file over the sheet's 218 ids | Both `c0910384…a6cb`, equal to the committed `posthoc_slack.json` |
| `score.py --split heldout --runs runs/*-heldout.jsonl --m3 --m5` | `1b5423e8…a0a`, equal to the committed `heldout_full.json` |
| `score.py --split dev --runs runs/*-dev.jsonl` (no `--m3 --m5`) | `aef1691557…8e4428`, which **is** results.md's `--check` digest. It equals the committed `dev_full.json` minus its `m3` and `m5` keys. The committed `dev_full.json` itself is `f8c8a537…73de` |
| `397e8db`'s `src` and `data` (via `git archive`) put first on `PYTHONPATH`; `score.load` and `score.m3` run on dev and held-out | `recorded_class_disagrees` is 0 on both. `m3` equals the committed `m3` exactly on both splits |

I did not rerun the full dev scoring with `--m3 --m5`. Its non-M3/M5 part reproduces, and its M3 equals what the generation engine gives, but dev M5 was not regenerated.

The slack rerun needed the blind key. I generated `labelling/key/key.jsonl` in scratch and **deleted it after use**, so the owner's blinding isn't exposed through my scratch.

## Findings

### SHOULD-FIX 1: the `--check` digest doesn't cover the committed `dev_full.json`
**Where:** `docs/design/research/specgen_spike/results.md` § "What ran" (Scoring) and § "What this is, and isn't".

The write-up says `score.py --check` ran the dev split in two processes, and that both gave `aef16915…4428`. Then it says the results are "reproducible from the committed records (`score.py --check` passed)". That digest is the plain dev output. The committed `dev_full.json` hashes to `f8c8a537…`, so the check ran without `--m3 --m5`. That leaves out exactly the parts plan §7 calls machine-sensitive (`pow` in cylinder masks, B28) and the burn. `--check` was not run on held-out at all.

Failure scenario: someone tries to reproduce the check as written, with the flags behind the committed file. They get a different digest and conclude the run is not reproducible. Or the reverse: a reader trusts that M3/M5 passed a hash-seed check they never went through.

Fix: rerun `--check` with `--m3 --m5` on both splits, and quote the digests. Each should equal the committed file's `shasum -a 256`. Alternatively, say exactly which flags ran and that M3/M5 were not checked. Either way the claim can then be checked from the tree, because a matching digest is the evidence. That also settles the question about the uncommitted log: the log isn't needed if the quoted digest is the committed file's hash. Today it is not.

### SHOULD-FIX 2: results.md doesn't give the reproduction command or the scoring machine
**Where:** `results.md` § "What ran". The output records are built in `spikes/specgen/score.py::score`.

The write-up gives the commit (`a5cf4bd`) but not:
- the command lines (`--split`, `--runs` globs, `--m3 --m5`);
- the working directory;
- the machine scoring ran on.

Plan §7 promises bit-identical scoring only "on one machine". Across machines it promises only the outcome class (`pow`, BLAS in Vendi). So without the machine, a reader can't tell whether a byte mismatch is a defect or expected. My byte matches on this Mac suggest scoring ran here, but the document doesn't say so.

The output JSON records none of this either: no scoring commit, no spike tree, no flags, no lockfile. Only `m5.engine` records `src_tree` and the golden it matched. Two more gaps:
- The branch changes `score.py` (the rename), so "score.py at `a5cf4bd`" isn't the code that will be committed. The rename doesn't change behaviour, and the byte-for-byte reruns confirm that.
- The slack command needs a labelling dir and an all-"yes" file that aren't in the tree, and results.md doesn't say how to make them. They come from `score.py --split dev --runs runs/*-dev.jsonl --labelling-dir X --out …`, then writing `{"id", "label": "yes"}` for every row of `X/sheet.jsonl`. Making them also creates the blind key, so the owner must not run that step before labelling.

Fix:
- Add a "Reproduce" block with the exact commands, the cwd, the machine, and each output's expected SHA-256.
- Optionally have `score()` record its argv and the spike tree in the output.

### SHOULD-FIX 3: the write-up doesn't show that M3 is independent of the engine change, and M5 is only partly shown
**Where:** `results.md` § "What ran" (Scoring). Read against errata E18 and plan §7.

Scoring on `a5cf4bd` while generation ran on `397e8db` is within plan §7 and E18:
- `score.py::read_run` holds the frozen files and data hashes to the run headers, and `git diff 397e8db a5cf4bd -- data` is empty.
- E18 explicitly has M5 run through the new `Simulation.step`, checked against a golden.
- `c6d4f10:src` and `397e8db:src` are the same tree (`970001b`), so the golden was recorded on the generation engine itself. That's a stronger link than the write-up states, and worth saying.

But between the two commits, `src` changed `grid.py`, `deposit.py`, `heat.py`, `physics.py`, `imagination.py`, `scene.py` and `schema.py` (41 files, +2,429 / −547). The two checks results.md cites cover less than "no number moved" implies:
- **"0 of 25,600 disagree"** re-derives only each sample's final class at the scene offset at 0.1 m (`recorded_class_disagrees`).
- **M3** places specs at the half-cell offset and on a 0.2 m grid, which generation never ran. No recorded check covers it.
- **M5's golden** is six wood specs. Accepted A3 dev specs also use steel (3,498 primitives), concrete (611), drywall (574) and glass (476). E18 already admits this (D8-N1).

My rerun closes the M3 gap: M3 under `397e8db`'s engine equals the committed M3 exactly on both splits. That evidence isn't in the tree. Non-wood M5 stays unchecked: `burn.py` needs `Simulation.step`, which `397e8db` lacks, so it can't be run on the old engine as is.

Fix: state the coverage in results.md. Final verdicts are re-derived. M3 matches the generation engine (cite this check, or add it to `score.py`). M5 is pinned to six wood specs, and a non-wood change between the two engines would pass unseen. M3 and M5 decide nothing, so this is wording, not a blocker.

### SHOULD-FIX 4: the slack shares are Monte Carlo estimates, and k = 1 can be counted exactly
**Where:** `spikes/specgen/posthoc.py::slack`.

The function is deterministic:
- `cand` is `sorted`;
- `random.Random(0)` is consumed in a fixed order (k = 1 to 6, 200 draws each);
- `score.decision` builds a fresh `rng_for(name)` generator on each call (E10), so no state leaks between draws;
- the output is `sort_keys` JSON with int keys.

My two-seed rerun is bit-identical. But the earlier scratch run's different shares show how sensitive the numbers are to which samples are drawn. The headline "k = 2, 0.045" rests on about 9 hits in 200 (standard error about 0.015). k = 1 has only 106 cases and can be enumerated exactly. The write-up says "approximate", which is honest. Still, an exact k = 1 and an exact or larger-sample k = 2 would remove any dependence on the seed and on draw order.

Also, `rnd` is shared across k. Changing `DRAWS` or `MAX_K` therefore changes every later k's draws: the same failure E10 fixed for the bootstraps. NIT-level, but cheap to fix by seeding one generator per k, e.g. `random.Random(k)`.

### NIT 1: hash-seed safety in the new and renamed code
**Where:** `spikes/specgen/posthoc.py::box_faults` and `boxes`; `spikes/specgen/score.py`.

I checked every place where iteration order could depend on `PYTHONHASHSEED`:
- In `box_faults`, `kinds` is a `set[str]`, but it is only `sorted` before joining.
- `Counter.most_common` breaks ties by insertion order, which follows the file's row order, and `json.dump(sort_keys=True)` reorders anyway.
- In `score.py`, the sets are used only for `len`, subset tests or `sorted`. `labelling.py`'s sets hold ints and are used only for membership.

I found no order dependence, and the reruns agree. The rename `_is_good` to `is_good` changes no behaviour: the reruns are byte-identical.

### NIT 2: the run records carry everything plan §7 asks for
**Where:** `spikes/specgen/runs/*.jsonl`, the headers.

Each header has `simcore_commit`, `src_tree`, `spike_tree`, `lockfile`, `data_sha256`, `scene`, `offsets_m`, `frozen`, `engine`, `runtime`, `model`, `arm`, `split` and `machine`. All 16 headers name `397e8db` / `970001b`.

The S-A3 dev resume is visible in `window-S.log`: killed at window close, then "0 samples written" for the finished cells on the next window. E13's duplicate check in `score.py::load` would refuse a doubled (model, arm, prompt, seed), and scoring passed.

## Summary

All four committed score files reproduce byte for byte from the tree on this machine. For `dev_full.json` that means its non-M3/M5 part plus M3 under the generation engine; dev M5 wasn't rerun. The posthoc outputs don't depend on the hash seed. What's missing is in the document: the `--check` digest names the wrong output, and the commands, the machine, the expected hashes and the engine-change coverage aren't written down. Folding SF1–SF3 is document work plus one `--check` rerun per split, with `--m3 --m5`, about 10 minutes each.
