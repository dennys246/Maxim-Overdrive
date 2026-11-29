# Spec-gen stage 1 results: Wire integrity review

I reviewed the worktree `specgen-score` (branch `phase6/specgen-results`, base `a5cf4bd`) without editing it. The only thing I wrote was `<scratchpad>/review_wire/boxes.json`.

**Verdict:** one BLOCKER (a headline count that is wrong by a factor of two), three SHOULD-FIX and five NITs. The citations, the records and the posthoc `boxes` output all hold.

## BLOCKER

**B1. `results.md` § "What ran", Scoring bullet: "0 of 25,600 disagree" is wrong.**
- The real count is 12,800 samples. That is 8 cells × 1,200 dev plus 8 cells × 400 held-out, which is also the plan's own figure (plan §4, "That gives 12,800 generations").
- `score.py::m1` counts `recorded_class_disagrees` once per sample (`sum(... for s in samples)`).
- The class breakdowns sum to 9,600 in `scores/dev_full.json` and 3,200 in `scores/heldout_full.json`. The JSONL files hold 1,200 or 400 sample lines each.
- `recorded_class_disagrees` is 0 in both splits, so the zero itself is true.
- **Failure scenario:** a reader takes the doubled denominator as twice the evidence, or tries to reconcile 25,600 with §4's 12,800 and can't. A headline verification number has to be the one the code computed.
- **Fix:** "0 of 12,800 (9,600 dev, 3,200 held-out)".
- **What I ran:** a parse of all 16 JSONL files, the sums of `m1.classes`, and a read of `score.py:227`.

## SHOULD-FIX

**S1. `results.md` § "What ran": the `score.py --check` digest doesn't match the committed output, so the claim can't be checked from the tree.**
- `score.py::check` hashes two temporary outputs and then deletes them. It writes them the same way as `main` does (`json.dumps(sort_keys=True, indent=1) + "\n"`).
- The committed `scores/dev_full.json` has SHA-256 `f8c8a537…73de`. The digest quoted in results.md is `aef16915…4428`.
- So the check ran with flags that differ from the ones that produced `dev_full.json`, or on different code. The likely cause is that it ran without `--m3 --m5`. The committed JSON contains `m3` and `m5`.
- The run log isn't committed, and neither results.md nor the JSON names the command or flags. Nothing in the tree ties the PASS to the committed numbers.
- "What this is" goes further: "reproducible from the committed records (`score.py --check` passed)". `--check` shows determinism across hash seeds. It does not show that the committed file reproduces.
- **Fix:**
  - State the exact commands used for `dev_full.json`, `heldout_full.json` and `--check`.
  - Either rerun `--check` with the same flags (its digest should then equal `f8c8a537…`), or say plainly that the check covered a different flag set.
- **What I ran:** `shasum -a 256 scores/*.json`, and a read of `score.py` lines 514–570.

**S2. `spikes/specgen/posthoc.py::slack`: `scores/posthoc_slack.json` can't be regenerated from the tree, and the docstring's input isn't defined.**
- The docstring's command needs `--labelling-dir <dir>`, which by design stays out of the tree until the labels land, and `--labels <all-yes.jsonl>`.
- Nothing says how the all-"yes" labels file is built: which keys, whether it covers all 218 rendered items or only the paired set, and what format. It isn't committed and no code produces it.
- Even after the sheet is committed, a reader can't reproduce Post-hoc 1's shares (1.00 / 0.955 / 0.045 / 0) without reverse-engineering that file.
- **Fix:** have `slack` build the all-"yes" labels in-process from the labelling key, or commit the generator and describe it in results.md.

**S3. `results.md` § M1 table: two held-out rates are misrounded.**

| Cell | Table says | `heldout_full.json` | Rounds to |
|---|---|---|---|
| R-A0 held-out | 0.52 | 0.5145 | 0.51 |
| R-A2 held-out | 0.70 | 0.6948 | 0.69 |

- I checked every other M1 cell and interval against the JSON, and they match.
- The comparison claim ("held-out agrees with dev … within its interval") still holds with the corrected numbers.
- **Failure scenario:** the table is the result of record, and a reader diffing it against `scores/` finds numbers the scorer never produced.

## NIT

- **N1. "M3 and M5" section and "Owed" cite "§6's last line" for `docs/known_gaps.md`.** That line actually says the gaps go to `docs/architecture.md`. The move is documented (architecture.md line 51 points to `known_gaps.md`, "moved there on 2026-11-22"; `known_gaps.md`'s header says the same), so the reading is right. Say that §6 names `architecture.md` and that the gaps' owner has since moved. Also, `known_gaps.md` has no row labelled "D34". The matching row is the "fits in the world can depend on the rig" bullet, which cites D34, so name it by its lead.
- **N2. "What ran" names `m5_golden_c6d4f10.json` as a bare filename.** It lives at `spikes/specgen/m5_golden_c6d4f10.json`; give that path. The claim itself holds: `dev_full.json` `m5.engine = {"matches": "c6d4f10", "src_tree": "f52d5a8b…"}`, and `git rev-parse a5cf4bd:src` = `f52d5a8b48f2…`.
- **N3. `posthoc.py::main`: `slack` without `--labelling-dir` or `--labels` crashes inside `score.read_labels(None, None)`** instead of giving an argparse error. Make them required for `slack`.
- **N4. `posthoc.py::slack` draws with `random.Random(0)`.** Plan §7 says "every bootstrap and draw uses one seeded `numpy.random.Generator`". Post-hoc is outside the pre-registration, so this isn't a breach, but using the same generator would keep scoring code uniform.
- **N5. § M2, "in 82–94% of each spec's authored volume": the value is a mean of per-spec fractions** (`m2_thin_fraction_mean_of_specs`: 0.819 to 0.936 across cells). It is not a bound on each spec. Suggested wording: "on average, 82–94% of a spec's authored volume".

## Checked and holding

**Links.** Every relative link in results.md resolves from `docs/design/research/specgen_spike/`: `plan.md`, `../../../../spikes/specgen/errata.md`, `…/runs/`, `…/posthoc.py`, `scores/*.json`, `docs/known_gaps.md` and `docs/roadmap.md`.

**Commits and trees.**
- `397e8db`, `a5cf4bd` and `c6d4f10` are commits. `f52d5a8` is a tree and equals `a5cf4bd:src`.
- `397e8db` is an ancestor of `a5cf4bd`. `src` changed between them (41 files), so the claim "re-derived on that engine, agrees with 397e8db" is a real cross-commit check.

**JSONL headers and counts.**
- All 16 files have exactly 1 header, then 1,200 (dev) or 400 (held-out) samples.
- Each holds every (prompt, seed) exactly once: 150 or 50 prompts × seeds 0–7. That includes the resumed S-A3 dev file.
- Every header records:
  - `simcore_commit` `397e8dbc…`;
  - runtime `b10621-c1d0e7a00`;
  - the same lockfile hash, data digests and `frozen` map;
  - weights SHA-256 per model, equal to `freeze.sha256` (S `10cc391b…`, R `6b0a101b…`) and to every sample's field.
- `freeze.sha256` passes `shasum -c`.
- Window logs: S ran from 2026-11-22T22:00 to 2026-11-24T04:08, with the cut during S A3 dev. R ran from 2026-11-24T04:08 to 2026-11-27T17:09. Both match the text.

**Plan and errata citations.** Each says what results.md attributes to it:
- §3: feedback carries only the code.
- §5: D34 (`too_small` passes M1), the 300 cm grammar note, and M6, M8 and M9.
- §6: the rules, P = 0.8, and the Δ ≈ 0.25 power note.
- §7: labels committed as their own file.
- §8: the list.
- E8: M9 per good spec is computed on the labelled set.
- E11: 320 items, only M1 passes rendered.

**Numbers I re-derived.**
- From the runs: paired M1 passes are 67 (S) and 116 (R). The labelling sheet comes to 183 + 23 + 12 = 218, as claimed.
- From the scores JSON:
  - L = 63/120, H = 106/120, rule 2 margin 0.008;
  - A3 class counts, and S-A2's 637 `out_of_range`;
  - M2 ranges, M3 table, M5 counts (577 and 732 lit; 126 and 183 censored) and integrity means;
  - M7, M8 rates by break, M9 table and the 599 and 119 four-attempt counts.
- The f01 seed 0 raw reply does contain `max_cm [40,40,8]`.

**`posthoc.py boxes`.** I ran `.venv/bin/python spikes/specgen/posthoc.py boxes --runs spikes/specgen/runs`. Its output is byte-identical to `scores/posthoc_boxes.json`, and every Post-hoc 2 number matches it (487 = 219 + 165 + 103; 638 / 584; 150 of 637; R 40 / 30). I didn't run `slack`, per the brief.

**The rename.**
- The diff is the def plus two call sites in `score.py`.
- No caller of the old name `_is_good` remains anywhere in `.py`, `.md`, `.sh`, `.toml` or `.yaml`, including `spikes/specgen/test_spike.py`.
- The new name `is_good` is called from `score.py` (2 sites) and `posthoc.py:75`.
- It is a pure rename, so "no number moves" holds by construction. But the committed outputs record no scorer commit or digest, so "scored at `a5cf4bd`" can't be checked from the outputs (see S1).
