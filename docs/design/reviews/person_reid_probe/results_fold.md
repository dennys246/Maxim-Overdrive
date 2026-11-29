# Re-ID results, fold of the review round: the author's claims

These are the author's claims, not statuses (O25). A reviewer sets each status from the tree. The round read
`7f21055..c2f8ded`, and the fold rewrites `results.md`'s Stage 2, Stage 3, encoding-check and #1810 sections.
"Verified" names what the author recomputed from the committed reader outputs.

**Shared roots.**
1. **The attribution was collapsed** (Executor B1, Bio B1, Architecture B1). The 173 cells that fail offline split
   three ways by layer, and the write-up blamed all of them on summing.
2. **Row 3 can't speak to Maxim's mechanisms** (Bio B2, Architecture B2, Executor S5). The spread across mechanisms
   holds by construction, and Maxim's EC met the band in 17 of those cells.

| Finding | Section | Author's claim |
|---|---|---|
| Exec B1, Bio B1, Arch B1 | encoding check; #1810 item 2 | Table split 141 / 26 / 6 / 16 by layer, with plan and level. The 141 are named as our scenario (environment redrawn per encounter). The 26 are named as Maxim's `world` gain, with gained and ungained AUC medians and Maxim's own A4 record. Item 2 is restated as support for Q3's route, not a new pushback. Verified: `attribution.csv` |
| Bio B2, Arch B2, Exec S5 | Stage 2 rows note and bullet; Stage 3 "σ_w decides"; #1810 item 3 | Row 3 is said to read no mechanism; replicates named; "not by Maxim's mechanisms" and "alike" removed. Item 3 is now "no claim about Maxim's online decision", with the 17 row 3 cells where Maxim's EC meets the band (16 running centroid). P = 500 spans eight combinations. Verified: `reading.csv` |
| Bio S1 | #1810 item 1 | Cites the 0.85 comment (`SensorEncoderConfig.pattern_threshold` at `0dd412e4`) and L11's 1 − 0.30/N, marked superseded by its own bake-off. Centre at 0.95: false-match 0.027, miss 0, non-twin merge 0.31; about 0.98 for merge 0.06. Verified: `stage2/cells/000_centre.csv`, the Maxim files at `0dd412e4` |
| Bio S2, Arch N4 | Stage 2 game bar; #1810 item 1 | Controls set aside, replicates counted once: 15 cells in 8 conditions (Stage 2); 34 cells in 10 conditions across both stages. σ_w defined; no online run between 0.1 and 0.4; "high" dropped. Verified: counted by condition key |
| Bio S3, Arch S3 | Stage 3 table and bullet; "What it isn't" | "the vendor's best case (§10)"; game bar 0 there; the §B encoder and perception named as untested |
| Bio N1, Arch S2 | Stage 2 table and bullets; Stage 3 flags | The 5 omitted cells added as a table row. A5 reported. Vendor row 5 cells labelled `gained_pair_above_0.85` |
| Bio N2 | Stage 2 | No change; scoped to the cross as written |
| Arch S1, Exec S2 | Stage 3 | Every move listed, from the reader's output. Verified: `read_stage3.py` stdout |
| Arch S4 | Stage 3 provenance | Two code versions with commits, the byte-identity evidence, Maxim, selection file, wall time, and the false sentence in `implementation_notes.json` |
| Arch S4, the skipped deferral | none | **Not folded; put to the owner.** SF-A and SF-B were deferred to "before the final Stage 3 read", and that read ran without them. The architecture reviewer's check, every row of all 384 cell CSVs at the header's field count, is the evidence offered for waiving them |
| Arch S5, Exec S6 | Stage 2 "Triggers and comparisons" | 13 in the file, explained; 24 one-at-a-time and 12 paired comparisons. Verified: the JSON files |
| Exec S1 | Stage 3 | P = 500 at σ_w 0.1: 7 of 16 move 5→6, none down. Verified |
| Exec S3 | Stage 2, Stage 3 | All row 4 cells (3 and 8) are `ideal_fine_only`, so no pushback on a named mechanism; 5 and 3 row 5 cells too. Verified |
| Exec S4 | Stage 2 | 3 `row7_example` cells reported |
| Arch N1 | Stage 2, headings | Correction removed from the results (it is in `c2f8ded`'s message); headings are dated by run |
| Arch N2, Exec N2 | Stage 3 | "outside stress" |
| Arch N3, Exec N1 | encoding check | "medians"; per-cell range 0.958–0.979. Verified |
| Exec N3 | Stage 2 | P = 100: 0 of 64 meet the bar. Verified |
| Exec N4 | Stage 3 flags | As Arch S2 |
| Exec N5 | Stage 2 | "at nice 10" removed |
| Exec N6 | Stage 3 table | The P = 5 and P = 500 game-bar cells now read "not the bar" |
| Arch N5 | "What it isn't" | Names "sensed, not handed"; says the write-up's own review is the one recorded here |
| Arch N6 | Stage 3 provenance | Points to `stage2/chain_v1.sh` |

**For the joint plan's owner,** after step 4 (Architecture, "checked" list): `joint_plan_DRAFT.md` §6 item 1 quotes
the check as "all three layers" for Stage 2, which still holds. Its next sentence, and any Stage 3 summary, should
follow this fold's split.

**After the owner's ruling (2026-11-27), the skipped deferral is folded** (`cellfile.py`, `stage2.py`, `stage3.py`):
- **SF-A:** `read_cell` refuses a short or long row.
- **SF-B:** `code_version` hashes at import.
- **NIT-C:** temporary names are per process.
- **NIT-D:** the notes say which cells record no code.

Each guard was proven by breaking what it guards:
- A copy of cell 53 with its last row cut is refused, as is one with a field added. With the width check stubbed out, the cut copy is accepted again.
- After an on-disk edit, `code_version` is unchanged, while a fresh hash differs. With hashing moved back to call time, it follows the disk.

All four readers then reran on the new code and wrote outputs byte-identical to the committed ones: `stage2_read`, `stage3_read`, `stage3_vendor_read` and `encoding_check_read`. The committed run outputs, `implementation_notes.json` included, are left as the run wrote them.
- The owner's ruling (2026-11-27, "add them and rerun the read") is the author's report, given in the session. It
  closes the deferral that `stage3_scripts_delta_determinism.md`'s author notes record. That file is kept verbatim,
  so this row is the pointer to `5545586`.

## The delta round's fold (the author's claims)

The delta reports are `results_delta_*.md`. Their round-1 statuses are the reviewers'. Under the stop rule set before
the round, it was the last paper round, so the claims below are text corrections that no further round reviews. Each
was checked against the data or against Maxim at `0dd412e4` before folding.

| Finding | Section | Author's claim |
|---|---|---|
| Bio D1, Arch SF-3, Exec N5 | encoding check; #1810 item 2 | The 26 are split: E = 0 (15, N = 6, consistent with the N = 6 record) and shared (11, N = 12, where A4 is the bake-off's best arm). For the shared cells, L11's range-declaration finding is quoted ("maximally loud"). "predicts" becomes "consistent with", with stability against AUC stated. Verified: L11 lines 50, 122–128 and 243–250 at `0dd412e4`; `stage2.py::build_stream` |
| Exec S1, Bio N2, Arch NIT-1 | encoding check | Gain-only cells per condition (8, 7, 8, 3 of 8). Medians recomputed over the 26. Verified: `attribution.csv` |
| Bio D2, Bio N3 | #1810 item 1 | "pairwise synthetic measurement", superseded as `world`'s mitigation, A1 ahead at N = 6/8 (0.88 against 0.62), "the retirement path". The probe's pairs are on the ungained path. L11's pairwise-versus-full-metric sentence is the parallel. Retuning is conditional. Verified: L11 lines 45, 50, 140 and 243; `encoder.py` comment; `stage2.py::shipped_labels` |
| Bio D3, Exec N4 | #1810 item 2 | The "separate reason" quote is removed; L11's "shrinks per-channel N" warning joins items 1 and 2. Verified: L11 lines 93 and 97–100 |
| Bio D4, Arch NIT-3, Exec N2 | Stage 3 flags; Stage 2 A5 bullet | "the combination Maxim's record says never to use … say nothing against A5's stability finding" |
| Arch SF-1 | Stage 2 and Stage 3 game bar; #1810 item 1 | "Replicate" kept for row 3 only; the game bar is given as k of n mechanism combinations per condition; robustness across EC settings is called unsettled. Verified: `reading.csv` (Stage 2's centre condition 8 of 9) |
| Arch SF-2 | Stage 2 first bullet | σ_w 0.4 row 3 by ranges × P (1/8, 6/8, 8/8, 8/8) replaces "varies with the seed". Verified |
| Arch NIT-2, Exec N3 | Stage 2 game bar | 15 cells, all σ_w 0.1, without the controls |
| Exec N1 | Stage 3 P = 500 | "the spread across them is uninformative by construction" |
| Exec N6 | encoding check | Maxim's EC met the band in 8 of the 16 place-fixed cells |
| Bio N1 | encoding check | One bullet on the 6 ungained-fail cells |
| Exec S2 | Stage 3 provenance | `probe_v1/read_stage2.py` (`0e67ac1b…`) is named as uncommitted. Stage 3 reads only its `triggers.json`, whose levels, centre pairs and counts equal the committed reader's. Verified: the mini's `read2/triggers.json` compared field by field, 2026-11-27, and `stage3.py::load_triggers` |
| Arch NIT-4 | heading | "read 2026-11-28 UTC" |
