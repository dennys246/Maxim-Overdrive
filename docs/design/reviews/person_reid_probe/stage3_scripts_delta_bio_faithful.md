# Delta review: Bio-faithful integration lens, the fold of the re-ID probe readers' review

**Reviewed:** `git diff --cached` on `phase1/slice2-design` (not committed yet): `cellfile.py` (new), `stage2.py`, `stage3.py`, `read_stage2.py`, `read_stage3.py`, protocol §10's new rulings, and `stage3/triggers.json`. Earlier report: `docs/design/reviews/person_reid_probe/stage3_scripts_bio_faithful.md`.

**Maxim reference:** pinned tree `.worktrees/_tools/maxim-0dd412e4/`, commit `0dd412e4046d9e28b7b4acee608faf256589743e`. Read:
- `src/maxim/similarity/ec.py`: `ECConfig.frozen_centroid_modalities` (line 463, default `{"interoception", "audio", "world"}`) and its rationale comment (lines 437–462)
- `docs/limits/l11_sensor_dilution.md`: line 44 (the scaled threshold `1 − 0.30/N`), line 55 (saturation: "A declared 'rest' the world never rests at is a constant, not a neutral"), line 129 (the A5 row) and line 142
- `docs/maxim_upstream/person_reid_DRAFT.md` §1 (the vendor scenario) and `delta2.md` N3

**What I ran:**
1. `read_stage2.py` on the committed `stage2/` with `--partial`. It reads 160 cells, cell 160 is missing, and the output is marked partial.
2. The same reader on a copy of the committed cells plus `160_oat-place-shared.csv`, taken from the author's scratch run under `<scratchpad>/fold/s2c/`. Two scratch copies were byte-identical (`cmp`). Outputs are under `<scratchpad>/delta_bio/`.

Nothing was edited and nothing went to the network.

## Status of the earlier findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| B1: A-world encoding failure reads row 3 | **deferred** (owner ruling, §10: the diagnostic waits on a cost ruling; trigger: that ruling) | NOTES now says A-world's row 3 "does not say the EC's online decision is the limit". It is an interim guard only. `reading.csv` still prints a bare `3` for all 64 A-world cross cells with no per-row flag, so the caveat lives only in `comparisons.json` `notes`. |
| S1: `place=fixed` is not the vendor case | **fixed in Stage 2; open in Stage 3** | Relabelled in NOTES and §10, and the vendor case was added as `oat:place=shared`. Stage 3 still crosses `place=fixed` over 32 cells, by ruling, and `read_stage3.py` writes no label for it (S-B below). |
| S2: A-world magnitudes depend on the environment construction; `arm` bundles three changes | **fixed** | NOTES states the construction (4 places, uniform values, jitter 0.02, a place drawn per encounter). The paired `arm` comparison is dropped, and pairs are now per arm. The ANALOG/OPEN naming is left to the results, which are not in this diff. |
| S3: row-7 examples counted as plain row 3; running centroid against the frozen reference | **fixed** | `readings_summary` prints `3 (row7_example)` apart, giving `{'3': 20, '3 (row7_example)': 3, …}`. NOTES states the running-centroid caveat. |
| S4: knife-edge row 5 against row 6 | **fixed** | `_at_085` writes `shipped_0.85_worst`, `_worst_is` and `_band_in_seed_range`. NOTES says to quote a row 5 or 6 only with its game-bar columns. |
| S5: the `maxim_a5` direction | **fixed** | Split into `gained_pair_above_0.85` and `gained_pair_below_0.85`. Accurate against the pin: A5 is gain plus `1 − 0.30/N` (l11 lines 44 and 129), above 0.85 for every N ≥ 3 that L11 measured. A row-6 gained pair at 0.80/0.85 (`place=fixed`) carries neither flag, but `shipped_0.85_worst_is` names `miss@0.8`, so it shows. |
| N1: the bottom bound is already resolved | **fixed** | NOTES explains `ideal_fine`, and the column is written (centre:world `0.6/0.605`, fails). |
| N2: A-world triggered at a failing, bounded pair | **fixed** | `triggers.json` `centre_pairs.world` = `{pair: [0.7, 0.75], bound: "bottom"}`. NOTES says every threshold fails there. |
| N3: A-world with a running centroid is Maxim's unmeasured configuration | **fixed for Stage 2; open for Stage 3** | NOTES is accurate against `ec.py` lines 453–460. Stage 3 crosses A-world's running centroid over 5 levels, and its outputs carry no such note (S-B). |

## New findings

### S-A. SHOULD-FIX: `stage2.py::_environment`, `place='shared'` is the vendor's best case, not the #1810 vendor case

`where = [0] * len(order)` puts every encounter at one place, so the environment is the same 6 values for the whole session plus per-frame jitter of 0.02. That is faithful in part: the vendor stays put, and the environment no longer encodes identity (S1's leak is gone). But #1810's own scenario (`person_reid_DRAFT.md` §1) is a vendor watching a player put out the fire beside its stall, and the player returns a minute later: between the two encounters the world channel the person features are summed into has changed on purpose. A static place is therefore the vendor's most favourable environment short of E = 0. The mechanism is the one Maxim recorded (l11 line 55): a world reading that never rests at its declared rest acts as a constant, not a neutral; the shared term raises within-person and between-person cosines alike (false-match at 0.85 is 0.090 here, against 0.027 for a place per person in my earlier indicative run).

**Failure scenario.** "The vendor case meets the human band at Maxim's 0.85 (row 6)" goes to #1810 with this cell, though the vendor's actual situation is the `drawn`-like regime, which reads row 3. **Fix (unverified).** Label the level "one place, a static environment (the vendor's best case)" in NOTES and §10, and say #1810's scenario changes the world channel between encounters.

### S-B. SHOULD-FIX: `read_stage3.py::main` writes none of the Stage 2 reader's caveats

`read_stage2.py` writes `NOTES` into `comparisons.json`; `read_stage3.py` writes only `reading.csv` and `levels.json`. Stage 3 crosses 5 A-world levels (running-centroid cells included) and a `place=fixed` level, with no "a place per person" label (S1), no B1 caveat, no N3 note and no environment-conditionality note (S2). **Failure scenario.** Someone cites `levels.json` for `world:place=fixed` as "a fixed place", or reads A-world running-centroid rows as the channel as shipped. **Fix (unverified).** Write `r2.NOTES` plus a Stage 3 note into `levels.json`.

### S-C. SHOULD-FIX: the vendor cell that §10 and `stage3/triggers.json` report is not in the tree

`stage3/triggers.json` says "all 161 Stage 2 cells read (the vendor cell, oat:place=shared, included)" and §10 says "It triggered", but `stage2/cells/` ends at `159_finding-positive-twins.csv`. From the tree, `read_stage2.py` gives `missing: [160], partial: true`, and `stage3.py::load_triggers` refuses that. **Fix (unverified).** Commit `160_oat-place-shared.csv` and its timing line with the fold.

### N-A. NIT: `read_stage2.py::NOTES`, the claims about Maxim cite no file or revision

The L11 A5 direction and `frozen_centroid_modalities` claims are accurate at 0dd412e4, but `comparisons.json` names neither path nor commit. **Fix:** cite "(Maxim 0dd412e4: `docs/limits/l11_sensor_dilution.md` A5; `src/maxim/similarity/ec.py::ECConfig`)".

### N-B. NIT: the vendor cell's row 6 is at the edge, and only the flags say so

At 0.85: miss 0.1125 (p10–p90 0.05–0.2025), false-match 0.090 (0.039–0.154), non-twin merge at P = 20 0.75 (0.45–0.875). `shipped_0.85_band_in_seed_range` is True, `meets_well` False, the game bar fails. The results should state it as row 6 at the edge of seed spread, failing the game bar, in its static best case, not as "row 6".

## What I found sound

- **The `shared` branch is mechanically right.** One place index for every encounter, jitter per frame, unknown place rules refused. The cell has its own seeds, and the trigger compares it with the centre's seed range, as §5 says.
- **The vendor's settings are the as-shipped world route** (`replace(WORLD_CENTRE, …)`); only `place` differs, so the comparison isolates the place rule. Its reading changed 3 → 6, so it triggered.
- **The row-3 ruling is like with like.** `ideal_fine_only` exposes the 8 cells whose rows 4–6 rest on the extended grid's 0.90–0.95 gap; row 7's examples drop to 3 (cells 10, 26 and 34).
- **The Maxim claims in NOTES are accurate** at the pin.
- **Dropping the `arm` pairing** removes the bundled gain-plus-environment-plus-place effect.

**Author's notes (not the reviewer's text):**
- S-A: folded in read_stage2.py's NOTES and §10 ("one place, a static environment: the vendor's best case"). The one-line comment in `stage2.py::cells` that calls it "the #1810 vendor case" is deferred until the Stage 3 run finishes, since editing `stage2.py` changes the hash the running cells record.
- S-B: folded; `levels.json` carries `r2.NOTES` and a Stage 3 note.
- S-C: cell 160 is run on the mini and committed with the fold.
- N-A: folded (both notes cite Maxim 0dd412e4 and the file).
- B1's per-row flag: `world_row3_unattributed` added to `reading.csv` (77 cells in a full Stage 2 read).
