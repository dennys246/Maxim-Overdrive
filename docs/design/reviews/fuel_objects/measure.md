# Step 6.0b, measured before code (2026-12-22)

The plan's Review section asks for a count of its items' lines and tests before any code, and a cut proposed to the
owner past about 1,500 lines. This is that count, made on `origin/main` at `4f47fa6a` (5b PRs (1) and (2), the mass
ledger, the openai lock and agents part 0 merged; 5b PR (3) running beside, O264).

## How it was counted

By hand, item by item, against the sizes of the modules each item extends or resembles: `heat.py` 150 lines,
`deposit.py` 123, `debris.py` 123 (the mass ledger's new module), `imagination.py` 284, `scene.py` 438, `tick_digest.py`
250, `fuel_catalogue.py` 422; and against `reviews/planning_step6/audit.md`'s per-item estimates. The figures are
estimates; ±40% is the author's judgment of their error, not a measurement. The test lines include the closed forms and
the convergence studies, which are most of item 2's tests. The registry already reserves `fuel_objects`,
`fuel_segments`, `fuel_nodes` and `fuel_contact` (`fields.py`, 6.0a), so item 1 adds no table rows.

| Item | What it builds | src lines | test lines | tests |
|---|---|---|---|---|
| 0 | `grid.py` split (`regions.py`), done first | 100 | 10 | 0 new |
| 1 | `FuelStore`: four tables, first-write copies, the composed world window, rod and slab geometry, segments and padded nodes, insertion at the end of its batch, world limits before allocation, `fuel_pending` retired | 750 | 650 | 25 |
| 2a | O215's `object_only_region` (applier, `Frame.reading`, `region_parts`, `Frame.object_only`); the ambient rule and its gap; strikes beside a fuel box (W2-1) | 250 | 450 | 18 |
| 2b | The skin counted in its cells (O217): the skin, its field and registry row, the writer rule in heat, deposit, damage and grid, a skin deeper than its solid, the authoritative copy and its check, the maximum-principle and patch-edge tests, the rule's cost and determinism bars | 550 | 650 | 20 |
| 2c | Contact: `contact` rows in µm and their incremental rebuild, the joint implicit solve per cluster (O218) in key order, the contact and straddle closed forms through `simcore.verify`, the cross-grid test, the solve's cost at the limits, NF-D4's 3,600 s drift | 500 | 600 | 15 |
| 3 | Spec v1: tagged format, v0 migrated, the budget and limits with the batch's earlier requests, the bounds refusal and its gap's gate | 350 | 350 | 15 |
| 4 | `intent_log` bump: the spec version in the header, v0 logs' `imagine` records | 120 | 120 | 6 |
| 5 | The scene's `fuel:` entries and its version | 150 | 150 | 8 |
| 6 | Refusal codes, gate rows | 150 | 200 | 12 |
| 7 | Digest members and the scheme after `raw-3`, the replay golden re-recorded, rebuild equals running, Hypothesis mass conservation, two same-tick `imagine`s, work counters at the limits | 200 | 350 | 12 |
| 8 | 6.0a's deferrals (D-N4; N3, N4 if chemistry v1 left them) | 50 | 50 | 3 |
| | **Total** | **about 3,100** | **about 3,600** | **about 135** |

**About 6,700 lines and 135 tests: four times the plan's threshold, and well past the 2,000 to 2,500 that
5a's PR 4b measured and O113 cut in three.** The amendment's items (2b, 2c) are about 2,300 of it on their own.

## Where the risk is

- **2c's cost.** A generic sparse solve measured 84, 214 and 555 ms at 1, 5 and 20 skin nodes per face against the
  solid's 25 ms (D). Unless the cluster solve is far cheaper than that probe, this misses and goes to the owner as a
  Known gap before merge.
- **2b's cost and determinism bar** (O217). A miss sends the design back to the owner: the skin on top of the cell, a
  Known gap and a strict red gate. A miss there changes 2c's design, so 2b's measurement should come before 2c is built.
- **Collisions with 5b PR (3).** `fields.py`, the tick digest and the replay goldens: agreed through the coordinator
  that PR (3) merges first and 6.0b takes the next scheme then, its number and member layout put to the owner (O219
  rules the break, not the layout).

## The cut proposed

Accepted by the owner on 2026-12-22 (O265). Stacked PRs (O238), each with its own round and delta:

1. **The split** (item 0), alone, now: about 200 lines of diff, no behaviour change, so 5b PR (3) and K1 adapt early.
2. **The store** (items 1, 5, item 6's limit and object codes, item 7): fuel objects enter from the scene, are digested
   and replay. About 2,400 lines. Its digest half waits for 5b PR (3) to merge.
3. **Occupancy** (item 2a): about 700 lines.
4. **Spec v1 and the log** (items 3, 4, 6's spec codes and `region_ids_exhausted`, 8): fuel objects enter by
   `imagine`. About 1,200 lines.
5. **The skin** (item 2b), its cost and determinism measured before the rest is built: about 1,200 lines.
6. **Contact** (item 2c), after 5: about 1,100 lines.

PR 2 is still past the threshold. Its digest and golden half (item 7, about 550 lines) could be a PR of its own, but
a store whose state is undigested breaks the replay guarantee on every tick it holds a row, so this proposal keeps them
together; the owner may rule otherwise.
