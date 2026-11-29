# Kinematics: fold 5 (author's claims, from `fold4_check.md`)

`fold4_check.md` set fold 4's five items `fixed` and found one new contract blocker in fold 4's own text, F4-B1, and two
NITs. Paper rounds are closed (KR5, B33); contract blockers still fold. Every "where" is the **author's claim**; a
reviewer sets each status from the tree (O25).

| Finding | Claimed where | How |
|---|---|---|
| F4-B1 (`shift_max_m` off the lattice makes a `to` act a part step) | §6, the action-limits row | the reviewer's first option: `shift_max_m` is a multiple of 0.2 m and at least 0.2 m, refused at load (`out_of_range`) as `max_step_m` is (§2.2), so a `to` act sized by it is whole steps (§3.1). A zero step can't arise, since every bound is at least 0.2 m |
| F4-N1 (§8 "every stage-2 refusal depends on its target") | §8, "Refusals are receipts" | "every stage-2 shift refusal after `no_body`" |
| F4-N2 (`tile_and_client.md` §3.4's row order against §3.2) | §10, the `tile_and_client.md` §3.4 line | "its rows are by step, and `shift`'s check order is §3.2's" |

The K1 notes go to `plans/checklists.md`, "Kinematics, K1 and K2": F3-B1's line also tests whole steps at every grid
and the load refusal (F4-B1); a new line has `no_body` beating an absent target. The stray "of bio" line is removed.
The long-line note is fold 3's F3-N3 class, left for K1's pre-push round.
