# Stage 1c rulings (O181-O183), round 1: Trust boundary and Determinism lenses

Reviewed: `d8ee2ca` (export `<scratchpad>/rvR_trust`), diff `<scratchpad>/rulings.diff`. Probes ran in a scratch
directory outside the export, since deleted. The export is unmodified.

## What was run

- `pytest specgen1c/tests/test_specgen1c_{records,texts,t2,round}.py --cov=specgen1c --cov-branch`: 214 passed
  (3 min 53 s). Branch coverage: `records.py`, `texts.py`, `t2.py` and `round.py` are each at 100%, with no missing
  lines or branches. So every new refusal in `check_mechanisms`, `check_mechanisms_ran` and `_round` runs under a
  test.
- A probe of `read_run` with hostile headers and samples. Each case below was **refused with `FileRefused`, with no
  crash**:
  - `view` as a list, a dict, an int or a float under T3. `x in VIEWS` on a tuple of str compares by `==`, so an
    unhashable value is safe.
  - `mechanisms` as null or a string.
  - `view` missing.
  - `t3: 1` with the digest recomputed, and `t2: 0`. `type(...) is not bool` catches both, so `True == 1` can't slip
    through.
  - `mechanisms` missing from the pipeline.
  - `calls == []`, a call that is an int, `role` as a list, and `role` as a dict.
- **Order:** `check_header` validates `head["pipeline"]["mechanisms"]` before the sample loop. In every sample,
  `check_sample` (which runs `check_call`: a dict holding `CALL_KEYS`, with `role in ROLES`) runs before
  `check_mechanisms_ran`. Both reads in `check_mechanisms_ran` (`mechanisms["t2"]` and `["t3"]`, and `c["role"]`)
  therefore only ever see checked values.
- **Determinism of the digest:**
  - The digest is independent of key order. A `mechanisms` built as `{"view", "t3", "t2"}` gives the same digest as
    `MECH`, because c14n-1 sorts the keys.
  - c14n-1 tells `true` from `1` (`digest({"t2": True}) != digest({"t2": 1})`).
  - The new code iterates no set and calls no builtin `hash`. The only set is `read_run`'s `seen`, which is used only
    for membership.
- **The template:** `_template` sends `round.part_line` through `feedback.template_fields`, which refuses conversions
  and format specs. The field set must equal `{index, name, source, function, count, on}`, so a positional slot,
  `{name.attr}` or `{name[0]}` changes the set and is refused. `numbered` passes exactly those six names, and
  `ListedPart.source` is a `str`. No `round.part_line` the reader accepts can make `str.format` raise later. Both new
  texts refusals (the geometry line reused, and `part_line` missing) are tested.

## Findings

### BLOCKER
None.

### SHOULD-FIX

**SF-1: `t2.py::Setting` / `t2.py::mechanisms` / `records.py::pipeline`.** Nothing on the writer side holds `view`
to `view.VERSIONS`.

- **Defect:** `Setting.view` is an unchecked `str`. `t2.mechanisms` copies it into the mechanisms block when `rounds`
  is set, and `records.pipeline` digests whatever it is given. The only check is the reader's `check_mechanisms`,
  plus `view.render` at the first round.
- **Failure scenario (verified):** I built `t2t.setting(Model(LIST, GOOD, ...), rounds=True, view="view-2")`.
  - `t2.mechanisms(s)` returned `{'t2': True, 't3': True, 'view': 'view-2'}`, a block the reader refuses.
  - `t2.run_sample` raised `ValueError: no view 'view-2'` from `render` after 2 model calls (the list call and the
    geometry call) had already been made.
  - On a real run, a typo in the view a runner is configured with therefore spends a sample's paid list and geometry
    calls. It then crashes with a `ValueError` rather than a refusal at setup. Any header written before the first
    round would be a file `read_run` later refuses wholesale.
  - Today no runner calls `records.pipeline` (its only callers are tests), so the exposure is latent. O181(2) says
    the block is "derived, not written", and the derivation's source is the one unchecked input.
- **Proposed fix (unverified):** refuse an unknown view where the setting is made, for example a `__post_init__` on
  `Setting` that checks `view in view.VERSIONS`. Alternatively, have `records.pipeline` run `check_mechanisms` on the
  block it digests, so the writer can't produce a header its own reader refuses. Each needs a test.

### NIT

**N-1: `records.py::check_mechanisms_ran` (docstring).** The docstring says "under T2 a list call first". This
function doesn't enforce that: `_check_schedule` (`SCHEDULE = (LIST, GEOMETRY, ROUND)`) does, by running earlier in
`check_sample`. The behaviour is correct. The docstring could name `_check_schedule` as the place that enforces
ordering, so a later reorder of the calls in `read_run` isn't mistaken for safe.

**N-2: `tests/test_specgen1c_round.py::test_a_round_s_bodies_are_one_text_under_two_hash_seeds`.** Coverage checked,
no defect.

- The test runs `setting(..., view=VIEW_1)` (the default) with `LIST`, so it covers the new `round_part_line`
  (source shown) and the `Look.view` path under two hash seeds.
- It doesn't run `view-1a`. `render` builds `view-1a` as a strict prefix of `view-1`: the same line list, without
  `grids.views`. So `view-1a` adds no new ordering source, and the view's own two-seed test
  (`test_specgen1c_view.py::test_the_view_is_one_text_under_two_hash_seeds`, `view-1` only) covers it.
- If `view-1a` ever gains an item of its own, this coverage argument breaks. Parametrizing the round probe over
  `VERSIONS` would keep it honest.

## Checked, no finding

- **Format version:** `specgen1c-run` stays v1 while its header changes shape. O181 records that no stage 1c run had
  been written, and no `specgen1c-run` file or fixture exists in the tree (searched `*.jsonl` outside the excluded
  paths). So there is no old v1 file to break.
- **`t2: false, t3: true` (O182):** the reader accepts it, as the ruling allows, and the tests cover both the accepted
  and the refused combinations. `_check_scored` already forbids a `t2: false` sample with `scored: null`.
- **Header `step` against mechanisms:** the reader doesn't cross-check them, for example a `T2`-step header with
  `t3: true`. Neither the brief nor O181 states such a rule, so I'm not raising it as a defect.
