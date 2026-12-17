---
version: 1
id: O193
slug: every-hypothesis-test-draws-fixed-examples
title: 'Every Hypothesis test draws fixed examples: one profile for the whole tree, with no local-constants pool (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
---
**Every Hypothesis test draws fixed examples: one profile for the whole tree, with no local-constants pool (owner,
2026-12-17).** Source: the owner's answer to the hypothesis-seed session, which measured the pool on Hypothesis
6.170.15. `tests/_hypothesis_profile.py` holds the profile and its reasons, and the root `conftest.py` loads it.

- **Why.** Property tests drew random examples everywhere but GitHub Actions, where Hypothesis loads its `ci`
  profile. A failure the gate finds must reproduce when the test runs alone. A fixed seed doesn't fix a defect like
  the flaky intent-log fuzz's; 458d0f8 does.
- **1. The profile.**
  - `derandomize=True`, so no example database; `deadline=None`; `too_slow` suppressed. CI already ran with these.
  - The root `conftest.py` loads it, because the test paths include `spikes/*/tests`.
- **2. No local constants.**
  - Hypothesis mixes into about one choice in twenty literals it mines from every imported module of the tree that
    isn't a test file.
  - With derandomize alone, 4 of 5 fuzz tests drew different examples run from their own files than with the whole
    suite collected. With the pool empty, all 5 drew identical examples in both runs, and again with every `simcore`
    module imported first.
  - The profile replaces the private `providers._get_local_constants`. Loading raises if a Hypothesis release removes
    it, so the drift job (O32) turns red instead of the tests quietly drawing unfixed examples.
  - Rejected: freezing the pool after importing every module. It keeps the mined literals, but every test's examples
    would move whenever a literal anywhere in `src/` changed.
- **3. The guards.**
  - Collection refuses a collected test that sets `derandomize=False` or uses `@seed`.
  - A scan of every test path refuses those, and any other profile, inside test bodies, where collection can't see.
- **4. The reach the pool gave.**
  - Measured over the 15 `@given` files against five random seeds, the profile missed four branches every seed
    reached: three in `spikes/specgen1b/reply.py` and a non-mapping material table. Explicit `@example`s and an
    enumerated section test reach them.
- **5. Not done.**
  - A scheduled job that runs the property tests unfixed, to search for new failures, is proposed for the owner to
    rule on.
  - An upstream issue asking Hypothesis for a public setting that turns the pool off is drafted in
    `docs/design/reviews/hypothesis_seed/`, not posted.
