# Spec-gen stage 1 results: Architecture review

Scope: the uncommitted tree in `.worktrees/specgen-score` on `a5cf4bd`, meaning `results.md`, `scores/*.json`, `spikes/specgen/runs/`, `posthoc.py` and the `score.py` rename. I read the charter, plan §5–§7, errata E1–E18, `score.py`, `protocol.classify`, `posthoc.py`, the score outputs, the run headers and logs, and `git diff 397e8db a5cf4bd -- src data`. Nothing in the repository was written.

## Answers to the lens questions, in brief

- **Pre-registered and post-hoc are not cleanly separated.** "Where §6 stands" holds analysis the plan never registered (finding 3). No §6 rule is decided, which is correct. The Post-hoc section leans into the owner's rule-3 choice (finding 5).
- **Scoring on `a5cf4bd`: the choice is sound, but the evidence is narrower than the text claims** (findings 1 and 2).
- **One owner per contract:** mostly OK. The write-up cites §-numbers and errata rather than restating them. The leftovers are NITs.
- **Deferring the known_gaps.md rows to R3 is right.** `known_gaps.md`, the roadmap's Phase rows and the lessons file are all record families (`records_layout.md`, the family table). The Owed list is incomplete and has no owner (finding 6).
- **`posthoc.py` reusing `score.is_good` is the right boundary, not a band-aid.** The alternative was a restated composite that could drift. Every other symbol `posthoc.py` uses (`load`, `decision`, `read_labels`, `Labels`, `SEED`) was already public, and the rename moves no number.
- **Run records: commit them.** Plan §7 makes the committed JSONL the truth. The size is **23,215,342 bytes (22 MB), not ~39 MB**, and gzip takes it to 1,418,951 bytes, so the history cost is about 1.4 MB.
  - **Privacy is clean.** I grepped every file under `runs/` for `/Users/`, `/home/`, `.ts.net`, `100.x.x.x`, `192.168.`, `10.x.x.x.` and the owner's name, with zero hits.
  - The server flags carry the placeholder `<the mini's Tailscale address>`, and Tailscale is already named in tracked docs.
  - The machine is recorded as the generic `mini`.
  - The `window-S.log` line shows `$host:$port` unexpanded, which leaks nothing.
  - Records keep `reasoning_chars`, a count, not the reasoning text.
  - Keeping the model servers' logs and the labelling sheet out of the tree is right. `__pycache__` is gitignored.

## Findings

### SHOULD-FIX 1: `results.md` § What ran, "0 of 25,600 disagree": the count is doubled

- **Failure scenario:** a reader takes 25,600 as the number of verdicts re-derived, but the corpus holds 12,800 samples (plan §4 says 12,800). This line is the main evidence for scoring on `a5cf4bd`, and a wrong number there invites doubt about the rest.
- **What I checked:**
  - `score.load` builds one `Sample` per record.
  - `from_record` classifies only `attempts[-1]`, once.
  - `m1.recorded_class_disagrees` is 0 in both `dev_full.json` (9,600 samples) and `heldout_full.json` (3,200).
  - The run files hold 12,800 sample rows in all.
- **Fix:** "0 of 12,800 (9,600 dev, 3,200 held-out), last attempts only". Verified by counting rows.
- **Related:** the post-hoc numbers for first attempts and retries ("fixed 150 of 637") read the *recorded* codes from `397e8db`, not re-derived ones. Say so.

### SHOULD-FIX 2: `results.md` § What ran, Scoring: why `a5cf4bd`, and what the evidence does not cover

- **Failure scenario:** M3's volume ratios go to `known_gaps.md` as the D34 gap "measured on generated objects". Nothing ties them to the generation engine.
  - Class agreement covers only M1's class.
  - M5's golden covers six wood specs (E18 admits this).
  - M2(c) and M3 run `place`'s voxelizer on `a5cf4bd`, and the diff from `397e8db` is 41 files under `src/`, including `grid.py` (169 lines), a new `core/geometry.py`, `scene.py` and `topology.py`.
- **What I checked:** the diffs to `scene.py`, `topology.py` and `imagination.py` look like a module move (`Mask`, `MAX_LENGTH_M` and `whole_micrometres` into `geometry.py`) plus comment edits, so I expect the numbers to be the same. That is not verified.
  - The write-up never says *why* it scored on `a5cf4bd`. E18 permits a later engine for M5 under its golden. Nothing in the plan or errata names the scoring engine for M1–M4.
  - The scores record only `src_tree f52d5a8`, which I confirmed is `a5cf4bd:src`.
  - The scoring machine isn't named, although §7 promises only the outcome class across machines.
- **Fix:**
  - State the reason.
  - State that verdict agreement covers M1 classes and the golden covers M5, and that M2–M4 and M3 are measured on `a5cf4bd`'s engine. That is the right engine for a known-gap row anyway.
  - Name the machine.
  - Optionally, rerun M3 for S-A3 and R-A3 in a `397e8db` worktree and report the difference. Unverified; cost unknown.

### SHOULD-FIX 3: `results.md` header and § Where §6 stands: unregistered analysis sits outside "Post-hoc", and its numbers are in no output

- **Failure scenario:** the header says "Everything here except 'Post-hoc' was defined there before any measurement". The plan never registered the best case with every render labelled "yes" (L 0.525 [0.417, 0.633], H 0.883 [0.808, 0.942], Δ 0.358 [0.233, 0.475]).
  - A reader takes "Rule 1 can't hold, whatever the labels" as a pre-registered result.
  - Grepping `scores/*.json` for 0.525, 0.883 and 0.358 finds none of them. `posthoc_slack.json` holds only the shares of draws in which rule 2 holds, so these figures can't be traced to any committed output.
- **Fix:**
  - Label the all-yes bound as post-hoc arithmetic on §6's rules, or move it under Post-hoc.
  - Have `posthoc.py slack` emit the k = 0 `decision()` result (L, H, Δ with intervals) into `posthoc_slack.json`. Unverified.

### SHOULD-FIX 4: `spikes/specgen/posthoc.py::slack` can't be rerun from the tree

- **Failure scenario:** § What this is says the results are "reproducible from the committed records". `slack` needs `--labelling-dir`, whose `key/key.jsonl` `score.read_labels` reads, and an `<all-yes.jsonl>`. Neither is committed, and the write-up doesn't say how they were made. A reviewer can't regenerate `posthoc_slack.json`.
- **Fix:** build the all-yes labels in memory from `labelling.draw(...)` and the samples. That needs no sheet key and no file, and it also keeps the blinding key out of the post-hoc path. Unverified. As a fallback, document the two commands that produced the inputs.

### SHOULD-FIX 5: `results.md` § Post-hoc, the "representation failure, not a capability one" paragraph and its levers

- **Failure scenario:** the paragraph states a cause that no arm tested, and frames the levers as ones that "need no training". Plan §6 rule 3 leaves the next step to the owner ("A larger model or spec v1 may need to come first"). The write-up pre-ranks that choice before the labels exist, which is close to deciding what §6 reserves.
- **The evidence fits both readings:**
  - The 584 of 638 inverted axes with max at most half of min fit a size-for-corner confusion.
  - R, the larger model, also emits zero-extent boxes (30 of its 40 `out_of_range`).
  - The retries fixed only 150 of 637 under code-only feedback. That is equally consistent with a capability limit.
- **Fix:** phrase it as a finding. "The faults are consistent with an encoding confusion; untested candidates for a new plan: …". Drop "not a capability one". The M1 section's interpretive lines are milder but of the same kind: "R's misses are mostly the world's" and "D34's … contract is what decides how these objects behave". Either keep them strictly descriptive or move them to Post-hoc.

### SHOULD-FIX 6: `results.md` § Owed is incomplete and has no owner

- **Failure scenario:** R3 merges, nobody in particular is on the hook, and the rows never land.
  - The deferral lives only in `results.md`, and neither the step 4 brief nor the roadmap points at it (both are frozen or another session's).
  - The work also teaches lessons that CLAUDE.md says go in `docs/lessons_maxim_in_games.md` in the same commit:
    - feedback that names only the code doesn't let the generator localise its error;
    - S and R fail in different classes;
    - the best case for P has only 0.008 of slack.
  - The spike already has entries there (line 490 on). That file is a record family too, so it is frozen like `known_gaps.md`. The Owed list doesn't mention it.
- **Fix:** add the lessons entry to "After R3 merges". Name who does it, for example "this branch's follow-up session, at R3's merge". Say in the PR body that this is an owed write to frozen records.

### NIT 7: `results.md` § M3 and M5 and § Owed, "(§6's last line)"

- **Failure scenario:** plan §6's last line says `docs/architecture.md`, while the write-up says `docs/known_gaps.md` and cites that same line. A reader sees a contradiction.
- **Fix:** add "(architecture.md:51 moved Known gaps to `known_gaps.md` on 2026-11-22)". Verified against `architecture.md:51`.

### NIT 8: `results.md` § What ran, "Every sample's header records it"

- **Failure scenario:** a reader expects each sample to carry the provenance. In fact `simcore_commit`, the data digests and the frozen hashes are in the 16 per-file headers. Samples carry only the weights' hash, the runtime and the machine.
- **Fix:** "Every run file's header".

### NIT 9: `spikes/specgen/posthoc.py`, the RNG and tests

- `slack` draws every k from one `random.Random(0)` stream, so the share at k = 2 depends on the draws made at k = 1. This is the coupling E10 removed from scoring with per-statistic generators.
- At k = 1 there are only 106 choices, so the exact share can be enumerated, and "approximate at k = 1" would go away. Unverified.
- `box_faults` has no test in `test_spike.py`, though its counts are quoted. A three-box fixture would hold it. Unverified.

### NIT 10: one owner, small restatements

- § Where §6 stands restates §5's composite ("passes M1, isn't degenerate, labelled yes") and E11's 320-item arithmetic.
- **Fix:** cite §5 and E11 instead.

## Not findings, checked

- **The S-A3 resume:** `score.load` refuses a key that appears twice, and completeness shows 0 missing in all 16 cells.
- **M5's engine check:** the output records `matches: c6d4f10` and `src_tree f52d5a8` in both splits, as E18 requires.
- **Data:** `score.py` refuses a run whose data digests changed since generation, so the unchanged data is checked, not assumed.
- **`results.md` length:** 1,850 words, within budget.

Proposed fixes 1, 7 and 8 are verified against the tree. Proposed fixes 2 (the rerun), 3, 4, 5, 6 and 9 are unverified.
