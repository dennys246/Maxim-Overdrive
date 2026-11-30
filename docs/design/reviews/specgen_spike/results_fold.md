# Spec-gen stage 1 results, fold of round 1: the author's claims

These are the author's claims, not statuses (O25); a reviewer sets each status from the tree. Round 1 read the
uncommitted tree of `phase6/specgen-results` on `a5cf4bd` (Executor, Architecture, Wire integrity, Determinism and
replay; `results_*.md`). The fold rewrites `results.md`, rewrites `posthoc.py::slack`, splits `boxes`' retry count,
adds a test, and regenerates `scores/posthoc_*.json`. "Verified" names what the author ran.

**Shared roots.**
1. **The sample count was doubled** (Exec B1, Wire B1, Arch SF1): 12,800, not 25,600.
2. **The `--check` digest was of a different output** (Exec S1, Wire S1, Det SF1, SF2): it ran without `--m3 --m5`.
3. **`slack` couldn't be rerun from the tree** (Exec S4 and its notes, Wire S2, Arch SF4, Det SF4).

| Finding | Where | Author's claim |
|---|---|---|
| Exec B1, Wire B1, Arch SF1 | What ran, M1 bullet | "0 of 12,800 (9,600 dev, 3,200 held-out)"; the per-code breakdown is cited as the Executor's recount, not the scorer's |
| Exec S1, Wire S1, Det SF1 | What ran; Reproduce; What this is | `--check` rerun with `--m3 --m5` on both splits: PASS, digests `f8c8a537…3b73de` and `1b5423e8…f3cb5da0a`, each equal to the committed file's SHA-256. Reproduce gives the commands; "`--check` passed" is removed from What this is. Verified: `shasum -a 256`, check log |
| Det SF2, Arch SF2 | What ran; Reproduce | The machine (the owner's main Mac), the commands, cwd and expected SHA-256s; why `a5cf4bd`; coverage per metric: M1 re-derived, M3 equal on `397e8db` (Det's rerun, cited), M5 golden on generation's tree `970001b`, wood only; M2 and M4 not rerun. Not done: recording argv in the output (optional in Det SF2) |
| Det SF3 | What ran | As Det SF2: coverage stated per metric |
| Arch SF3 | header; Where §6 stands; Post-hoc 1 | The best-case bounds moved under Post-hoc; header says only "Post-hoc" is unregistered; `slack` now emits `best_case` (L, H, Δ, intervals). Verified: `posthoc_slack.json` |
| Exec S4, Wire S2, Arch SF4, Det SF4, Arch NIT 9, Wire N3, N4 | `posthoc.py::slack`; Post-hoc 1 | `slack` builds the all-"yes" labels from the samples (no key, no file, no labelling dir), loads only S-A3 and R-A3, counts k = 1 and 2 exactly (101/106; 368/5,565) and samples k = 3–6 with `numpy.random.default_rng([0, k])` each. The `--labelling-dir`/`--labels` options are gone. Verified: the exact counts equal the Executor's enumeration |
| Exec S2 | M2 and M4 | Dev and held-out ranges given for every M2 flag, the thin fraction and M4. Verified from both JSON files |
| Exec S3 | M2 | (c) is the largest flag for every R cell and S-A1, S-A2; (a) exceeds it in S-A0 and S-A3 |
| Exec S5, Arch SF5 | Post-hoc 2; M1 bullet | "Consistent with an encoding confusion, and equally with a capability limit"; the half-of-min rule called a heuristic; the 219 zero-extent replies noted as unexplained by corner/size; levers called untested candidates; "R's misses are mostly the world's" replaced by counts |
| Wire S3 | M1 table | R-A0 held-out 0.51, R-A2 held-out 0.69 |
| Arch SF6 | Owed | Names this branch's session; adds the lesson owed to the lessons file; says the PR states it. A drafted lesson exists outside the tree (lesson 49, `_durable/rulings_drafts/lessons/`) |
| Exec N1 | Post-hoc 1 | k = 0 is the single best-case evaluation |
| Exec N2 | Post-hoc 1 | "S's labels can't change rule 2" |
| Exec N3 | M1 bullet | The direction: R-A3 held-out 0.924 below dev's 0.936 |
| Exec N4 | M3 | R-A3's two ratios equal to two places; "either offset" |
| Exec N5, Wire N5 | M2 | "On average" |
| Exec N6 | M8 | 12 of 20 M8 items rendered |
| Exec notes, `boxes` | `posthoc.py::boxes`; Post-hoc 2 | The docstring and Post-hoc 2 say it reads recorded codes; "fixed" split as 131 accepted, 19 `too_small`; 475 stay `out_of_range`, 12 `over_budget`. Verified: equals the Executor's recount |
| Exec tests, Arch NIT 9 | `test_spike.py::test_box_faults_counts_inverted_zero_and_size_for_corner_axes` | New test. Proven by five mutations of `box_faults` (half-of-min to strict, to a third; zero-extent test; inverted test; the non-box skip), each red; the first fixture missed the half boundary, so a boundary box was added |
| Wire N1, Arch NIT 7 | M3 and M5 | §6 names `architecture.md`; the Known gaps moved to `known_gaps.md`; the D34 gap named by its lead |
| Wire N2 | What ran | The golden's path |
| Arch NIT 8 | What ran | "Every run file's header"; samples carry weights' hash and runtime |
| Arch NIT 10 | Where §6 stands | Cites §5's composite and E11 instead of restating them |
| Det NIT 1, NIT 2 | none | No change |

**Not folded, put to the owner:** whether to commit the review records now or after labelling. The Executor report
names the five R-A3 samples whose single "no" breaks rule 2 (prompt and seed), which could steer blind labels. The
reviews and this fold stay in `.worktrees/_durable/specgen_reviews/` until the labels are in. (They were committed with the
labels on 2026-11-29; `_durable` paths in these reports are outside the repository.)

## The delta round's fold (the author's claims)

The delta reports are `results_delta_*.md`; their round-1 statuses are the reviewers'. The delta was the last paper
round (stop rule), so the claims below are text corrections that no further round reviews.

| Finding | Where | Author's claim |
|---|---|---|
| ED B1 | M3 table and text | 126 of 683 and 334 of 1,125 specs refused at either offset (191 and 433 refusals); a refused spec counts 0 in the ratio, so the ratio mixes `too_small` with lost thin volume |
| ED SF1 | M2 | "On dev"; held-out S-A3 reverses (0.053 against 0.075) |
| ED N1 | none in the tree | The post-fold check log copied to `_durable/specgen_stage1_score/check_full_m3m5.log` |
| ED N2, AW NIT-D | Reproduce | Post-hoc digests `9776c668…265077`, `40394ed6…37a5e2`; slack's ~12 min; what `--labelling-dir` writes and why it stays out |
| ED N3 | none | No change: both surviving mutations are equivalent or unreachable on the records (the reviewer's reading) |
| ED N4 | `posthoc.py::all_yes`; Post-hoc 1 | The unused `samples` parameter removed (no output changes); "two in 6.6% of choices" |
| AW SF-A | What ran; Post-hoc 2; Owed | The review paths named as where they will be committed; Post-hoc 2 credits the Executor's recount, not `score.py`; Owed commits the reviews after the labels |
| AW SF-B | Owed | The labels, the sheet and its key, with the exact `--labelling-dir … --labels …` command |
| AW SF-C | header | **Put to the owner.** A warning in the header asks the owner to label before reading past M9. Moving the paired counts and Post-hoc 1 out of the tree until labelling is the stronger option. The author told the owner these numbers in the session on 2026-11-28 before this finding, so that exposure has happened |
| AW NIT-C | M3 | The gap's lead quoted |
| AW NIT-E | PR body | Owed with its triggers goes in the PR body at hand-off |
