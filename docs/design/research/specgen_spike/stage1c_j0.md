# Spec generator spike, stage 1c: J0, a judge validated before it labels (brief, 2026-12-11)

A model may label in place of the owner only after J0 passes (O154). This brief holds J0's contract and the rules
for a judge's labels in the final test; the stage's contract is `stage1c_brief.md`, and the reviews that shaped this are in
`docs/design/reviews/specgen_stage1c/`. J0 runs only before the final test, and only if its label load needs a judge (O157); R&D is labelled by the
owner. If J0 fails, or doesn't run, the owner labels the final test.
A local judge reached κ 0.04 against the owner on stage 1's labels (`stage1b_plan.md`), which is why none
judges unvalidated.

## 1. What the judge sees

**The renders** come from the label page's own scene (`spikes/specgen1b/labelpage.py`, built on stage 1's
`build3d.py`), captured headless at four fixed views, so the judge sees what the owner labelled on. O100 retired
the static SVG renderer, and none replaces it. A render shows no item id, set or arm. Before J0, the owner checks 20
renders against the page; a render that differs stops J0.

**The judge's input** is the renders, the prompt text and stage 1b's rubric reduced to yes against not-yes. It never
gets the arm, the pipeline, the model's `name` or `intent`, the owner's label, or anything that names the item's set.

**Its reply** is `{"format": "judge-1", "label": "yes" | "not_yes", "reason": ...}`, where `reason`, one of
`stage1c_brief.md` §7's main reasons, is present exactly when the label is `not_yes`. It is checked against that
schema on this side. A malformed reply, a decline, an empty reply or a reply from a model other than the pinned one
is unreadable.

**The caller** follows stage 1b's hosted path (`spikes/specgen1b/hosted.py`): a pinned model snapshot, the key from
the environment, and a reserve-and-settle spend ledger under the owner's cap. It is a new module, since `hosted.py`
is frozen for C2 and sends text only. Its reservation prices each image by the provider's image-token rule, never
by characters.

## 2. Freezing and recording

**Before any label is read,** J0's instrument freezes the model snapshot, the renderer's digest, the four views, and
the seeds that split the 934 labelled items into a development part of 100 and a validation part and draw the
owner's retest. **The prompt and rubric** are tuned on the development part only, where the 50-item cost slice is
also drawn, and freeze before any validation label is read. J0 then runs once on the validation part. Every judge
reply, the model id it reports and every render's digest are recorded (`specgen1c-judge` v1), so any rescore needs
no live call.

## 3. The bar

Agreement depends on the share of yes, so J0 measures Cohen's κ, not raw agreement, and on the population the judge
will label, in each lane: R's C1 candidates and C2's, in the validation part, each population on its own. An unreadable reply counts as the label opposite the owner's.

**The owner's repeatability** is the reference. The owner re-labels 60 C1 candidates in the validation part, 30 from each lane's population,
drawn in proportion to their earlier yes and not-yes labels, blind to those labels and to the judge's; their κ
against the earlier labels, per population, is κ_owner. The diagnostic's 48 of 60 (0.80) is not used: every one of its items was
first labelled not-yes, so it measures only whether a not-yes stays not-yes.

**J0 passes** if, for each population, the one-sided 95% lower bound of κ_judge − κ_owner, by a bootstrap over
both samples, is above −0.10, the owner's margin (O156 (5)). The report also gives agreement per class and per arm.

## 4. A judge's labels in the final test

If J0 passes, the judge labels the final test's bulk. The owner labels a seeded 20% of it (the seed in its
instrument), blind to the judge's label, and on those items the owner's label is the one scored. An unreadable judge
reply goes to the owner. The final test is labelled by the owner in full if, on that 20%, either:
- κ_judge against the owner fails §3's rule with J0's κ_owner; or
- within a lane, the judge's yes rate minus the owner's has a two-sided 95% interval that excludes zero. A lane is
  read against an absolute bar, so a judge that leans yes would make it look ready.

## 5. Owner decisions

- J0's spend cap, set from the 50-item cost slice. The 60 re-labels are accepted (O157 (3)).
