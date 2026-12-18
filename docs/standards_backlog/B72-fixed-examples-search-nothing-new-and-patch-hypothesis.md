---
version: 1
id: B72
slug: fixed-examples-search-nothing-new-and-patch-hypothesis
title: Fixed examples search nothing new, and lean on a private Hypothesis function (hypothesis-seed, 2026-12-17)
date: '2026-12-17'
rule: Tests are deterministic and fast
lands_with: 'the owner rules on a scheduled run of the property tests with random examples (proposed with O193), or a Hypothesis release on a lock move offers a public way to turn local constants off'
status: open
---
O193 fixes every Hypothesis test's examples, which costs two things.

- **No new examples.** A property test now checks the same cases on every run. It catches a regression in those
  cases, but it no longer searches for new failures. Before, local runs drew fresh examples each time. The cost
  showed before the fix: the intent-log fuzz's shared-object defect surfaced only now and then, on random draws.
  - **Proposal:** a scheduled job runs the property tests with random examples and reports what it finds.
  - Each failure it finds becomes a fixed `@example`, or a unit test, plus the fix.
  - Not built: the owner's call.
- **A private function.** The profile replaces `hypothesis.internal.conjecture.providers._get_local_constants`.
  `tests/_hypothesis_profile.py` lists every private name it relies on.
  - A release that moves one fails loudly.
  - A release that adds a public setting wouldn't tell us, and the patch would outlive its reason.
  - The upstream ask is drafted, not posted: `docs/design/reviews/hypothesis_seed/upstream_hypothesis_local_constants.md`.
  - Check its answer, and Hypothesis's changelog, at each lock move.
