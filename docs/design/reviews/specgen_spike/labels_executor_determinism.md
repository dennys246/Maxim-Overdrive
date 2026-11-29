# Labels round 1: Executor, and Determinism and replay (2026-11-29)

Verbatim, except scratch and home paths redacted to `<scratchpad>` and `<home>` (no personal details in the tree). Reviewed: the uncommitted diff on `phase6/specgen-labels` at base `dbdb405`.

---

## Review: phase6/specgen-labels uncommitted diff (Executor, Determinism and replay)

I checked every number against `dev_labelled.json` and `posthoc_slack.json`. Where the JSON doesn't hold the per-sample breakdown, I recomputed it with `score.py`'s own functions (`load`, `read_labels`, `is_good`, `degenerate`, `labelling.draw`), using the worktree `.venv` in about 3 minutes. I did not do a full `score.py` rerun.

The scratch scripts are in `<scratchpad>`, as `chk.py` and `rev_ed_rebuild/`. That scratchpad is shared with the author session. I wrote `chk.py` with `cat >`. If the author had a `chk.py` there, I overwrote it.

The worktree is unchanged. No `__pycache__` newer than `compare.py` appeared under `spikes/`.

### BLOCKER

**B1. `results.md` M9 "Per good spec" and `score.py::m9`: S-A3's figure mixes in M8's impossible-prompt items, and the comparison drawn from it doesn't hold.**
- The quoted values match the JSON:
  - S-A3: 22,339.9 tokens and 66.05 s.
  - R-A3: 11,176.9 tokens and 249.94 s.
- How the code gets them: `m9` takes every labelled sample of the cell, `s.key in good`.
- For S-A3 that is 79 samples: 67 paired plus 12 M8. Its 10 "good" specs are 7 paired plus 3 M8 items labelled "yes".
- On those 3 M8 items, "yes" answers a different question, "closest fit" (E11), and they come from impossible prompts. R-A3's cell holds only its 116 paired samples, so the two cells measure different populations.
- The numerator also leaves out every sample that failed M1. That cost is the bulk of S's spend: 53 of its 120 paired samples failed M1, and 599 of 1,200 S-A3 samples used all 4 attempts.
- Recomputed on the paired set only (verified with `chk.py`):

  | Basis | S-A3 per good spec | R-A3 per good spec |
  |---|---|---|
  | M1-passing labelled samples, 7 and 20 good | 27,165 tokens, 74.4 s | 11,177 tokens, 249.9 s |
  | All 120 paired samples, failures' cost included | 84,379 tokens, 258.0 s | 12,754 tokens, 278.3 s |

- Failure scenario: the sentence "A good spec from R costs half the tokens and almost four times the wall time on the mini" goes into the O58 minimum-hardware budget (plan §9.3). On the cost a caller actually pays per good spec, R's wall time is about equal to S's (1.08×), not four times, and R uses about 0.15× S's tokens.
- E8 and E17 are owner-confirmed as "the labelled set", so the cut itself is a reading, not a code bug. Folding M8 into S-A3's cell, and drawing a comparative claim from it, is not covered by that reading.
- Proposed fix (unverified as code): compute per-good-spec over the paired set for A3 (and the trend set for A0–A2), excluding M8. Report it on both bases, or ask the owner which basis E8 meant. Either way, the sentence must not stand as written.

### SHOULD-FIX

**S1. `docs/roadmap.md` Phase 6 row: "a redesign is to follow as a new pre-registered round (owner, 2026-11-28)".**
- That ruling came before §6 was known. In `results.md` "Labelling" and in the README it covers redoing the labelling after the SVG painter-order fault.
- The roadmap now reads as if the owner had already chosen the next step under rule 3. That contradicts `results.md`, "What this is, and isn't" ("It doesn't choose the next step") and "Owed" ("The owner's call under rule 3 … what, if anything, comes before stage 2").
- Failure scenario: the planning session reads the roadmap and treats "redesign round" as decided.
- Fix: scope the clause to the labelling and rendering redesign, or drop it.

**S2. `results.md` Post-hoc 1, "The plan's power note expected a Δ under about 0.25 to fall to rule 3. Δ here is larger".**
- This is restored pre-labels text. "Here" means the best case (0.358). The same document now reports the measured Δ as 0.108, which is under 0.25.
- Failure scenario: a reader takes "Δ here is larger" as a claim about the measured Δ, which is false.
- Fix: say "Δ's best case (0.358) is larger".

### NIT

- **N1. M6 table, row "Paired, S-A3 | 65".** These are the plain prompts only; `hard: shape` is in its own row. §6 says 67 pass M1. Label the row "plain", or add "excluding `hard: shape`", so 65 vs 67 doesn't look like an error. The same applies to R (113 vs 116).
- **N2. §6, decided: "Rule 1 needs L's lower bound at P, and rule 2 H's".** It leaves out rule 2's second condition (Δ excludes zero, H higher), which `score.py::decision` checks. The conclusion is unaffected.
- **N3. Reproduce: "`--check` printed `3dc7a040…007ba6` twice".** No log of it exists in `_durable/specgen_stage1_score/`; I grepped for `3dc7a040`. This is the same evidence gap as the earlier delta round's N1. The digest itself matches the committed file.
- **N4. README rebuild section.** It covers the page only. `compare.py` and `reference.py` need `items.json`, `reference.py`, `build3d.py` and `gpu_counts2.json` in the cwd, which isn't stated. `gpu_counts2.json` came from a browser and can't be regenerated by any command given, so the "0.21%" check can be rerun only against that recorded file. Say so.

### Verified, no finding

- **Header claims:** rule 3. L is 0.058 [0.008, 0.125], H is 0.167 [0.083, 0.267], Δ is 0.108 [0.025, 0.200]. Without `template` (13 prompts), L is 0.10 [0.00, 0.23] and H is 0.23 [0.08, 0.40]. Both lower bounds are under 0.09.
- **§6 table:** I recomputed it from samples:
  - S-A3: 67 pass M1, 63 not degenerate, 7 good.
  - R-A3: 116 pass M1, 106 not degenerate, 20 good.
  - One R-A3 sample labelled "yes" is degenerate.
- **Failure classes:**
  - S-A3: 53 fail M1, 4 are degenerate (labelled 2 partly, 2 no), and 56 are labelled partly (39) or no (17).
  - R-A3: 4 fail M1, 10 are degenerate, and 86 are labelled partly (71) or no (15).
- **M6:**
  - Totals: 34 yes, 139 partly, 45 no, and 156 labels carry a note.
  - Paired rates: S 0.11 [0.03, 0.21], R 0.19 [0.09, 0.29]. Hard-shape counts: S 0/0/2, R 0/3/0.
  - Trend counts and rates are as stated.
  - The labels file has 218 unique ids, equal to the sheet's ids.
- **M8 closest fit:** 3 yes, 7 partly, 2 no; 0.25 [0.00, 0.55] over 8 prompts.
- **Slack:** best-case L 0.525 [0.417, 0.633], H 0.883 [0.808, 0.942], Δ 0.358 [0.233, 0.475]. Rule 2 holds in 101 of 106 for k = 1, and 368 of 5,565 (0.066) for k = 2. For k = 3 to 6, 0 of 200 each, not exact. `posthoc.py` reads draws, not labels.
- **Lesson 50:** every number matches. The 27B and 4B sizes match plan §2.
- **`dev_labelled.json` vs `dev_full.json`:** the only differences are the added `decision`, `m6`, `m8_closest_fit` and `m9.*.per_good_spec_labelled_set`, plus `m5.engine.src_tree`. That tree is `744ee08`, equal to `git rev-parse dbdb405:src`, and `matches` is `c6d4f10`.
- **SHA-256 values:** `dev_labelled` is `3dc7a040…`, `posthoc_slack` is `40394ed6…`, and the page is `579afac8…`.
- **"135 of 218":** I reran `detect.py runs labelling` and it prints ">0 in 135".
- **`compare.py` (runpy changed to import):** it is behaviour-preserving. I ran the `_durable` original and the new version side by side in a scratch directory, and the outputs are byte-identical: worst miss 0.21% (r271), 52 parts wholly inside a later part, 52 drawn with zero pixels. The tools other than `compare.py` are byte-identical to `_durable/specgen_stage1_score/label_page_tools/`.
- **README rebuild commands:** they work as written from `spikes/specgen/` with the worktree venv. `labelling.py` wins over the `labelling/` namespace directory because that directory has no `__init__.py`. The rebuilt `label.html` sha256 equals the committed page's, `579afac8…2cc198`.
- **Privacy:** I scanned `results_*.md`, lesson 50, the README, `results.md`, the labelling jsonl files, the tools and `label.html` for `<home>`, the owner's name, Tailscale and `.ts.net` addresses, private IPs and `file://` URLs. The only hits are the placeholder `<scratchpad>` and an earlier review's description of its own privacy grep. Nothing private.
- **Not run:** `records.py index` (it writes the tree) and the gate.
