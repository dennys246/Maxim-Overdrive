# Stage 1b build, delta round 2: Wire integrity

Reviewed: `1de3889..15f2f80` (the delta 1 fold 2bf2782 and the owner's rulings 15f2f80), against the brief, the plan, O101–O103, the README and the checklist's "Spec generator stage 1b" section. Lens: every value that crosses a module or file boundary, traced from its writer to each reader on the shipped path.

What I ran: the scorer and labelpage tests that touch the fold, read-only (`-k "pack or prompts or kind or header or labelled or label_set or estimable or items"`, 34 passed in 176 s); two scratch probes under `<scratchpad>/review/delta2/wire/` (p1: `runset._check_prompts` given a header that names an out-of-range iteration; p2: one run file holding seeds 0 and 7); `shasum` of `pack_01.yaml` compared with the probe report; `git diff 32c9b37 HEAD` over the probe's code paths. No gate run. I didn't touch the sealed directory.

## Statuses of earlier findings (read from the tree)

| Id | Status | Reason |
|---|---|---|
| WB1 | fixed | `runset._one_pack` takes one pack key across every header whose `run.what` isn't `a3-rerun`, so all B arms and C2 share one pack. Tested by `test_a_run_set_reads_one_pack_across_its_b_arms_and_c2` (B0 and B1 on different packs are refused) |
| WB2 | fixed | `scorer.labelled` limits each cell to `prompts.slice_ids(k)` when the set is `kNN`, which is the population `labelsets.iteration_items` draws from. The dev A3 rerun's C0 is no longer divided by 150. The label set reaching `labelled` is held equal to `k{ctx.iteration:02d}` (WD2), so `k` is the context's iteration |
| WD1 | fixed | `scorer.estimable` builds `here` from the key's rows (`_labels` turns them into `drawn` `SampleKey`s, the same five fields `labelsets.write_set` writes), and returns None, "n of m drawn items unlabelled", while any drawn item in the cell has no label. Tested (`1 of 4 drawn items unlabelled`; S cut gives "not drawn in this set") |
| WD2 | fixed | `scorer._labels` refuses a key whose `label_set` isn't the context's (`test`, `kNN`, or none for an A3-only scoring). Tested through the CLI ("isn't this tuning run set's") |
| WD3 | fixed | Plan §4 says 127, the owner's ruling (15f2f80). No test ties the number to `slice_ids`' pool, but none was required |
| WD4 | fixed | O103 rules all three points. Brief §4 step 2 cites O103 (beside `plan_form`), the feedback line says "per cause: O101, O103", and brief §5 says "wherever the draw supports them". Plan §5 still says "for every arm" (new NIT WN3) |
| WD5 | fixed | `runcell.choose_prompts` (frozen) and `prompts.run_ids` own each run's prompts. `runset._check_prompts` holds the header's `prompts.ids` to `run_ids(...)` or to the sealed file's ids in file order (`scorer.prompt_meta` and `runcell.choose_prompts` both read them through `read_test_prompts`), and refuses a sample of any other prompt. Tested. The same class stays open for the seed (new finding WN1) |
| WD6 | fixed | The checklist's W14 row quotes the report's numbers: 60 replies, 60 checked, 0 truncated, 0 violations |
| WD7 | fixed | `test_the_sentences_numbers_are_their_owners_values` asserts `"0 to {reach_cm} cm"` in `("out_of_range","domain")` |
| WD8 | fixed | `Outcome.run` is gone. `git grep` finds no reader of it |
| WD9 | rejected (reason accepted) | The `$functions` line is meant to be there. Nothing has run on the old text, and W14's rerun ran on the current pack hash |
| WB1/WB2 (round 1) | fixed | As above |
| W14 | fixed | The report has `pack` `a2d1e446…`, which equals `shasum -a 256 packs/pack_01.yaml` at HEAD. It also records `arms` B1 and B3, ten `prompts`, `seeds` 0 1 2, `replies` 60, `truncated` 0 and `checked` 60. Every field is one `probe_grammar.probe`/`main` writes. The run commit 32c9b37 differs from HEAD only in the README and the evidence file, so the code that ran is HEAD's. The citation is a problem of its own (WN4) |

## New findings

### SHOULD-FIX

**WN1. `runset.py::load` (with `records.py::_sample_key`): a sample's key seed is never checked against the frozen sample seed, and unfrozen code writes it. One run file with several seeds per prompt is scored as one population.**
Writer: `run.py::_run` (UNFROZEN) sets `seed = inst.seeds["sample"]` and passes it to `runcell.run_cell(seed=...)`, which writes it into every `SampleKey`. For the A3 rerun it also passes it to `runcell.a3_sampler(..., seed)`, which uses it as the actual sampling seed. Readers: `records._sample_key` checks only that it is a whole number. `runset.load` doesn't look at it. `scorer._per_prompt` averages every sample of a prompt.
Failure scenario (probe p2, run): `run_cell` called twice on the same B1 file at seed 0 and seed 7. `runset.load` accepts it (`Context(split='tuning', iteration=2)`), the cell holds 4 samples on 2 prompts with seeds `[0, 7]`, and each prompt's rate averages two samples. If a later edit to `run.py` (left unfrozen for C2's client) changes the seed, the A3 rerun is sampled at a seed the plan doesn't name and is scored without a refusal. For the B arms the key would then mislabel samples that `b_arm_sampler` actually drew at `inst.seeds["sample"]`. This is WD5's class (unfrozen code decides the scored population and scoring doesn't check it), and it contradicts `freeze.py`'s new docstring: "none of them decides a verdict", "which prompts it samples are frozen".
Proposed fix (unverified): `runset.load` refuses any sample whose `key.seed` isn't `inst.seeds["sample"]`, or the seed moves into `runcell` (frozen) so `run.py` can't choose it, or both.

**WN2. `runset.py::_check_prompts` → `prompts.run_ids` → `prompts.slice_ids`: a header iteration outside 1..`max_packs` crashes the scorer instead of refusing.**
`records._check_header` accepts any whole-number `run.iteration` on a tuning run. `slice_ids` raises `ValueError` outside 1..10, and `scorer.main` catches only `FileRefused`, `FileExistsError`, `FreezeRefused` and `FrozenMismatch`.
Failure scenario (probe p1, run): a run header with `iteration: 0` or `11` gives `ValueError: iterations count from 1 to 10 (plan §4), not 0` as a traceback, not a `scorer: refused:` line. TD2's new docstring promises "a refusal, never a crash". The shipped writer can't produce such a file (`choose_prompts` raises first, before any header is written), so the trigger is a hand-edited or corrupted file.
Proposed fix (unverified): `_check_header` holds a tuning iteration to `1 <= k <= max_packs`, or `_check_prompts` turns `ValueError` into `FileRefused`.

### NIT

**WN3. `stage1b_plan.md` §5: the fault-sample line still reads "(brief §5 reports C0 for every arm)".** Brief §5 now says "wherever the draw supports them" (O103), and the code reports C0 for C2 at the test and for an iteration's B arms as not estimable. This is the plan line WD4 cited, and the fold didn't change it. A reader of the plan meets the old contract. Fix: cite O103 there (owner text).

**WN4. `build_delta1_fold.md`, the W14 row: it cites "the mini at 32c9b37", a WIP commit that isn't an ancestor of the branch** (`git merge-base --is-ancestor` is false). Once the branch is pushed, nobody else can resolve it, and the report itself names no commit. The code paths are identical to HEAD (diff: README and the evidence file only), so nothing is wrong today, but the citation can't be checked. Fix: cite a reachable commit (2bf2782 carries the same code), or say the code paths are HEAD's.

## Wire table (values the fold adds or changes)

| Value | Writer | Readers | Held? |
|---|---|---|---|
| Header `run` {what, split, iteration} | `run.py::_run` → `runcell.header` | `records._check_header` (WHATS, iteration only on tuning), `runset._check_what`, `_check_prompts`, `_context` | yes, except an out-of-range iteration crashes (WN2) |
| Header `pack.key` vs arm and kind | `runcell.header` | `runset._check_what` (b-arms on a pack, a3-rerun on `stage1-a3`), `_one_pack` (B arms and C2 share one) | yes (WB1, TD3) |
| Header `prompts.ids` | `runcell.choose_prompts` (`run_ids`, or the sealed file's ids in order) | `records._check_tree_fields` (a list of text), `runset._check_prompts` (equal to `run_ids` or `prompt_meta`'s `test_ids`; samples a subset) | yes (WD5) |
| Header `prompts.source` and `sha256` | `choose_prompts` | none | not read; the ids are the check |
| `src_tree`, `spike_tree`, `lockfile`, `data_sha256` | `provenance.provenance` | `records._check_tree_fields` (typed), `provenance.drift` (unguarded, relying on that typing) | yes (TD2) |
| Sample `key.seed` | `run.py` (unfrozen) → `run_cell` | `records._sample_key` (whole number only); nothing else | **no** (WN1) |
| `Outcome.run` | removed | none | yes (WD8) |
| Label key rows {pack, model, arm, prompt_id, seed} | `labelsets.write_set` (`key.record()`) | `labels.read_key`, `scorer._labels` → `drawn` → `estimable` | yes (WD1) |
| Key `label_set` | `scorer._draw` (`kNN` or `test`) | `labels.read_key` (SET_NAME), `scorer._labels` (equal to the context), `labelled` (`int(label_set[1:])` → slice) | yes (WD2, WB2) |
| `labelled` population | `prompts.slice_ids(k)` | `estimable`, `_rate`, the row's `samples` | yes; the same draw population as `iteration_items` |
| `estimable` reasons | `scorer.estimable` | the report; O103 and README text | yes; matches O103 (3) and the README |
| Probe report fields | `probe_grammar.probe`/`main` | `evidence/probe_grammar_S.json`, the checklist and the fold doc | yes; pack hash equals HEAD's; commit citation unreachable (WN4) |
| Page items `prims` | `labelsets.page_prims` (`Box.min_m`/`max_m` 3 floats; `Cylinder` c 2, z 2, r float; rgb from `Material.color_rgb: tuple[int,int,int]`, or 255,0,255) | `labelpage._items` → `_prims_ok`/`_prim_ok` (exact keys, vector lengths, finite numbers, rgb as 3 bytes, ids unique) | yes; every value `page_prims` can write passes |
| Brief §4/§5, O103, README, checklist | the fold and the owner | readers | yes, except plan §5's "every arm" (WN3) |
| `freeze.FROZEN`/`UNFROZEN` | `freeze.py` (`runcell.py` and `__init__.py` now frozen) | `freeze.check` | yes; the docstring's "none of them decides a verdict" overstates while `run.py` sets the seed (WN1) |

## Counts

New: 0 BLOCKER, 2 SHOULD-FIX (WN1, WN2), 2 NIT (WN3, WN4). Earlier findings: WB1, WB2, WD1–WD8 and W14 fixed; WD9 rejected with its reason accepted. None open.
