## Executor review: `7f21055..c2f8ded` (the re-ID probe's Stage 2 and Stage 3 sections, the joined encoding check, and the #1810 section)

**What reproduces.** Both readers reproduce the committed outputs byte for byte. I wrote the outputs only to `<scratchpad>/review_exec/`.
- `read_stage3.py` on `stage3/` and on `stage3_vendor/` matches `stage3_read/` and `stage3_vendor_read/` (`diff -r` empty).
- `read_encoding_check.py` with all three plans matches `encoding_check_read/`: 274 cells, 40 conditions, 0 missing.
- The reader ran on the full plan: `stage3_cells.json` lists 352 cells and 11 levels, the vendor listing lists 32, and neither output is partial.

**Checked and true:**
- **Copy counts.** 363 new files under `stage3/` and 38 under `stage3_vendor/` in the diff. `cells/` holds 352 and 32 files.
- **Shard finish (the correction).** The run started at 2026-11-26T21:04:39Z. The longest shard log sums to 97,989 s (27.2 h), which puts the end near 2026-11-28T00:18Z. The correction to `7be45a1`'s message is right.
- **Run times and logs.** The P = 500 cells took 4,839–9,763 s. The reruns are 10 + 1 = 11 cells. No log contains "error", "refus", "traceback" or "warn".
- **Stage 2 counts.**
  - 161 cells, controls pass (`passes: true` throughout).
  - Centre pairs 0.98/0.99 and 0.70/0.75, the second flagged as a bottom bound.
  - Every cell of the rows table: A-person cross 23/3/33/5, A-world cross 64, shipped 3+1, one at a time 2/10/6/6.
  - Row 3 and row 4 all at σ_w 0.4. Row 3 splits 5/6/5/7 over centroid × units. Row 4 is frozen, two physical and one normalized.
  - Game bar: 17 of 37 P = 20 cells reading row 5 or 6 (15 at N = 6 tight, 1 at N = 6 loose, 1 at N = 10). None at 0.85.
- **Stage 3 counts.** Every row count in the table, the game-bar column (c 10, d 9, the rest 0), the row7_example counts (8/6/4/4), the 9 downward moves at P = 500, and the vendor's 16/3/13 with 3→6 in 13 and 3→5 in 3.
- **Encoding check.** The 77/77/0, 96/80/16 and 16/16/0 table, 173 of 189, 10/28/2 conditions, and 82 + 160 + 32 cells. The passing cells are place fixed, σ_w 0.4, both ranges.
- **#1810 Q1.** 36 game-bar cells at P = 20, 27 at 0.98/0.99, 8 at 0.99/0.996, 1 at 0.97/0.98. 35 at N = 6. All σ_w ≤ 0.1. pymaxim 1.3.4.

---

### B1. BLOCKER: #1810 Q2 and the encoding check say summing with the environment is the limit, but in 32 of the 173 failing cells the raw features pass

**Location.** `results.md` › "The encoding check, joined" (the "Fails" bullet), and › "What this is, and isn't, for #1810" item 2.

**The claim.** "for 173 of A-world's 189 row 3 cells, what limits recognition is the summed person and environment vector". And Q2: "Summing person features with environment sensors in one world vector costs identity."

**What the tree's own columns show** (`attribution.csv`, split of the 173 `fails` cells by `features_meets_band` and `encoding_ungained_meets_band`):
- **141** cells: the features fail and so does the ungained encoding. The summed features already fail; this group supports the claim.
- **26** cells: the features pass and the ungained encoding passes; only the gained vector fails.
- **6** cells: the features pass; the ungained encoding fails.

The 32 cells where the features pass are all at σ_w 0.4 and sit in two groups:
- **`s3:e=0` (16 cells).** These have no environment sensors, so nothing is summed. Features meet 16 of 16, the ungained encoding meets 15 of 16, the gained encoding meets 0 of 16.
- **The vendor's `place=shared` (16 cells).** Features meet 16 of 16, the ungained encoding meets 11 of 16, the gained encoding meets 0 of 16.

So at E = 0, Maxim's gain is what the offline rule can't separate, not summing with the environment. The reader's note agrees: A-world's rows 1 and 2 have "no gain".

**Consequence.** Q2 as written would put a misattributed claim in front of Maxim.

**Fix (verified by the count above).** Split the 173 into 141, where the summed features already fail, and 32 at E = 0 and shared place, σ_w 0.4, where the features pass and the gained vector fails. Restate Q2 so it doesn't blame summing for the gain-only cases.

### S1. SHOULD-FIX: "It does not touch σ_w 0.1" is false for P = 500, and the commit message repeats it

**Location.** `results.md` › "Stage 3, interactions" › "Noise still decides". Also `c2f8ded`'s message: "the P = 500 move confined to sigma_w 0.4".

**The data.** At P = 500, 7 of 16 σ_w 0.1 cells moved 5→6 from their Stage 2 counterparts, and 9 stayed at 5 (`stage3_read/reading.csv`, counterpart_reading → reading). The row-3 move is confined to σ_w 0.4; the σ_w 0.1 cells moved too, upward.

**Fix (verified).** "At σ_w 0.1 it moves 7 of 16 cells from 5 to 6, none down."

### S2. SHOULD-FIX: the "Moved from Stage 2" column lists a selection of moves as if it were all of them

**Location.** `results.md` › "Stage 3, interactions", table column "Moved from Stage 2".

**What the reader reports and the table leaves out:**

| Level | Table shows | Left out |
|---|---|---|
| N = 4 | upward moves only | 5→3 in 4, 6→3 in 1, 4→3 in 1. Six cells moved *down* to row 3, the same kind of move the text makes P = 500's headline. |
| P = 5 | "3→5 in 6" | 5→6 in 10 (its largest move), 3→6, 4→5 and 4→6 in 1 each |
| P = 500 | downward moves | 5→6 in 7 |
| name set c | "5→6 in 6" | 5→3 in 2, 4→3 in 2, 3→4 in 1 |
| name set d | "5→6 in 8" | 5→3 in 2, 3→4 in 2, and 6→4, 4→6, 3→5, 4→3 in 1 each |

**Fix (verified).** Either print every move from `read_stage3.py`'s stdout `from {...}` (it reproduces) or label the column as the largest move. The P = 500 bullet's contrast with the other levels then also needs N = 4's downward moves.

### S3. SHOULD-FIX: every row 4 cell in Stage 2 and Stage 3 is `ideal_fine_only`, and the write-up never says so

**Location.** `results.md` › "Stage 2, online" › "Row 4 is three cells". Also › "Stage 3, interactions" ("`ideal_fine_only` cells are counted in their row as well").

**The data.** All 3 of Stage 2's row 4 cells are `ideal_fine_only`. All 8 of Stage 3's row 4 cells are too (N = 4: 1, P = 5: 1, c: 2, d: 4).

The reader's own note says such a row "rests on L-shipped's extended grid, which has no threshold between 0.90 and 0.95". So the probe has no row 4 cell that doesn't depend on that grid gap. That bears directly on whether any Maxim-mechanism pushback exists, which is stronger than "too few to name a mechanism".

Stage 2 also has 5 `ideal_fine_only` row 5 cells, which go unmentioned.

**Fix (verified by count).** State it in both sections.

### S4. SHOULD-FIX: Stage 2's three row7_example cells are not reported

**Location.** `results.md` › "Stage 2, online".

The owner's ruling (§10, "Row 7 stays literal") says those cells "are flagged and explained in the results". Stage 2 has 3 `row7_example` cells: A-person cross, σ_w 0.4, reading row 3. The Stage 2 section never mentions them, while Stage 3's section does report its own. So 3 of the 23 row 3 cells in the Stage 2 table are cells where L-shipped meets and the ideal doesn't. The bullet "Row 3 says our L-online-ideal ... already fails where L-encoding passes" carries no caveat for them.

**Fix (verified by count).** Add the count beside the table, as Stage 3 does.

### S5. SHOULD-FIX: the "evenly spread over the mechanisms" argument is circular

**Location.** `results.md` › "Stage 2, online" ("spread evenly over centroid and units ... so it is the online decision itself, not one mechanism"). Also › "Stage 3" ("in all four mechanism combinations alike") and › "#1810" item 3 ("in every mechanism combination alike").

**Why it proves nothing.** `stage2.py::ideal_labels` uses none of centroid, min_delta or units, and `checkfile.NOT_IN_VECTOR` states that the embeddings are equal across units. Row 3 is L-online-ideal against L-encoding, so cells that differ only in those settings are replicates of one condition on other seeds (`checkfile.py`'s comment, "review, bio S4"). An even spread across replicates is the expected outcome, not evidence about mechanisms.

The informative fact is a different one: at σ_w 0.4, 9 of the 32 replicates are not row 3, so the row varies with the seed.

**A miscount too.** P = 500's σ_w 0.4 cells span **eight** combinations (centroid × min_delta × units, 2 cells each), not four.

**Fix (unverified wording).** Drop the inference and call them replicates. The conclusion that row 3 is the online decision holds by the row's definition.

### S6. SHOULD-FIX: "12 levels triggered (`stage2_read/triggers.json`)", but that file lists 13

**Location.** `results.md` › "Stage 2, online" › "Triggers".

`triggers.json["triggered"]` has 13 entries, `world:place=shared` included. "12" is the §10 count ruled before the vendor cell ran.

The accounting that adds up is 13 = 11 crossed in `stage3/` + 1 vendor run + 1 not run (world P = 500). As written, a reader opening the cited file finds 13.

**Fix (verified).** "13 levels triggered: 12 before the vendor cell ran, then place=shared".

---

### NITs

- **N1, the passing AUC range** (› "The encoding check, joined", "encoding AUC 0.965–0.974"). These are the two ranges' medians (loose 0.965, tight 0.974). The per-cell range is 0.958–0.979. Say "medians".
- **N2, a missing exception to "every σ_w 0.1 cell reads 5 or 6"** (› "Stage 3" › "Noise still decides"). The stress level's 32 σ_w 0.1 cells read row 1. It's by construction, but the sentence has an exception it doesn't name.
- **N3, P = 100 against the game bar** (› "Stage 2"). §7 says "P = 100 is reported against it too". Stage 2's 64 P = 100 cells meet it in 0 cases; the section doesn't say so.
- **N4, the vendor's row 5 cells** (› "Stage 3"). All 3 are flagged `gained_pair_above_0.85`, §5's A5 direction, which goes unmentioned.
- **N5, the "nice 10" claim** (› "Stage 2" › "Run: ... 4 shards at nice 10"). Neither `stage2/provenance.txt` nor the shard logs record the nice level; only `guard_shard1.sh` shows `nice -n 10`. The claim is only partly supported by the tree.
- **N6, how the game-bar count is read** (› "Stage 3", "The game bar is met only by name sets c and d"). This is true at P = 20. The P = 5 column, computed at its own P, has 19 cells including 4 at σ_w 0.4. The write-up rightly says that's not the game bar. Fine, but the "(P = 5)" placeholder hides a number someone may ask for.

**Not found wrong:**
- The row 3, 4, 5 and 6 definitions as used. Row 5 and 6 rest on L-shipped's extended pair against 0.85, and row 3 on L-online-ideal fine against L-encoding fine.
- Applying the game bar only at P = 20.
- Counting row7_example and ideal_fine_only cells in their literal rows in Stage 3, as ruled.
- The "Passes is one case" bullet: 2 conditions, 16 cells.
- The vendor case's description as the best case, matching §10.
