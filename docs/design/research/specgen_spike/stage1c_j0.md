# Spec generator spike, stage 1c: J0, a judge validated before it labels (brief, 2026-12-11)

A model may label in place of the owner only after J0 passes (O154). This brief holds J0's contract; the stage's
contract is `stage1c_brief.md`, and round 1's findings that shaped this are in `docs/design/reviews/specgen_stage1c/`.
J0 runs before T1. If it fails, or doesn't run, the owner labels every test.

## 1. What the judge sees

**The renders** come from the label page's own scene (`spikes/specgen1b/labelpage.py`, built on stage 1's
`build3d.py`), captured headless at four fixed views, so the judge sees what the owner labelled on. O100 retired
the static SVG renderer, and none replaces it. Before J0, the owner checks 20 renders against the page; a render
that differs stops J0.

**The judge's input** is the renders, the prompt text and stage 1b's rubric reduced to yes against not-yes. It never
gets the arm, the pipeline, the model's `name` or `intent`, the owner's label, or anything that names the item's set.

**Its reply** is `{"format": "judge-1", "label": "yes" | "not_yes", "reason": one of stage1c_brief §7's main
reasons}`, checked against that schema on this side. A malformed reply, a decline, an empty reply or a reply from a
model other than the pinned one is unreadable.

**The caller** is stage 1b's hosted path (`spikes/specgen1b/hosted.py`): a pinned model snapshot, the key from the
environment, and its reserve-and-settle spend ledger under the cap the owner sets.

## 2. Freezing and recording

Before J0 reads any label, its instrument freezes: the model snapshot, the prompt and rubric text, the renderer's
digest and the four views. The 934 labelled items split by a seed in the instrument into a development part of 100
items and a validation part. The prompt is tuned only on the development part, and the 50-item cost slice is drawn
from it. J0 runs once on the validation part. Every judge reply, the model id it reports and every render's digest
are recorded (`specgen1c-judge` v1), so any rescore needs no live call.

## 3. The bar

Agreement depends on the share of yes, so J0 measures Cohen's κ, not raw agreement, and on the population the judge
will label: R's C1 candidates among the validation part.

**The source of the bar** is the owner's own repeatability on that population. The owner re-labels 60 of R's C1
candidates, drawn by a seed in the instrument from the validation part across both classes, blind to their
earlier label and the judge's; their κ against the earlier labels is the bar. The diagnostic's 48 of 60 (0.80) is
not used: every one of its items was first labelled not-yes, so it measures only whether a not-yes stays not-yes.

**J0 passes** if the judge's κ against the owner on R's C1 candidates in the validation part, with each unreadable
reply counted as a disagreement, has a one-sided 95% lower bound at or above the owner's κ. The report also gives
agreement per class and per arm.

## 4. If J0 passes

The judge labels a test's bulk. The owner labels a seeded 20% of it (the seed in that test's instrument), blind to
the judge's label. An unreadable judge reply goes to the owner. If the judge's κ against the owner on that 20% has a
one-sided 95% upper bound below J0's bar, the test is labelled by the owner in full and its report says so. T4's
trigger reads the owner's labels only.

## 5. Owner decisions

- J0's spend cap, set from the 50-item cost slice.
- The 60 re-labels, about an hour of the owner's time, which this bar needs.
