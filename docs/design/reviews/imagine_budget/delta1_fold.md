# Delta 1's fold

The stop rule: no round follows the delta round, so these folds are the author's and unreviewed; the gate on the
handed-over commit and CI are their only checks.

| Delta finding | Author's fold (unreviewed) |
|---|---|
| DL1 SHOULD-FIX: the marker's plan misses the field defaults' readers | The four partial `Budget(...)` test calls derive from the data's budget (`dataclasses.replace(BUDGET, ...)`), so under `tests/` only the held-equal check reads the copy. The marker and the roadmap row now name both remaining readers: stage 1c's `DEFAULT_BUDGET` readers and stage 1b's loop test's `Budget()` |
| DL2 SHOULD-FIX: step 7 has no item for the gap; step 9 none for D2/N1 | With the owner's go (2026-12-17, in this session; `checklists.md` is not this step's file), one item each under `checklists.md`'s "Step 7" (derive `max_primitives`' ceiling from the turn-time budget and the gap's cost, with a refusal test) and "Step 9" (a restore without documents checks its limits against its identity); the roadmap row points to them |
| DL3 NIT: the gap's timings read as two costs | Reworded: `judge` alone, then `judge` and `requests` together |
| DL4 NIT: the README is stale | Updated: 23 words, and W1's third break |
| DL5 NIT: T4 rejected, not deferred | Left as the reviewer set it |

## The owner's ruling on the growth (A3)

The owner ruled "cut 23 words elsewhere" (2026-12-17, given through the coordinator and confirmed in this session).
`boundaries.md` is now 10,644 words against `origin/main`'s 10,645: §12 item 1 loses its stale "(`engine` is a working
placeholder)" (the package is `simcore` since step 3a), and item 2 loses the rationale for a question ruled and done
(O23). Neither changes a contract. The status of A3 is the owner's ruling.
