---
version: 1
id: O191
slug: sem-5a-intent-log-v1-per-lane-entries-and-the-slot-policy
title: 'The SEM 5a half: intent log v1 with per-lane entries and per-tick lane chains; unbound lanes reported, bound lanes refused (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
amends:
- O152
---
**The SEM 5a half: intent log v1 with per-lane entries and per-tick lane chains; unbound lanes reported, bound lanes
refused (owner, 2026-12-17).** Source: the owner's answers to the SEM 5a session's opening questions, each the
recommended option, on `sem_5a_half.md` items 2 and 3 and the version clash with the merged 5b design. The rulings
are stated in their owner sections, `sem_stimuli.md` §5 and `boundaries.md` §6.3.
- **1. The version.** The 5a half takes `intent log` v1, with a migration that reads a v0 log's null slots as "no
  lanes". `bodies.md` §6.1 and §12 claimed v1 for 5b; they are corrected in place to "the next after 5a's" (v2), and
  §6.1's "the v0 golden stays as the format-version refusal fixture" becomes "is refused by its vocabulary": the
  migration means a v0 log is no longer refused by format version. `sim_core.md` §14, the format's owner, is
  corrected in place the same way, with the tick line's new member, though the 5a brief didn't list it (owner, same
  day).
- **2. Per-lane typing.** The header's `lanes` slot becomes a list of per-lane entries (the lane's name, its
  `derivation_version` and its producers, the sorted `(law, version)` set), compared by name, so a replay names the
  lane whose key changed. Each `tick_digest` line carries a `lanes` map of each lane's chain after that tick, empty in
  every shipped world, so a replay names the first tick a lane's values differ.
- **3. The filled-slot policy.** `sem_stimuli.md` §5's rule governs filled slots: a changed lane is reported when no
  NPC bound it and refused when one did. This amends O152 (2) ("reported, never refused") for bound lanes. The refuse
  side waits for `phase1/agents`, the first step that logs bindings (checklist "The agent line's PR").
