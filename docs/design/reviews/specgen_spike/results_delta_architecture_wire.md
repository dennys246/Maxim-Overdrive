# Spec-gen stage 1 results: delta review, Architecture and Wire

Scope: the uncommitted fold in `.worktrees/specgen-score` (`phase6/specgen-results` on `a5cf4bd`). Nothing in the repository was written; my only outputs were two scratch files under `<scratchpad>/delta_aw/`.

**Verdict:** every round-1 Architecture and Wire finding is fixed in the tree. One residual remains: the PR-body half of Arch SF6 can't be checked until a PR exists. The fold adds three new SHOULD-FIX and three NITs, and no BLOCKER.

## What I ran

- `shasum -a 256 scores/*.json`. The Reproduce block's prefixes `f8c8a537…3b73de` and `1b5423e8…f3cb5da0a` equal the full digests of `dev_full.json` and `heldout_full.json`.
- `git rev-parse c6d4f10:src 397e8db:src a5cf4bd:src`. The first two are both `970001b8…`, and the third is `f52d5a8b…`. Both of the fold's claims hold.
- `posthoc.py boxes --runs runs` and `posthoc.py slack --runs runs`, run from `spikes/specgen/`. Both outputs are **byte-identical** to the committed `posthoc_boxes.json` and `posthoc_slack.json`. `slack` took 12 minutes.
- `pytest test_spike.py -k box_faults`: passes.
- Every M1 table cell, every Post-hoc 1 figure (against `best_case` and `rule_2_holds`) and every Post-hoc 2 figure (against `boxes`) matches its JSON.
- Other links and pointers:
  - `architecture.md:51` points to `known_gaps.md`.
  - `known_gaps.md:85` has the lead "Whether an imagined object fits in the world can depend on the rig" and cites D34.
  - "Fires don't consume fuel" is `known_gaps.md:21`.
  - Plan §6's last line names `architecture.md`.
  - E18 says what the Scoring bullet attributes to it.
  - The golden's path resolves.
  - Both window logs exist under `runs/`, and nothing there is gitignored.
- Privacy grep of the new files: no hits.
- `results.md` is 2,241 words.
- I did **not** rerun `score.py --check` with `--m3 --m5`. The claim that it printed the committed digests twice rests on the author's run on the owner's Mac.

## Round-1 statuses (reviewer-set, O25)

| Finding | Status | Reason, read from the tree |
|---|---|---|
| Arch SF1 / Wire B1 (25,600) | fixed | "0 of 12,800 (9,600 dev, 3,200 held-out)". `recorded_class_disagrees` is 0 in both JSON files. Post-hoc 2 now says it reads the recorded codes. |
| Arch SF2 (why `a5cf4bd`, coverage) | fixed | The text gives the reason, names the machine, and states per metric what ties the engines: M1 re-derived, M3 via the Determinism rerun, M5's golden on `970001b`, and M2 and M4 "not rerun". The M3 evidence sits out of the tree (new SF-A). |
| Arch SF3 (unregistered bounds outside Post-hoc) | fixed | The header now says "Post-hoc" was not pre-registered. The best case sits under Post-hoc 1, and `slack` emits `best_case`, which matches the text. |
| Arch SF4 / Wire S2 (`slack` not rerunnable) | fixed | `all_yes` builds the labels from the draws, reads no key and takes no file. My rerun is byte-identical. |
| Wire S1 (`--check` digest of a different output) | fixed | Reproduce gives the flags, and the quoted digests are the committed files' SHA-256. "`--check` passed" is gone from What this is. The rerun is not independently verified (see above). |
| Arch SF5 (causal claim) | fixed | "Consistent with … and equally with a capability limit"; the levers are "untested candidates". "Mostly the world's" and the D34 "decides" line are gone, and the M1 bullet now gives counts. |
| Arch SF6 (Owed unowned, lesson missing) | fixed in the tree; PR part open | It names "this branch's session" and the lesson. "The PR says so" can't be checked until the PR exists. |
| Wire S3 (misrounding) | fixed | R-A0 held-out is 0.51 and R-A2 held-out is 0.69. |
| Arch NIT 7 / Wire N1 | fixed | The text says §6 names `architecture.md` and the gaps moved, and names the gap by its lead. The new sentence is garbled (NIT-C). |
| Arch NIT 8 | fixed | "Every run file's header". |
| Arch NIT 9 / Wire N4 | fixed | k = 1 and 2 are exact. k ≥ 3 uses `default_rng([SEED, k])`. `box_faults` has a test. |
| Arch NIT 10 | fixed | Cites §5's composite and E11. |
| Wire N2 | fixed | Full path to the golden. |
| Wire N3 | fixed | The options are removed. `--runs` is required. |
| Wire N5 | fixed | "On average". |

## New findings

### SHOULD-FIX A: `results.md` § What ran (M1, M3 bullets) and § Post-hoc 2: evidence cited to review records that aren't in the tree, and Owed never commits them

- **Failure scenario:** two of the three ties between the scoring engine and generation's engine, "the per-code breakdown also matches in every cell (Executor review…)" and "the Determinism review reran M3 on `397e8db`'s `src` and `data`", cite records held in `_durable/`. They are held there on purpose, until labelling.
  - No path is given. No committed output carries either comparison: `score.py` emits only the class-level `recorded_class_disagrees`, and stores no per-code comparison.
  - § Owed "After the labels" doesn't list committing the reviews.
  - If nobody remembers, the citations stay unresolvable for good.
- Post-hoc 2's "which `score.py` re-derived with the same per-code breakdown" credits `score.py` with a comparison the Executor made.
- **Fix:**
  - Add "commit the round-1 reports, the fold and this delta" to "After the labels", with their destination path.
  - Name the reviews' eventual paths in the citations.
  - Attribute the per-code match to the Executor's recount in Post-hoc 2 as well.
- Unverified.

### SHOULD-FIX B: `results.md` § Owed, "After the labels": the key isn't named, so §6 can't be rerun from the tree

- **Failure scenario:** "commit them and the sheet, rerun `score.py --labels`". But `score.read_labels` joins the labels through `<labelling-dir>/key/key.jsonl`, and `--labels` needs `--labelling-dir`.
  - If the sheet goes in without `key/`, the committed §6 decision can't be regenerated. That is the same reproducibility class as round-1 Wire S2.
  - Plan §7 says only that labels are committed as their own file.
- **Fix:**
  - Say "the labels, the sheet and its key".
  - Give the exact `score.py … --labelling-dir … --labels …` command that Reproduce will carry.
- Verified by reading `score.py::read_labels` and `score.py::main`.

### SHOULD-FIX C: `results.md` § Where §6 stands and § Post-hoc 1: the blinding guard is a reading instruction placed after the numbers it guards

- **What holds:**
  - The fold keeps the review records out of the tree.
  - `slack` reports counts only.
  - The sheet is blind to model and arm (`labelling.py`, anonymous ids).
  - Nothing in results.md identifies a sample.
- **Failure scenario:** the owner reads results.md before labelling. "Where §6 stands" gives R-A3's 106 of 120 non-degenerate passes, and does so before its own "Read Post-hoc 1 after labelling" line.
  - With plan §6's P = 0.8, those counts alone show the outcome has almost no margin.
  - Post-hoc 1 then states it outright: rule 1 is out, and two non-"yes" labels among R's renders almost always end rule 2. It also gives a count of the samples where a single "no" is fatal.
  - The header (line 3) carries no warning.
  - An owner who knows that the next "no" probably flips stage 2 into rule 3 has a reason to be lenient on renders that look good, and those are disproportionately R's. That is motivated labelling, even though it is blind to model.
- **This is a design choice for the owner, not a defect I can fix by wording.** Options:
  - The owner labels before opening results.md.
  - The paired-set counts and Post-hoc 1 land after the labels, as the review records do.
  - Move the warning into the header, ahead of any paired-set number.
- Unverified.

### NIT-C: `results.md` § M3 and M5, "the Known gap whose lead is that fits in the world can depend on the rig"

- The sentence is garbled.
- Quote the lead instead: "Whether an imagined object fits in the world can depend on the rig" (D34).

### NIT-D: `results.md` § Reproduce

- The `slack` command takes about 12 minutes here. Say so, so a rerun isn't mistaken for a hang.
- "Don't add `--labelling-dir` before labelling: it writes the blind key." The sentence doesn't say where the key would go or why that matters. Say "it writes a sheet and key into the given directory, which must stay out of the tree until labelling".

### NIT-E: `results.md` § Owed, "by this branch's session"

- A session isn't durable. The owner exists only if the PR body and the commit message carry the owed list, which the text promises but can't yet show.
- Name the trigger (R3's merge) in the PR body, and check it there at hand-off.

## Pre-registered and post-hoc, one owner

- Pre-registered and post-hoc are now cleanly separated.
- The registered sections hold only §5 and §6 quantities, and the interpretation lives under Post-hoc.
- No new restatement of a plan contract.
