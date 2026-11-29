# Kinematics: fold 5 check (reviewer, 2026-11-28)

These are a reviewer's statuses (O25) for fold 5, set from the tree and not from `fold5.md`. I read the uncommitted diff in `.worktrees/regions-design` against `e56bb1f`: `kinematics.md` §6, §8 and §10, and `checklists.md` "Kinematics, K1 and K2". Nothing was run. Fold 5 is uncommitted, so these statuses hold only for the tree as it stands now. If the commit differs from this diff, they need a recheck.

**Summary.** All three findings are fixed and all three checklist notes have landed. Fold 5 introduces no new contract blocker.

## 1. Statuses

| Finding | Status | Evidence |
|---|---|---|
| **F4-B1** (`shift_max_m` off the lattice) | **fixed** | §6's action-limits row: "`shift_max_m`, a multiple of 0.2 m and at least 0.2 m, refused at load (`out_of_range`) as `max_step_m` is (§2.2), so a `to` act sized by it is whole steps (§3.1)". Every term of the `to` minimum is now a multiple of 0.2 m: `max_step_m` (§2.2), `shift_max_m` (§6) and the distance to a pose on the lattice. So the act is whole steps, and §2.1 holds. A step can be zero only when the distance left is zero, and §3.1 already makes that no motion. Scenario 2 from fold4_check (`shift_max_m: 0.1`) is now refused at load. The rule is stated once, in §6, and §3.1 doesn't restate it. `out_of_range` is the code `geometry.whole_micrometres` already raises. |
| **F4-N1** (§8 "every stage-2 refusal depends on its target") | **fixed** | §8: "Every stage-2 shift refusal after `no_body` depends on its target". |
| **F4-N2** (§3.4's row order against §3.2) | **fixed** | §10's `tile_and_client.md` line: "its rows are by step, and `shift`'s check order is §3.2's". This keeps one owner for the order. |

**Checklist notes:**
- **F3-B1 line extended, landed.** It now reads "a `to` act never moves more than `shift_max_m`, and is a whole number of steps at every grid; `shift_max_m` off the 0.2 m lattice is refused at load (F3-B1, F4-B1)".
- **The `no_body` line, landed.** It reads "§3.2: `no_body` beats an absent target: a bodiless actor naming no region gets `no_body`, not `out_of_reach` (fold4_check)".
- **The stray "of bio", landed.** It is removed.
- **The long lines, left for K1 as claimed.** This is fold 3's F3-N3 class. The rows fold 5 rewrote in §6 and §10 add more over-length lines, and the F3-N3 class covers them too.

Counts: **fixed 3**, deferred 0, rejected 0, open 0. All three checklist notes landed.

## 2. New contract findings in fold 5's text

**None.**

One thing I checked that is not a finding. §6's "as `max_step_m` is (§2.2)" points at a rule that §2.2 states in the block's list (line 72: "a multiple of 0.2 m, at least 0.2 m"). But §2.2's `out_of_range` refusal list (lines 79–81) doesn't spell out "a `max_step_m` off the lattice or below 0.2 m". The list's "a bound not a multiple of 0.2 m" can be read to cover it. This gap predates fold 5, and the scene format's own rule is stated, so it is not contract-blocking. For K1's checklist: the scene build refuses a `max_step_m` off the lattice or below 0.2 m with `out_of_range`, and the refusal is in the gate registry.

## 3. Verdict

Every finding is fixed: the five fold-3 contract items (fold4_check), F4-B1 and the two NITs. None of the contract items from the closed paper rounds is still open. N9 is still the owner's, and the five fold-3 NITs and F3-N3 go to K1's pre-push round, as recorded.
