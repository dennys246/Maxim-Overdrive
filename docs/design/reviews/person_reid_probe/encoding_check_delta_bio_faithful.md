# Delta review: Bio-faithful integration lens, the A-world encoding check

**Earlier report:** `docs/design/reviews/person_reid_probe/encoding_check_bio_faithful.md`.

**Reviewed:** the uncommitted fold in `spikes/person_reid_probe/`: the new `checkfile.py` and the rewritten `encoding_check.py` and `read_encoding_check.py`, all read in full against that report's findings.

**What I ran:** one probe in `<maxim-venv>` (`-E -s -W error`). On seed 27 of `centre:world`, `oat:names=c` and `oat:e=20`, it compares `encoding_check._ungained` with Maxim's own ungained `_sensor_embed` over the same calls: the largest difference in the cosine matrix is 8.9e-16. It also printed `encoding_check.NOTES`, and `A_WORLD_NOTES` currently selects Stage 2's two A-world notes. I didn't touch the in-progress run, and I didn't run the full check.

| Finding | Status | Evidence from the tree |
|---|---|---|
| S1: "encoding" overclaims | **fixed** | The label is now `row3_offline` = `fails` / `passes`, and both docstrings say a pass or failure under pairwise verification is a statement about this rule, not proof that no rule separates the vector, since the EC picks a best match. The identification column isn't needed: the wording now matches what is measured, and no current row 3 is near the border. |
| S2: missing conditions | **open (narrowed)** | `NOTES` now carries Stage 2's "A-world (§3)" and "A-world's centre" notes, plus the note that under `drawn` every environment sensor changes at once. Still missing from `attribution.json`: `read_stage2.NOTES`' place labels (`fixed` ties the place to identity; `shared` is one static place, the vendor's best case). Also missing: that #1810's scenario changes one environment sensor, and that a person summed into `world` is the probe's route, not one Maxim ships. The csv's `place` column is written, but nothing in the output says what `fixed` and `shared` mean. |
| S3: gain bundled with the environment | **fixed** | The `encoding_ungained` layer was added and checked against Maxim on seed 0 at 1e-9. My probe gets 8.9e-16 on three cells, a name set among them. The notes name the controls (e = 0, the place levels, `encoding_ungained`, `features`). |
| S4: replicates counted as cases | **fixed** | `checkfile.condition` drops `centroid`, `min_delta` and `units`, and only those. None of them changes the vector, checked against `build_stream`, `_normalize_value` and the three layers. `attribution.json` reports per condition (all fail / all pass / mixed) and lists each condition's cells. `plan` and `kind` aren't in `settings`, so the `shipped` E = 6 cell joins the centre's condition and Stage 3 replicates join their Stage 2 condition, as they should. |
| N1: no 0.85 reading | **fixed** | `encoding_0.85_false_match` and `encoding_0.85_miss` are written from the cell's curves. They are rates, not a fixed-pair verdict, which is enough for the NIT. |
| N2: "online" is our clusterer | **open** | Said in `read_encoding_check.py`'s docstring only. `attribution.json`'s notes (the check's `NOTES` plus the reader's) don't say that `passes` is about L-online-ideal, nor that it reads on Maxim's EC only in frozen cells. The json is the artefact that would travel upstream. |

### New findings

**D1. NIT: `encoding_check.py::A_WORLD_NOTES` selects Stage 2's notes by string prefix, and an empty selection passes silently.** If Stage 2's note wording changes ("A-world (§3)" is reworded, say), the tuple comes up empty. Then S2's environment labels vanish from `check.json` with no error, and a run's output goes upstream without them. *Fix (unverified):* refuse an `A_WORLD_NOTES` that doesn't select both notes.

Nothing in the fold contradicts a Maxim decision, and the earlier report's answers 2 and 5 still hold: the `encoding` layer's call is unchanged.

---

## Second delta

**Reviewed:** `read_encoding_check.py::NOTES` and `encoding_check.py::A_WORLD_NOTES` in the uncommitted tree, and the smoke output's `attribution.json` (`<scratchpad>/ec_smoke3_read/`). That file carries 13 notes: the check's 10, among them Stage 2's two A-world notes, and the reader's 3. I ran nothing new and didn't touch the in-progress run.

| Finding | Status | Evidence from the tree |
|---|---|---|
| S2 | **fixed** | The reader's third note names the route as the probe's (a person inside `world`, which Maxim doesn't ship) and gives each place rule its meaning. `drawn` changes every environment sensor at once, where #1810's fire scenario changes one; `fixed` carries identity; `shared` is the vendor's best case. It also states the pin, 0dd412e4. All of it reaches `attribution.json`, as the smoke output shows. |
| N2 | **fixed** | The reader's second note states the limits of `fails` (not proof against a best-match rule) and of `passes` (our L-online-ideal; it speaks for the EC only where it stands in for it, and doesn't separate order effects from transitive merging). It reaches `attribution.json`. See D2 for a wording gap. |
| D1 | **fixed** | `A_WORLD_NOTES` must select exactly two notes or the import refuses, so a rewording, or a third matching note, stops the run. I read the guard, but I didn't rerun the coordinator's mutation. |

**D2. NIT: `read_encoding_check.py::NOTES` (second note) says "frozen cells", but L-online-ideal stands in for Maxim's EC only in frozen cells with the gate silent.** The earlier evidence for ideal equal to shipped is from A-world's physical-unit frozen cells, where the `min_delta` gate almost never fires (`stage3_scripts_bio_faithful.md`, "Checked and sound"). In a frozen cell with normalized inputs and `min_delta` 0.05, the gate fires on 21–39% of calls, so a `passes` there doesn't speak for the EC. *Fix (unverified):* "frozen cells whose gate is silent (physical units, or `min_delta` 0)". Every A-world row 3 today reads `fails`, so nothing is misread yet.
