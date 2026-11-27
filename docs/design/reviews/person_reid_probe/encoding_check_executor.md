# Executor review: the A-world encoding check (`encoding_check.py`, `read_encoding_check.py`)

Lens: Executor (`docs/code_review.md`). Under review: the two uncommitted scripts in `spikes/person_reid_probe/`,
read in full, with the code they import or mirror (`stage1.py`, `stage2.py`, `stage3.py`, `cellfile.py`,
`read_stage2.py`, `read_stage3.py`) and protocol §3, §6, §7, §10. Runs used `<maxim-venv>/bin/python -E -s -W error`
from `spikes/person_reid_probe/`, writing only under `<scratchpad>/review_ec_exec/`. The full run in progress
(`docs/design/research/person_reid_probe/encoding_check/`) was read, not touched.

Summary: no BLOCKER. One SHOULD-FIX: the seed-0 check doesn't prove what NOTES says it proves. Five NITs. Everything
else the brief listed was checked and holds (list at the end).

## SHOULD-FIX

### S1. `encoding_check.py::check_seed`: the seed-0 agreement check can't detect the vectors differing from the recorded run's

**Claim.** NOTES and the module docstring say the vectors are "the ones its online layers saw" and that seed 0 is
checked against L-online-ideal "or the run aborts". The reader then attributes recorded row-3 readings using them.

**What the check compares.** `leader_labels(_embeddings(stream))` against `stage2.ideal_labels(stream)`. Both take the
same `stream` from today's `stage2.build_stream`, and both make the same `_sensor_embed` call with the same ranges
and gain. The check only guards `_embeddings` and `leader_labels` as copies of `ideal_labels`. It never touches the
recorded readings, so it can't fail when today's stream differs from the one Stage 2 or 3 actually ran.

**Mutations (`<scratchpad>/review_ec_exec/probe2.py`, centre:world, seed 0):**
- M1: `_embeddings` ungained. The run aborted, so the guard holds for the copy.
- M2: `build_stream` wrapped so that every env value is scaled by 0.9, which both sides see. The check **passed**.
  Miss at 0.85 moved from 0.700 to 0.675 and false-match from 0.176 to 0.160, so the numbers changed and nothing
  noticed.

**Why it matters here.**
- 160 of Stage 2's 161 timing lines record no code version. `stage2/provenance.txt` gives `stage2.py` at
  `398dfa65…` (commit `d7ec179`). Today's `stage2.py` is `9e38bcc9…`. The equivalence of the two streams rests on a
  reading of the diff, not on a check.
- I read `git diff d7ec179 HEAD` for `stage2.py`, `population.py` and `stage1.py`. The stream code is unchanged
  apart from the new `place == "shared"` branch, which consumes the same RNG draws for `drawn` and `fixed`.
  `Cell`'s fields are unchanged, so `repr` and therefore the seeds are too. So for Stage 2 the claim holds today,
  but only by that reading.
- The reader joins on settings only. It never compares the check's `code` with the reading's `code` column, which
  `read_stage3.py` fills from Stage 3's timing lines.
- Stage 3's cell files (192 A-world cells) are not in this tree, so none of this could be verified for them.

**Evidence the Stage 2 streams match today (`<scratchpad>/review_ec_exec/probe3.py`).** Using `leader_labels` on
`_embeddings`, then `stage2.rates`, I took the median over seeds 25 to 49 at 0.70 and at 0.85. They reproduce the
recorded `ideal` `false_match_med` and `miss_med` exactly for:
- `003_centre-world.csv`: 0.2872/0.6 and 0.1223/0.6875;
- `144_oat-p-5.csv`: 0.4/0.55 and 0.1/0.7.

**Failure scenario.** Any edit to `build_stream`, `_environment`, `population.py` or `Cell` between a Stage 3 run
and this check moves every A-world vector. The seed-0 check passes and the reader attributes the recorded row 3
from vectors that row was never computed on.

**Proposed fix: verified on two Stage 2 cells (`probe3.py` above), not on any Stage 3 cell.** Compare the
recomputed L-online-ideal rates with the cell's recorded cell file at a threshold or two, which ties the vectors to
the reading. Alternatively, correct NOTES to say the check guards only the copied embedding and leader code, and
record that the stream's equivalence rests on the diff.

## NIT

### N1. `encoding_check.py::person_major`: its output has no guard; the check is on the input only

`person_major` refuses a stream that isn't every (person, encounter) once, with its frames together. It doesn't
check its own result. In M3 (`probe2.py`), I replaced it with stream order. The seed-0 check passed, and miss at
0.85 went from 0.70 to 0.99 and false-match from 0.18 to 0.65. Today's code is correct:
- `stream.person[order] == repeat(arange(p), K*PER)` holds on centre:world and on oat:p=5 (`probe1.py`);
- `stream.enc[order] == tile(repeat(arange(K), PER), p)` holds on both too.

That matches `_rates`' `enc[q*k+1:q*k+k, q*k]` and `reshape(p, k, p, k)`. Encounter 0 in person-major order is
the person's first encounter in time (`seen[q]`), as Stage 1's miss rule needs. The probe has no tests (no
`person_reid_probe` hit in `tests/`, `scripts/` or `pyproject.toml`), so a future edit here fails silently.
Proposed fix, unverified as a guard: assert the two equalities above on the returned order.

### N2. `encoding_check.py::check_seed`: K is taken from two modules with no assertion that they agree

`n_enc` and `person_major` use `stage2.K`, while `stage1._rates` indexes with `stage1.K`. Both are 5 today. If they
diverged, `_rates` would silently read the wrong slices.

### N3. `encoding_check.py::_embeddings` and NOTES: zero embeddings are handled asymmetrically and labelled loosely

A zero embedding scores 0 only in the encoding layer. The features layer scores the same frame normally. Online, a
None frame neither votes nor founds a prototype. Offline, a zero *first* frame of an encounter makes every return
against it miss.

This is practically unreachable. Maxim's `_sensor_embed` returns zero only when every gained sensor sits at exactly
normalized 0.5, and `none_frames` is 0 in all five cells finished so far (four from the run, plus my P = 5 run).
Separately, NOTES says the count is written "per cell", but it is summed over all 50 seeds.

### N4. `encoding_check.py::main`: shard bookkeeping

- Every shard rewrites `check.json` non-atomically. It records only that shard's `--stage3` arguments, and as paths,
  not content hashes.
- Shards started with different `--stage3` lists partition different `todo` lists. That gives gaps and duplicates
  with no refusal. The reader's non-partial mode catches the gaps only for plans named by `--read`.
- The resume check (`run_cell`) and the per-process `.tmp` name are sound. `*.json.<pid>.tmp` isn't matched by the
  reader's `*.json` glob, and a finished cell from other code or another cell is refused.

### N5. `encoding_check.py::main`: `maxim` is the version string, and a ulp-level spurious abort is possible

- The head's `maxim` is `importlib.metadata.version` (`1.3.4`), not the commit `0dd412e4` that Stage 2's provenance
  records.
- `leader_labels` computes `u[protos] @ u[f]`, while `ideal_labels` takes a row of the full `u @ u.T`. These can
  differ in the last ulp, so a similarity within about 1e-16 of 0.85, or a tie, could abort the run spuriously. The
  abort is loud, not silent.

## Checked, no finding

- **Person indexing of `twin_of`.** `stream.twin_of` comes from `draw_population` in the same person index `q` that
  `stream.person` uses. On centre:world seed 3, the twin pairs (0, 19) and (1, 18) are 0.17 and 0.19 apart in
  normalized person features, against a median of 1.06 over all pairs (`probe1.py`).
- **Merge over the whole population.**
  - P = 5: `int(0.2·5)//2 = 0` twin pairs, `twin_false_match` is null throughout, and the run finished under
    `-W error` (5 s).
  - P = 20: 2 pairs and 16 singles, which is Stage 2's `merge_nontwin` population.
  - P = 100 is unremarkable.
  - P = 500 (cell 145): one seed took 11.6 s with a 2.49 GB peak RSS, so about 10 minutes for the cell. It is the
    only A-world P = 500 cell, since Stage 3's A-world cells are all P = 20.
  - `_merge`'s empty-`counted` warning path is unreachable: every world cell has singles.
- **Features normalization.** For `units=normalized`, calls are already in [0, 1] with ranges (0, 1), so
  `_normalized` is the identity. For `physical`, declared ranges are used for the person sensors and (0, 1) for
  `env_*`. That is the same formula as Stage 1's `Embedder.normalize`.
- **Selection and verdict keys.**
  - The fine positions are `range(len(GRID), 114)`, the same as Stage 1's `summarize` and Stage 2's ideal "fine".
  - The selection seeds are 0 to 24 and the reported seeds 25 to 49, the same as Stage 1 and Stage 2. `runs` is
    indexed 0 to 49 in that order.
  - `_verdicts` reads `false_match`, `miss` and `merge_p20_nontwin`, all of which are in `CURVES`.
- **Plans.** There are 82 Stage 2 A-world cells, 160 from `stage3/triggers.json` and 32 from
  `stage3_vendor/triggers.json`: 274 in all, matching `run.log`.
- **Reader settings join.** All 82 Stage 2 A-world cells match `stage2_read/reading.csv` on kind and every setting,
  in text form, with `gain_on` as `""` on both sides. 77 of them read row 3.
- **Reader refusal paths** (each exercised, with `<scratchpad>/review_ec_exec/out` holding cell 144):
  - with `--partial`, it joined 1 cell and reported 81 missing; the result was `row 3 encoding`;
  - without it, it refused the 81 missing;
  - it refused a stray plan, a duplicate `--read`, and a missing `--read` (argparse);
  - it refused mixed code across cells, and a settings mismatch (`p` 6 against 5).
  - A partial upstream reading can't be joined silently: its absent rows make the check's cells unread, which is
    refused.
- **ruff.** `ruff check` and `ruff format --check` are clean on both files.
- **The running check's code hashes** in `check.json` equal the reviewed files (`encoding_check.py` `59e2ecea…`).

