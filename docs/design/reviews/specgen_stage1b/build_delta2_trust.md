# Stage 1b build, delta round 2: Trust boundary

Reviewed: the fold 1de3889..15f2f80. Lens: model output into the checks, and every stage 1b file reader.

**Bottom line:** the four delta 1 findings and TB6, as each was written, are fixed in the tree. Model replies are clean: no crash and no model text in any feedback message over about 3,700 fuzzed replies. Two crash paths remain on the file side:
- **TE1, in code the fold added:** a tuning run whose `run.iteration` is a whole number outside 1 to 10 crashes `runset.load` with a `ValueError`. That is TD2's class again, in the scorer's real path.
- **TE2, older and missed by round 1 and delta 1:** `strict.read_jsonl` lets four errors through as tracebacks instead of refusals: a JSON integer over 4,300 digits, deep nesting, invalid UTF-8, and a path that is a directory. It is shared by run files, keys, labels and items.

The fuzz test's floors and docstring are honest, and the test is deterministic. One of its floors has almost no margin (TE4).

## What ran

Scripts are under `<scratchpad>/review/delta2/trust/`. Each ran read-only against the worktree's package with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, from the scratch directory. Nothing was run in place, and the sealed prompts directory was never touched.

| Script | What it does | Result |
|---|---|---|
| `probe1.py`, `probe_d.py`, `pg.py` (delta 1's, rerun) | 20 + 87 hand-made hostile replies; `probe_grammar.check_reply` | 0 crashes. The domain edge is unchanged: -10,001 gives `domain`, -10,000 reaches `place` as `outside_extent` |
| `reach.py` on a copy of the committed fuzz test (`fz/fuzzcopy.py`, prints its counter) | The committed test at 600 examples, under `PYTHONHASHSEED` 0 and 123 | Identical counts under both seeds; PASS. step5/r1 58, fed/r1/step5 14, domain 1: the docstring's numbers exactly |
| `fuzz3.py` | The committed strategy, with distinctive model strings swapped in (`zqnameq`, part names `zqp0q`, function, material, kind, and hostile texts `zqtxtq` and `ZQ</script>`). 600 derandomized examples plus 3,000 random | 0 crashes; 0 model strings in any feedback message. All four arms reach step 5 (600 run: B0 44, B1 11, B2 12, B3 22; 3,000 run: 209 / 70 / 85 / 64) |
| `reach_fzm1.py`, `reach_fzm2.py` | Mutations of the test copy. fzm1: the old random `rests_on` and `part` (the generator TD1 named). fzm2: arms mostly B0 | Both go red. fzm1 fails only on the cause set (`3/plan_rest/part` missing); its step5/r1 is 41, which passes `MIN_R1_STEP5 = 40` (TE4). fzm2 fails on `fed/r1/step5` = 9 < 10 |
| `hdr2.py` | 40 targeted header and sample mutations through `test_specgen1b_scorer.load`, i.e. `runset.load` with `test_ids` | 4 crashes, all `run.iteration` ∈ {0, -1, 99, 10^30} (TE1). The rest refuse properly, or are accepted where the edit is harmless (below) |
| `fuzzset2.py` | Random single-field mutations of a valid B2 tuning file through `runset.load`: 1,500 on any row and 1,000 on the header. Values include 0, -1, 11 and 10^30 | any row: 734 accepted, 762 refused, 4 crashes. header: 463 accepted, 535 refused, 2 crashes. All 6 crashes are TE1's `ValueError` (iteration 11, 10^30, -1) |
| `jsonl.py` | Whole-line hazards through `runset.load`, `labels.read_key` and `labelpage.main`, plus the page's escaping | Crashes on a 5,000-digit integer (`ValueError`), on 200,000-deep nesting (`RecursionError`), on invalid UTF-8 (`UnicodeDecodeError`) and on a directory path (`IsADirectoryError`) (TE2). `labelpage.main` with a 400-digit radius crashes with `OverflowError` (TE3). `</script>` in material and prompt text is still escaped |
| `labels_probe.py` (delta 1's plus 22 new item cases) | Key, labels, items, test prompts, freeze manifest | Key, labels, test prompts and freeze manifest: every case refused. Items: every typed-value case refused except a huge integer (TE3). Silently accepted: negative radius, min > max, zero items (TE5) |

Harness notes. `labels_probe.py`'s "items prim mat script" and "items main huge" lines, and its "freeze dup prompts_test CRASH FreezeRefused", are my harness, not the code: an `in` on an int, a `PosixPath + str`, and `FreezeRefused` being the correct refusal type. `jsonl.py`'s escape check replaces the first of these.

## Statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| TD1 | fixed | The test now builds `rests_on` from `range(n)` and gives each part its own primitive; it runs B0 to B3, is derandomized and has reach floors. Measured: deterministic across hash seeds, and the counts match the docstring (58, 14, domain once). `fuzz3.py` shows every r1 arm reaching step 5. Proven by deletion: reverting the generator to TD1's random indices (fzm1) goes red on the cause set, and starving the r1 arms (fzm2) goes red on `MIN_R1_STEP5_FED`. The docstring says which causes have unit tests instead. Residual weakness: TE4 |
| TD2 | fixed | `records._check_tree_fields` types `src_tree`, `spike_tree.stage1`/`stage1b`, `lockfile.name`/`sha256`, the `data_sha256` values and `prompts.ids`, and `provenance.drift` indexes them safely. In `fuzzset2.py` (2,500) and `hdr2.py`, no crash in `drift`: a string, list, int or null `spike_tree` and the like are refused "must be typed". Extra keys in `spike_tree`, `lockfile` or `data_sha256` are either harmless or show as drift; none crashes |
| TD3 | fixed | `runset._check_what`: B2 relabelled `a3-rerun` or `c2`, arms B9, A3 or C2 on a pack, and a B arm on `stage1-a3` are all refused (`hdr2.py`, plus the test's four cases). `run.what` is held to `WHATS` by `_check_header`, so `ok[what]` can't raise `KeyError` |
| TD4 | fixed | The test now sits at 10,001 and -10,001 cm (domain). 10,000 cm gets `reach`, and a -10,000 cm minimum reaches `place` as `outside_extent`. I didn't rerun the `limit_cm // 100` mutation. The 10,001 case is 1 cm past the 10,000 cm limit, so a 10 km domain would make it a `reach` fault and fail the test |
| TB6 | fixed (as written) | `_prim_ok` types each vector's length and entries, `rgb` as three ints from 0 to 255, `mat` as text and `r` as a number, and duplicate ids are refused. Every case TB6 named is now refused, including the `"r": "x"` cylinder and `"min": "x"`. The fold's own check adds a new crash (TE3), and shape semantics are unchecked (TE5) |

## New findings

### SHOULD-FIX

**TE1. `runset.py::_check_prompts` → `prompts.py::run_ids` → `slice_ids`: a tuning run with `run.iteration` outside 1..`max_packs` crashes the scorer.**
- `records._check_header` holds `iteration` to a whole number, not to its range.
- `_check_prompts` (new in this fold) calls `prompts.run_ids`, which calls `slice_ids`, and that raises a plain `ValueError` ("iterations count from 1 to 10"). `scorer.main` catches only `FileRefused`, `FileExistsError`, `FreezeRefused` and `FrozenMismatch`, so the result is a traceback, not a refusal.
- Measured: 4 of 40 targeted mutations (iteration 0, -1, 99, 10^30) and 6 of 2,500 random ones, every one of the crashes.
- Failure scenario: a run file hand-edited, or produced by a bug in `run.py` (unfrozen), with iteration 11 is handed to the scorer, which dies with a stack trace instead of naming the file.
- This is TD2's class (a fold-added reader, the scorer's real path).
- Fix (unverified): refuse an iteration outside 1..`max_packs` in `records._check_header` or `runset._check_prompts` as `FileRefused` naming the file; add a test at 0 and 11.

**TE2. `strict.py::read_jsonl` (pre-existing since 5b2f16d; round 1 and delta 1 missed it, including my own probes): four whole-file or whole-line errors escape as tracebacks.**
- It catches only `json.JSONDecodeError`.
- A JSON integer over 4,300 digits raises `ValueError` (Python's int-string limit, the same class TB1 fixed for replies). A deeply nested line raises `RecursionError`. Non-UTF-8 bytes raise `UnicodeDecodeError`. A directory path raises `IsADirectoryError`.
- Measured through `runset.load` (run files), `labels.read_key` (keys) and `labelpage.build` (items). `labels.read_labels` goes through the same function.
- `json.loads` also accepts `NaN` and `Infinity` literals and repeated keys (last wins). Repeated header keys were accepted silently in `jsonl.py`. NaN and Infinity are caught downstream where checked (`wall_s`, weight), but the protocol's `strict_json` rule (no repeated keys) isn't applied here.
- Failure scenario: one corrupted or hand-edited line in a run file or key (a truncated multibyte character, a stray huge number) and the scorer or the label page exits with a traceback instead of `refused: <file> line N`.
- Low likelihood, since the tool writes these files itself, but it breaks "every input gives a verdict or a refusal".
- Fix (unverified): in `read_jsonl`, refuse those four errors as `FileRefused` with the file and line; consider refusing repeated keys with `object_pairs_hook`.

### NIT

**TE3. `labelpage.py::_number` (new in this fold): `math.isfinite` on a JSON integer above about 10^308 raises `OverflowError`.**
- A cylinder `r` or a box coordinate of 10^400 (a 401-digit integer, under the digit limit) crashes `labelpage.main`, which catches only `FileRefused` and `FileNotFoundError`.
- Measured: `labels_probe.py` (box min and cylinder r) and `jsonl.py` (`labelpage.main`, traceback).
- This is the crash class TB6 asked to close, reopened by its fix. Low risk: the scorer writes this file.
- Fix (unverified): bound the magnitude, or test `isinstance(v, int)` separately before `isfinite`.

**TE4. `tests/test_specgen1b_fuzz.py::MIN_R1_STEP5`: the floor (40) sits one below what the generator TD1 replaced reaches (41).**
- With `rests_on` and `part` reverted to random indices (fzm1), step5/r1 is 41 and passes this floor. Only the cause set (`3/plan_rest/part`) catches the revert.
- The guard holds, but by one cause reached 25 times, and `out_of_range/domain` is held by one example out of 600.
- Not dishonest: the docstring states the counts and calls the floors "below the counts measured". But the step 5 floor alone would not notice TD1's own regression.
- Fix (unverified): a floor derived from the gap (e.g. above the fzm1 count), or a per-arm floor.

**TE5. `labelpage.py::_prim_ok`: shapes that can't be drawn build silently.**
- A negative radius, a box with min > max, and an items file with zero rows each build a page without complaint (`labels_probe.py`).
- These are type-valid but meaningless; a labeller would see a missing or inverted part, or an empty page. TB6 named "builds a broken page silently" for `min: "x"`; this is the same outcome for values that are well typed.
- Low risk: the scorer writes this file.
- Fix (unverified): refuse r ≤ 0, min ≥ max on any axis, and an empty item list.

## Checked, no finding

- **Model text in feedback:** none, with distinctive names in the object name, the part names, the function, the material, the kind and hostile text values (3,600 replies, all four arms, grammar on and off).
- **The fuzz test itself:** asserts only "thing" and "chair" and not the part names. The `fuzz3.py` run covers that gap, and the sentences are fixed text.
- **`_check_prompts` reaches the right files:** reversed ids, an off-slice or unknown sample, and a test run without the sealed file are each refused.
- **`scorer._labels` set match:** reaches `int(label_set[1:])` only with `k01` to `k10`, since `wanted` comes from a validated iteration. A3 alone is refused, never crashing.
- **Edits accepted silently, but harmless to scoring:**
  - type-free fields that scoring doesn't read: `pack.number`/`sha256`, `decoding`, `scene`, `offsets_m`, `subcell_solids`, extra `prompts` keys;
  - a model id other than S or R, which makes its own cell; the decision reads S and R only;
  - a coherent relabel of tuning to test with the ids updated;
  - an attempt's `finish`, `scored` and raw text, which are re-derived.
- **Stratum and seen retags:** still accepted (noted in delta 1, predates the fold).
- **Freeze:** the manifest's list change only; `__init__.py` and `runcell.py` are now frozen. The duplicate `prompts_test` is still refused.
- **Test prompts reader:** unchanged; every case refused.

## Counts

- 0 BLOCKER, 2 SHOULD-FIX (TE1, TE2), 3 NIT (TE3, TE4, TE5).
- TD1, TD2, TD3, TD4 and TB6: fixed.
- About 3,700 replies and about 2,540 run-file mutations: crashes are only TE1 (10). TE2 and TE3 came from 6 targeted cases.

Scripts: `<scratchpad>/review/delta2/trust/` (`probe1.py`, `probe_d.py`, `pg.py`, `reach.py`, `reach_fzm1.py`, `reach_fzm2.py`, `fuzz3.py`, `hdr2.py`, `fuzzset2.py`, `jsonl.py`, `labels_probe.py`; test copies in `fz/`, `fzm1/`, `fzm2/`; outputs `fuzzset2.out`, `jsonl.out`, `labels_probe.out`).
