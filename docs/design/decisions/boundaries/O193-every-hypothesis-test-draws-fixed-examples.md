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

- **Why.** Property tests drew random examples everywhere but GitHub Actions, where Hypothesis loads its `ci` profile. A
  failure must reproduce when the test runs alone, on the Python minor version that found it: between 3.12 and 3.14, 7
  of 32 property tests drew different examples, and CI's gate runs both (O188). A fixed seed doesn't fix a defect
  like the flaky intent-log fuzz's; 458d0f8 does.
- **1. The profile.**
  - `derandomize=True`, so no example database; `deadline=None`; `too_slow` suppressed. CI already ran with these
    (and printed a reproduction blob, which a rerun on the same minor version doesn't need).
  - The root `conftest.py` loads it, because the test paths include `spikes/*/tests`.
- **2. No local constants.**
  - Hypothesis mixes into about one choice in twenty literals it mines from every imported non-test module of the
    tree.
  - With derandomize alone, 4 of 5 fuzz tests drew different examples run from their own files than with the whole
    suite collected. With the pool empty, all 5 drew identical examples in both runs, and again with every `simcore`
    module imported first.
  - The profile replaces the private `providers._get_local_constants` and clears its cache. Loading raises if a
    release removes either, so the drift job (O32) turns red. `tests/_hypothesis_profile.py` lists every private name.
  - Rejected: freezing the pool after importing every module. It keeps the mined literals, but every test's examples
    would move whenever a literal anywhere in `src/` changed.
- **3. The guards.**
  - Collection refuses a test that sets `derandomize=False`, a deadline, or a health-check list without `too_slow`,
    or uses `@seed`.
  - A scan of every test path refuses those, and any other profile, inside test bodies, where collection can't see.
- **4. The reach the pool gave.**
  - Over the 15 `@given` files against five random seeds, the profile missed four branches every seed reached: three in
    `spikes/specgen1b/reply.py`, reached by its unit tests, and a non-mapping material table, now reached by an
    enumerated test.
- **5. Not done.** B72 holds both, with triggers: a scheduled run with random examples (the owner's call), and the
  upstream ask for a public setting, drafted in `docs/design/reviews/hypothesis_seed/`, not posted.
