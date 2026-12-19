# Fold: the fire_solid amendment (O215–O220), against the status pass's open rows

**Delta round 1, 2026-12-18 (O25).** The six status-pass readers' lenses, as fresh readers, set every status below
from the tree at 4f9dfe0b on the diff 82452e6..4f9dfe0b. Each status's evidence and the round's new findings are in
`delta1_<lens>.md` beside this file; scripts are in `_durable/fire_solid_delta1/`. Per id: 24 `fixed`, 1 `deferred`
(A-S2), 10 `open`. Of the status pass's 8 BLOCKERs, 5 are fixed and 3 stay open: EX-B4 and P-B2 (the quadratic
heater still can't catch centre sampling: c·ℓ²/12 is about 0.04% of the flux) and P-B3 (the flame-path row runs with
losses off, so convection left on while flaming passes; P's planted run matched to 3.9×10⁻¹² K). New in text the
amendment added: one BLOCKER, Physics NF-D1 (O217's skin on top of the cell leaves the cells under a contact near
ambient, 0.001–0.007 of ΔT at 1,500 s against the closed form's 0.18–0.60), and SHOULD-FIXes the reports name.
Under the charter's stop rule ("Design reviews"), these BLOCKERs are in the round's own folds: they go to the owner.

The status pass (`fold.md`, #176) left 17 rows `open`, 8 of them BLOCKERs, and its six reports added new findings. The
owner ruled the six contract choices this amendment needed ("yes, accept all six, and check the fire note first",
2026-12-18, relayed; O215–O220). **Every status below is the author's claim; the status pass's readers set them in
the delta round (O25).** "Where" names the text that answers the row.

The author's own measurements (scripts in the session scratchpad, numbers here and in the records):
- **P-S9's skin model, rerun:** P-S9's numbers reproduce exactly; 50 mm on top of the cell gives 0.88, 0.92, 0.96 of the
  closed form at 1,500 s (0.2, 0.1, 0.05 m), and 100 mm 1.000; O217's 3√(α·1,500 s), 95.8 mm for this concrete, is
  within 0.02% at both times and every dx.
- **FS-S12's schemes, one 0.5 s step:** the flux-once scheme overshoots the skin's first node under h·Δt of capacity
  (842 K against the object's 458 K at 75 J/m²K); the coupled solve stays bounded at every capacity tried (O218).
- **§4.2 near n = 1:** the log1p form is within 1.4×10⁻¹⁵ relative of a 60-digit reference at n = 1, 1 + 10⁻¹⁴ and
  1 − 10⁻¹², and at 0, 0.5, 1.5 and 2; the power form raises at n = 1 and is 1% off at 1 + 10⁻¹⁴.

## The status pass's open rows

| Row | Where | Status |
|---|---|---|
| **A-B1, WT-B1, EX-B5** (acts on object-only regions) | O215; `fire_solid.md` §2 (intro, `_check_region`, `region_parts`, `Frame.reading` rows), §5.3; 6.0b item 2 and its files (`frames.py`, `sem/bridge.py`); `subcell_solids.md` §12's S0 row; checklist S3 | fixed (A, WT, EX; A caveat: `subcell_solids.md` S1–S3, A F2) |
| **EX-B4, P-B2** (heater can't fail) | §6 non-uniform heater: quadratic, along the strips' length; 6.1 item 7 names it a gate | **open** (EX, P: the quadratic still can't catch centre sampling) |
| **P-B3** (flame path unverified) | O220; §4.4 (in depth), §4.6, §6 flame-path row; 6.1 item 4's gate | **open** (P; EX's new BLOCKER: losses off hides convection left on) |
| **WT-B2** (save hand-off) | `9_save_v0.md` item 4; checklist "Step 9" | fixed (WT) |
| **FS-B2** (drain point) | O216; §1.4 rewritten; `pending` gone from §1.1, §5.2, §5.4, §5.5, §6, §7; 6.0b items 1, 3, 7 | fixed (FS) |
| A-S1 (ambient gap unwritable) | 6.0b item 2 and its files | fixed (A) |
| A-S2 (skins on structural faces unowned) | §3.2: "the 6.2 rung's, in Phase 2" | deferred (A: to the 6.2 design, Phase 2; trigger its first draft) |
| WT-N1 (empty tables add bytes) | O219; §2's digest row, §5.4, §6's identity row; 6.0b item 7 | fixed (WT) |
| P-S9 (25 mm skin) | O217; §3.2; §6's contact row (600 and 1,500 s, bar derived); 6.0b item 2 | fixed (P: the flux; P's new BLOCKER NF-D1 is the cells under the skin) |
| FS-S10 (rebuild test can't see a burnout in 6.0b) | 6.1 item 7 | fixed (FS) |
| FS-S12 (contact scheme contradicts itself) | O218; §3.2 "The scheme" | open (FS: `sim_core.md` §5.1 and `fields.py`'s `contact_exchange` still hand a flux) |
| BF-S1, BF-S2 (structure and 0.0 on object-only regions) | as A-B1 | fixed (BF) |
| BF-S3 (fire note's trigger) | §7: "ruled before S3" with the item-by-item check (owner: "check the fire note first") | open (BF: the trigger is in no plan, checklist or roadmap row) |

## The status reports' new findings

| Finding | Where | Status |
|---|---|---|
| Architecture N1, Wire and trust (WT-B2's residue), Executor 3, Determinism NF-1 (step 9 doesn't cite §5.5) | as WT-B2 | fixed (A, EX, FS; WT-B2 fixed) |
| Architecture N2 ("step 6 under the 6.2 design") | as A-S2 | fixed (A) |
| Wire and trust NIT (footprint rule only implied) | §1.3: the footprint refusal still applies to every fuel entry | fixed (WT) |
| Executor 1, Physics NF1 (linear heater can't catch centre sampling) | as EX-B4 | open (EX, P) |
| Executor 2 (nodes halved has no bar) | §6's row; 6.1 item 7's list | fixed (EX) |
| Executor 4, Determinism NF-3 (n = 1 divides by zero) | §4.2's log1p form; §6's rates row; 6.1 item 2 | fixed (EX: n = 1) / open (FS: the clamp is gone, NaN past depletion; EX new 2) |
| Determinism NF-3's second half (competing reactions' order) | not answered: no shipped set has competing reactions; the author proposes deferring it to 6.1's chemistry fixtures | open (FS: no 6.1 item carries it, so not deferred) |
| Physics NF2 (q''_fl's site) | as P-B3 | fixed (P) |
| Physics NF3 (the 1.1 margin) | 6.1 item 7's list | fixed (P) |
| Determinism NF-2 (§1.4 against `_run`) | as FS-B2 | fixed (FS) |
| Bio-faithful NF1 (6.0b drops the refusal) | as A-B1 | fixed (BF) |
| Bio-faithful NF2 (S0 row says "keep refusing") | `subcell_solids.md` §12's S0 row | fixed (BF) |
| Bio-faithful NF3 (fire note's trigger) | as BF-S3 | open (BF, as BF-S3) |
| A-N1 of CS-S6 (fire_solid has no status line) | `fire_solid.md`'s header | fixed (A; NIT F6 on its wording) |

Also in this branch (the coordinating session's finding on main): 6.0b's start line and the roadmap's 6.0b row opened
when the status pass merged, with its BLOCKERs open; both now need them ruled or folded.

## Fold of delta round 1

Moved unchanged to `fold_delta1.md`, beside this file.

## Fold of delta round 2

The owner ruled the split ("yes, accept the split and push fire-solid-amend as a draft", 2026-12-18, relayed): wording
folded here, mechanism moved to 6.0b's plan (S1's checklist for the island order) with a test each. **Every status
below is the author's claim (`open`); delta 2's readers set them, statuses only.**

| Row | Where | Status |
|---|---|---|
| FS-S12, Wire N5, Architecture N1 (`contact_exchange` for the ledger alone) | `sim_core.md` §5.1 reverted to main's; §3.2: fuel contact writes no exchange field, `contact_to_cells` books it; 6.0b item 2 names the cluster solve's law and the depth nodes | fixed: `sim_core.md` §5.1's sentence is main's again (`git diff 55123ef f2b523a8` touches only O216's line there); §3.2 says fuel contact writes no exchange field and §5.4's ledger books `contact_to_cells`, so `contact_exchange` has its one writer back; naming the cluster law is 6.0b item 2's |
| Architecture N2, Determinism ND2-1, Wire W2-2 (6.0b's files) | 6.0b's files add `heat.py`, `deposit.py`, `damage/`, `grid.py`; the skin's registry entry in item 2 | fixed: 6.0b's files list `heat.py`, `deposit.py`, `damage/` and `grid.py` |
| Determinism ND2-3 (§11.4 restates §5.4) | `subcell_solids.md` §11.4 cites §5.4's list, skins included | fixed: §11.4 cites §5.4's list, skins included |
| Executor 3 (the energy check's conditions) | 6.1 item 4: inert, ε = 0, back insulated | fixed: 6.1 item 4 states inert, ε = 0, back insulated |
| Physics ND2-1 (the skin's update) | 6.0b item 2: the law that conducts in depth, the spread, a maximum-principle test and a 2D patch edge | deferred: 6.0b item 2 names the maximum-principle test and the 2D patch edge; trigger: 6.0b's code. Numbers reproduced (`probe_out.txt`: 1.0664, 1.2473; −0.0037 at 0.1 m, 600 s) |
| Physics ND2-2 (skin deeper than its solid) | 6.0b item 2: the rule and a test | deferred: 6.0b item 2 names the rule to state and a test that no skin node counts in air or another material; trigger: 6.0b's code |
| Wire W2-1 (strikes beside a fuel box) | §2's row points to 6.0b; item 2 states the rule and tests it | deferred: §2's row points to 6.0b; item 2 names the strike test beside a rod's box; trigger: 6.0b's code |
| Wire W2-3, Determinism ND2-4 (skins at load) | 6.0b item 2's skin check; checklist "Step 9" runs it at load | deferred: 6.0b item 2 names the check, run in item 7's rebuild test; checklist "Step 9" (l. 536) runs it at load with a corrupt-save test; triggers: 6.0b's code, step 9's code |
| Determinism ND2-2 (islands against clusters) | checklist "S1", with `split.py`'s order test | deferred: checklist "S1" (l. 1054, under S1's heading) names the order test; numbers reproduced (`split.out`: 436.759 joint, 470.755 and 433.318 split); trigger: S1's code |
| Physics NF-D4 (past t_h) | 6.0b item 2: the study reports the drift at 3,600 s | open (NIT): 6.0b item 2 now reports the 3,600 s drift, but with no bar and no Known gap; Physics asked for one of the two, and a report can't fail |
| Physics NF-D5, ND2-3 (k 1.4 numbers; O217's 50 mm citation) | §3.2's "Why" at `core.yaml`'s concrete (17, 68, 44·ΔT); 6.0b's options numbers; O217's 50 mm and exact range | fixed: 17, 68 and 44·ΔT recomputed from `core.yaml` (k 1.7: 17.0, 68.0, 43.6); 6.0b's 0.196, 0.387, 0.627 and O217's 0.86, 0.95, 0.95 and 0.12–0.63 match `options_out.txt` and `probe_out.txt` |
| Bio D4 (empty entity) | checklist "The agent line's PR" carries the entity rule | deferred: checklist "The agent line's PR" (l. 603) names the entity rule, the condition Bio set; trigger: that PR |
| Architecture N3 (O218's rule) | O218 amended in place (not on main): one solve per contact cluster | fixed: O218's title and text say one solve per contact cluster |
| Executor NIT 1, Determinism ND2-5 (the clamp) | 6.1 item 2: masked as §4.2 states | fixed: 6.1 item 2 masks before log1p and says a clamp at −1 raises, as §4.2's "0 where x ≤ −1" requires |

Not folded (NITs, left for their steps): Executor NIT 2 and 4, Determinism ND2-6, Wire W2-4 and W2-5, Bio N1 and N2.

**Status check on f2b523a8 (2026-12-18, O25),** statuses only, no new findings: of the 14 rows, 7 `fixed`, 6
`deferred` (each to a plan row that names its test; the trigger is that step's code), 1 `open` (NF-D4, a NIT). The
seven NITs not folded are `open`: no plan or checklist carries any of them (grep of `docs/plans` and `docs/design` for
their ids and subjects), so "left for their steps" names no step and no trigger. The merge with main kept both sides'
`docs/roadmap.md` rows: each side changed one row, the 5b code row on main and the 6.0b row here, and the merge holds
each changed version; no other line differs from both parents. No BLOCKER is open.
