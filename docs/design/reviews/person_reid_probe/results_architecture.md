# Architecture review: protocol fidelity and honesty of the record, `7f21055..c2f8ded`

I checked the claims against the committed reader outputs. Scratch script: `<scratchpad>/review_arch/t.py`. Every count I recomputed matches, apart from the items below. The record's weak points are attribution and selective presentation, not arithmetic.

## BLOCKER

**B1. results.md::"The encoding check, joined" and "What this is, and isn't, for #1810" item 2: the attribution is collapsed, and for 16 cells it is wrong.**

Bio S3 designed the check to separate gain, the embedding and the environment: three layers, plus the e=0 and place levels. The write-up reduces all of that to "for 173 of A-world's 189 row 3 cells, what limits recognition is the summed person and environment vector". Item 2 then gives #1810 the claim "Summing person features with environment sensors in one world vector costs identity". The layer columns in `encoding_check_read/attribution.csv` say something else:

| failing row 3 cells | features | ungained embedding | gained (own) |
|---|---|---|---|
| 141 (all 77 of Stage 2, 64 of Stage 3) | fail | fail | fail |
| 15 (Stage 3 `e=0`, σ_w 0.4) + 11 (vendor, σ_w 0.4) | **pass** | **pass** | fail |
| 1 (`e=0`) + 5 (vendor) | pass | fail | fail |

- 141 of the 173 already fail in normalized feature space, before Maxim's encoder. They show that the probe's environment overwhelms the person features: 4 uniform places, every env sensor redrawn per encounter. The notes say this environment "is not a measured scene (review, bio S2)". That is a property of our scenario. It says nothing yet about Maxim's summing.
- The 16 `e=0` failures have **no environment sensors at all**. 15 of them pass on the features and on the ungained embedding, and fail only with the world gain. Counting them under "the summed person and environment vector" is false.
- In 26 cells the only thing that breaks separation is the gain, Maxim's A4 for `world`. That is the most Maxim-specific result the check produced. The write-up never mentions it.

Failure scenario: the #1810 post tells Maxim that its one-vector fusion costs identity. In 141 cells that is our drawn environment. In 26 cells it is the gain, a different decision with a different owner rationale (A4/A5). Maxim would be pushed toward the wrong mechanism, which breaks "name the decision you're arguing against" (CLAUDE.md, Push back on Maxim).

Fix (unverified as prose; the numbers above are verified from the CSV): give the three-way split in the section's table, with plan × layer. Restate item 2 as two findings. First: in this probe's drawn environment, feature space itself fails (ours, conditional on S2). Second: at σ_w 0.4 the world gain alone breaks separation in 26 cells, 15 of them with E = 0. That second one is a candidate question on A4.

**B2. results.md::"Stage 2, online", the first bullet, the Stage 3 "Noise still decides" bullet and #1810 item 3: a by-construction invariance is presented as evidence.**

Row 3 is decided by L-online-ideal against L-encoding. `stage2.py::ideal_labels` doesn't read centroid, `min_delta` or units: it is frozen first prototypes with no cache. The notes say embeddings are equal in physical and normalized units. So the row 3 count must come out the same in every mechanism combination, up to seed noise; the measured split is 5/6/7/7. The write-up turns that into an inference: "spread evenly over centroid and units … so it is the online decision itself, not one mechanism". The P = 500 bullet does the same with "in all four mechanism combinations alike", and #1810 item 3 does it again with "in every mechanism combination alike".

Two more problems follow from this:
- Under "the first row that holds", a row 3 cell never reads Maxim's mechanisms. So "A-person is limited by noise, **not by Maxim's mechanisms**" is unsupported for those 23+3 cells. They say nothing either way about the mechanisms.
- The reader's own note flags a gap that the write-up drops. In running-centroid cells, L-online-ideal "is a different algorithm from L-shipped, not a bound on it, so a row 3 or 4 there can't separate online clustering from the centroid policy" (`stage3_read/levels.json` notes).

Failure scenario: Maxim reads item 3 as a measured mechanism-independence of its EC's failure. It is a property of our stand-in clusterer.

Fix (unverified): state that row 3 is read before any Maxim mechanism, so the mechanism cross can't speak to it. Drop "not by Maxim's mechanisms" and "alike". Keep the σ_w pattern, which is real.

## SHOULD-FIX

**S1. results.md::"Stage 3", "Moved from Stage 2" column: transitions are selected and not labelled.** Checked against `stage3_read/reading.csv` (counterpart_reading → reading):
- N = 4: the column lists "3→1 in 6, 4→1 and 5→1 in 1 each". It omits 5→3 in 4, 6→3 in 1 and 4→3 in 1, that is 6 cells moving down to row 3.
- P = 5: the column lists "3→5 in 6". It omits 5→6 in 10, 3→6, 4→6 and 4→5.
- Name set c: the column lists "5→6 in 6". It omits 5→3 ×2, 4→3 ×2 and 3→4.
- Name set d: the column lists "5→6 in 8". It omits seven other moves, three of them downward (5→3 ×2, 4→3).
- P = 500: it omits 5→6 in 7.

Failure scenario: a reader takes name sets c and d as pure improvements. They also push 5 cells down. That is the post-hoc emphasis the lens checks for. Fix (verified against the CSV): list every transition, or head the column "largest move" and point to `reading.csv` for the rest.

**S2. results.md, every new section: A5 is not reported, which §5 pre-registered.** §5 says: "A gain-on A-person cell at a threshold other than 0.85 is Maxim's A5. It is run and reported, and labelled as contradicting Maxim's recorded finding." `implementation_notes.json` adds: "every A-world row away from 0.85 is the same combination; both are labelled so in the results."
- `a5:person-gained` reads row 6 in `stage2_read`. It isn't in the Stage 2 table, and A5 appears nowhere in results.md.
- The 3 vendor row 5 cells are flagged `gained_pair_above_0.85` in `stage3_vendor_read/reading.csv`. The table shows them in bold with no label.
- The Stage 2 table covers 156 of 161 cells. It leaves out, without saying so, the person centre, both controls, the a5 cell and the twins finding.

Fix (unverified): add the a5 row and a label on the 3 vendor row 5 cells, and say which 5 cells the table leaves out.

**S3. results.md::"Stage 3", the vendor row and the "A-world leaves row 3" bullet: the vendor qualifier from §10 is dropped.** §10 rules that `place=shared` "is the vendor's best case: in #1810's scenario the world channel changes between encounters". The write-up calls it "the vendor case" and puts its row in bold. The qualifier appears only in the reader's notes. Fix: one clause where the row is read.

**S4. results.md::"Stage 3" and `stage3/implementation_notes.json`: code provenance is incomplete, and a deferral's trigger was skipped.**
- 341 cells ran at `d4b83a0` (stage2.py `398dfa…`). The 11 reruns and the 32 vendor cells ran on `probe_v1` (stage2.py `9e38bc…`, stage3.py `afc25f…`), which matches `03a31b7`'s files. I checked the hashes at both commits. The results say only "plus the chain that reran the 11 formerly reused cells". They don't say that Stage 3 mixes two code versions, they don't name `03a31b7`, and they don't cite the evidence that the two versions agree: cells 53 and 134 are byte-identical across versions and across machines (`stage3_scripts_delta_determinism.md` (2), `stage3_scripts_delta_wire.md`). `reading.csv`'s `code` column says "unrecorded" for the 341, which is honest, but results.md is where §8 asks for "the commit, the Maxim revision, the seeds and the wall time". The Stage 3 section names no Maxim revision; it appears only in the Stage 2 and #1810 sections. It gives no total wall time (about 26–27 h per shard, from the logs) and doesn't name the selection file (`stage1_a1a2/stage1_selected.csv`, named only in `7be45a1`'s message).
- The determinism delta's author notes deferred SF-A (refuse short and long rows), SF-B (hash at import), NIT-C and NIT-D (the notes say which cells are old code). The trigger was "the Stage 3 run … finishes, **before the final Stage 3 read**". The final read ran at `7be45a1` with `cellfile.py` unchanged (`fdc180…` at `c2f8ded`). The committed `implementation_notes.json` in both `stage3/` and `stage3_vendor/` still says "Each cell's timing line records the sha256…", which is false for 341 of the cells. I checked the effect on the data: every row of all 384 committed cell CSVs has the header's field count (0 short or long), so the readings stand. The deferral itself was not honoured, and nothing records that.

Fix (unverified): add a provenance paragraph to Stage 3 covering the two code versions with commits, the byte-identity evidence, Maxim `0dd412e4`, the selection file and the wall time. Fold SF-A, SF-B and NIT-D, or record the owner's decision to waive them with the row-length check as evidence.

**S5. results.md::"Stage 2", Triggers: the count contradicts the file it cites.** The text says "12 levels triggered (`stage2_read/triggers.json`)". That file lists **13**, including `world place=shared`. The 12 is §10's count, made before the vendor cell existed. Fix: "13 in the file: §10's 12, plus place=shared". Also give the number of tested comparisons and point to `comparisons.json`, since §5 says "every Stage 2 comparison that was tested is reported, triggered or not".

## NIT

- **N1. The correction's placement.** results.md::"Stage 2, online" opens with a correction to `7be45a1`'s *commit message* about *Stage 3's* finish time, and the Stage 3 section then repeats that time. A commit-message correction belongs in the commit message, and `c2f8ded`'s already carries it. In the results file, put it in Stage 3 or drop it. The heading dates are also mixed: Stage 3 and the check are dated 2026-11-28 (UTC), Stage 2 is dated 2026-11-26 (local), and today is 2026-11-27 local.
- **N2.** "Every σ_w 0.1 cell reads 5 or 6, apart from A-world at E = 20 and N = 10." The stress levels' 32 σ_w 0.1 cells read row 1, so they are exceptions too.
- **N3.** The encoding check gives "encoding AUC 0.965–0.974". Those are the two conditions' medians (0.9650 and 0.9744). The 16 cells range from 0.958 to 0.979. Say "median".
- **N4.** #1810 item 1 counts "σ_w ≤ 0.1 … 36 cells", and the Stage 2 game-bar count of 17 does the same. Both include `control:positive` and `finding:positive-twins`, at σ_w 0. A control isn't a condition of the map. Say they are included, or count 34.
- **N5.** "JP1's conditions aren't met: no pre-registration in Maxim, no world." The most basic failing condition is "sensed not handed": §1 hands the features perfectly by design. Name it. "No part of them has been reviewed" is also too broad: the protocol and readers were reviewed, and the results write-up was not.
- **N6. Data size.** `stage3/` is 40 MB, mostly cell CSVs, and the probe directory is now 78 MB in `docs/`. This follows the precedent of Stages 1 and 2. I found no personal paths (grep for `/Users/`, the username and `/home/`); the chain scripts use `~/overdrive-gate`. Keeping `stage3_cells.v0.json` (7,042 lines) is justified by the provenance line. `stage2/chain_v1.sh` is what ran the Stage 3 reruns but lives in `stage2/`. The determinism notes say it was "committed with the Stage 3 output". Add a pointer from `stage3/provenance.txt` or the results.

## Checked, nothing found

- The first-row-that-holds rule is applied: every Stage 2 and Stage 3 table count matches `reading.csv`. That covers 23/3/33/5, 64, 3+1 and 2/10/6/6 in Stage 2, and all 12 Stage 3 rows, including 7 + 9 at P = 500.
- `row7_example` is read literally, with counts 8/6/4/4 as stated. `ideal_fine_only` is disclosed.
- A-world is read in its own rows and "a column of its own". "No outcome is a failure unless a control fails" is respected: no verdict or failure language is added, and the controls are stated.
- The game bar: 17 of 37 in Stage 2 and 19 in Stage 3 (all σ_w 0.1, N = 6). The pairs (0.98/0.99 in 27 of 36) and "none at 0.85" are verified (`shipped_at_0.85_game_bar` is 0 everywhere). P = 5 and P = 500 are correctly not counted as the game bar.
- World P = 500 not run is stated as a §10 deviation. The vendor run is stated as the owner's ruling. The 11 reruns are stated and confirmed in `timing.jsonl` (one line per index, carrying the v1 `code`).
- The run times are verified: P = 500 cells took 4,839–9,763 s, and shard sums give an end of about 00:18Z on 11-28. The logs hold no error, traceback or refusal.
- One owner per contract: results.md cites §7 and §10 instead of restating them, and adds no contract. Word count: results.md is 3,995 words (about 1,450 new), which is reasonable. No CLAUDE.md budget names results files, and it is under the 6,000-word design ceiling.
- JP1: the section correctly claims no rung evidence, and it respects JP13's "after its results review" (it is still unreviewed). The joint plan on `origin/main` (`a5cf4bd`) quotes the encoding check as "all three layers" for Stage 2's conditions. That is true for Stage 2, but per B1 it does not hold for Stage 3 or the vendor run, so the joint plan's §6 text will need its owner's update once B1 is folded.
