# Delta check, Architecture lens (records, budgets, IG §9)

Lens: Architecture. Tree e5273e32 (merge of 78200112 and main 0f50f29c), <worktree>. I reviewed the fold's own edits
(`fold2.diff`, from `git show --remerge-diff`) and left out the `fold1_check/` copies. Ran
`.venv/bin/python scripts/lint_standards.py`: `lint_standards: PASS (0 finding(s)); rules enforced by a check: 25, held
only by review (backlog): 26`, rc 0. The tree was clean. `check_records` runs `generated()`, so
`decisions/inference_gateway.md`, `decisions/inference_placement.md`, `docs/generated/decisions_index.md` and
`docs/known_gaps.md` all equal their regeneration.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| O231 and O230 corrected in place | process | fixed (allowed) | §4: "Compared with the base (§5, RL12): a decision file never changes". §5 defines the base as "the merge base with a freshly fetched `origin/main`". Neither O230 nor O231 is on 0f50f29c (`git cat-file -e` fails for both), so they are new on this branch and may still change; the lint's "a decision never changes" check passed. Each edit is marked in the record itself: "**Corrected in place before merge (owner, 2026-12-19, NWF-1)**" and "**Made buildable in place before merge (owner, 2026-12-19, D2-1 (b))**". The owner ruled both. A new correcting record would be the form after merge, not before. O231's new consequence (fault: cooldown, probe, failover under `spill`; with nothing else eligible it waits and ends `thought_failed(timeout)`) matches IP §2.4 ("if any candidate is ineligible only by a cooldown, the request waits for it, bounded by the liveness ceiling") and §2.6's row, which puts `failed(unclassified)` under "placement: fault". |
| R4 NIT: O232 to O234 titles, O232's paraphrase | NIT | fixed | The titles now read "(ruled by the owner 2026-11-21; id given by the author 2026-12-19)", which agrees with `who: author`. O232 now quotes O229 (4) directly: "the record with no id holds three rulings and no owner section". The substance and owner sections are unchanged. |
| New known gap `world-text-taint-is-permanent` | process | fixed | It follows §4: `kind: trust boundary`, `gate: 'none: ...'` with a reason, `closes_at: 'unscheduled: ...'` with a reason, and a bold lead. About 190 words, under the 400 cap. IG §6, the owner of taint, cites it. The gap's claim that no region is ever removed holds: `grid.py::RegionEntry` says "Ids are given in naming order from 1 and never reused (no region is removed)". |
| R7 NIT: IG §7's Known-gap pointer | NIT | fixed in effect | IG §6 now names the new gap. IP §6.3 still lists "First hops only (IG §7)". Nothing a module depends on is lost. |
| R8: IG §9 wording | NIT | fixed | It now reads "Each of these is a registered gate with golden rejection files; `boundaries.md` §5.3 points here:". That matches `boundaries.md:295`'s pointer row and makes IG §9 the list's owner. |
| Word budgets | process | fixed | `wc -w` against e48e5176: IP 4,615 → 4,592; IG 2,486 → 2,486 (equal, no headroom left); `npcs_and_sem.md` 15,804 → 15,803. None grows. |

## New findings

None at BLOCKER or SHOULD-FIX in text this diff added.

`npcs_and_sem.md` §6.6 now lists "the cache keys" among the header's fields and no longer says what a `held_reply`
holds. IP §4.2 owns the fields: `(hash, index)` per request not yet landed, and the canonical request in `held_reply`.
That is one owner, not a restatement.
