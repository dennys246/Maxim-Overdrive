# Fold note: the Architecture delta on fc081f9d (fuel-objects into fuel-store)

The report is `merge_fuel_objects_4d2c_architecture.md`: 0 BLOCKER, 1 SHOULD-FIX, 1 NIT. The merge resolution held
(refusal numbers, contracts, `test_formats.py`, the generated files); both findings are below. Each status is the
author's, set after the owner's ruling or pending the reader's check, as O25 requires it be marked.

| Finding | Status | Where |
|---|---|---|
| As1, SHOULD-FIX: nothing holds `RefusalCode`'s order to main's | deferred (the author's status, recording the owner's ruling, 2026-12-29: "ratchet on its own branch"). Reason: the guard protects main's codes, not 6.0b's. Trigger: the branch `phase1/refusal-ratchet`, from main, whose test compares the codes main has with the tree's order, red first with a plant that moves a published code | `tests/test_refusals.py` on that branch |
| As2, NIT: the PR (4) note's last clause reads backwards | fixed (the author's status; for the reader to confirm): the clause now reads "Until #200 is on main, main's codes go before them in any merge; once it is, their numbers are frozen like any other", the reader's wording | `docs/plans/checklists.md`, "PR (4), the fuel refusal codes' numbers" |

Until the ratchet branch lands, a merge that touches `RefusalCode` is resolved by hand as fc081f9d was: main's
published codes keep their places, and the branch's codes follow.
