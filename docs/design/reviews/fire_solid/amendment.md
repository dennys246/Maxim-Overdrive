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
