# Round 1's fold

The author's folds of round 1's findings, at the fold commit after `748baf9`. The status column is the delta
reviewer's, read from the tree (O25); until the delta round it says `open`.

| Finding | Author's fold | Status |
|---|---|---|
| A1 SHOULD-FIX: §12 item 4 puts capability inside the ceiling | §12 item 4 restated in §6.1 rule 3's terms: the `imagine:` section is every actor's ceiling; an actor's own budget (O184) is its body's capability, keyed by archetype, and both stages refuse past either. No new contract beyond rule 3, so no ruling asked; the owner sees it in the PR | fixed: item 4 now matches §6.1 rule 3 (ceiling intersected with capability, refusal past either) |
| A2 SHOULD-FIX: the code copy is unmarked; field defaults outlive the allowance; ten tests pass `Budget()` | `DEFAULT_BUDGET` carries `TEMPORARY(phase1)`, naming the field defaults too and the real fix (stage 1c's readers move, then both go); the roadmap's Phase 1 row names the file. The ten test sites pass the data's budget. The field defaults stay: `spikes/specgen1b/tests/test_specgen1b_loop.py` (not this step's file) builds `Budget()` | fixed: marker valid (lint_markers catches an unlisted file), roadmap lists it, no bare `Budget()` left in tests; the field defaults' marker names the wrong readers (delta DL1) |
| A3 SHOULD-FIX: `boundaries.md` grows by 29 words | Now 23 (10,645 to 10,668): §10's restatement is cut (§6.3 links the owner instead). The rest is the per-actor contract the brief asks for, with nothing in this step's sections left to cut; named in the PR for the owner | open: +23 words against O22; needs the owner's ruling in the PR |
| A4 NIT: `limits` imports `imagination` | Left: no contract breaks, and moving `Budget` churns its gate row and every importer for no behaviour. Trigger: the agent line, if it moves the budget's type | deferred: NIT, no contract breaks; trigger: the agent line's host passing an actor's budget |
| A5 NIT: §6.3 doesn't link §12 item 4 | §6.3 links it | fixed: §6.3 links §12 item 4 |
| T1 SHOULD-FIX: a 4096-primitive cap costs about a minute in the window | Known gap `an-imagination-budget-s-primitive-cap-can-stall-a-tick`, with T1's numbers; it closes at step 7, whose turn-time budget (O178 Q10, B5) derives the ceiling | deferred: known gap with T1's numbers (phrasing ambiguous, DL3); trigger step 7, but step 7's checklist has no item (DL2) |
| T2, E2 NIT: missing rejection rows | Added: `imagine:` empty and `{}`, `.inf`, `-.inf`, a bool, `5.0e5`, `32.0`, a 400-digit count, `max_name_chars: 0` | fixed: every row asked for is in the new test |
| T3, E1 NIT: rows don't check the code | The `imagine:` rows moved to `test_a_bad_imagination_budget_is_refused_with_its_code`, each asserting its refusal code | fixed: each row asserts its code; a changed expected code goes red (delta, `What I ran`) |
| T4 NIT: mass and extent have no upper bound | Recorded in the known gap above; no bound invented without a source | rejected: no safety hole (T4's own verdict), recorded in the gap; nothing schedules a bound (DL5) |
| W1 SHOULD-FIX, D3 NIT: stage 1's committed runs no longer score at the head | Named in the roadmap row and the PR: stage 1's runs, like stage 1b's, are scored from their recorded commit | fixed: the roadmap row names the refusal and the recorded-commit rule; the README's break list is stale (DL4) |
| N2 NIT: stage 1b's notice unrecorded | The README records it | fixed: the README records the relay (its content is the author's account) |
| D1 NIT: 8fd3045 is red on the replay golden | Left: the golden re-record is the next commit, named in both messages. Trigger: none | rejected: the commits exist; the author's call on a NIT |
| D2, N1 NIT: the budget digested twice; a restore without documents doesn't cross-check limits against the identity | Left for step 9's save format, the reviewers' trigger | deferred: step 9's save format; its checklist has no item yet (DL2) |
