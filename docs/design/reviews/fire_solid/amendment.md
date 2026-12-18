# Fold: the fire_solid amendment (O215–O220), against the status pass's open rows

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
| **A-B1, WT-B1, EX-B5** (acts on object-only regions) | O215; `fire_solid.md` §2 (intro, `_check_region`, `region_parts`, `Frame.reading` rows), §5.3; 6.0b item 2 and its files (`frames.py`, `sem/bridge.py`); `subcell_solids.md` §12's S0 row; checklist S3 | open |
| **EX-B4, P-B2** (heater can't fail) | §6 non-uniform heater: quadratic, along the strips' length; 6.1 item 7 names it a gate | open |
| **P-B3** (flame path unverified) | O220; §4.4 (in depth), §4.6, §6 flame-path row; 6.1 item 4's gate | open |
| **WT-B2** (save hand-off) | `9_save_v0.md` item 4; checklist "Step 9" | open |
| **FS-B2** (drain point) | O216; §1.4 rewritten; `pending` gone from §1.1, §5.2, §5.4, §5.5, §6, §7; 6.0b items 1, 3, 7 | open |
| A-S1 (ambient gap unwritable) | 6.0b item 2 and its files | open |
| A-S2 (skins on structural faces unowned) | §3.2: "the 6.2 rung's, in Phase 2" | open |
| WT-N1 (empty tables add bytes) | O219; §2's digest row, §5.4, §6's identity row; 6.0b item 7 | open |
| P-S9 (25 mm skin) | O217; §3.2; §6's contact row (600 and 1,500 s, bar derived); 6.0b item 2 | open |
| FS-S10 (rebuild test can't see a burnout in 6.0b) | 6.1 item 7 | open |
| FS-S12 (contact scheme contradicts itself) | O218; §3.2 "The scheme" | open |
| BF-S1, BF-S2 (structure and 0.0 on object-only regions) | as A-B1 | open |
| BF-S3 (fire note's trigger) | §7: "ruled before S3" with the item-by-item check (owner: "check the fire note first") | open |

## The status reports' new findings

| Finding | Where | Status |
|---|---|---|
| Architecture N1, Wire and trust (WT-B2's residue), Executor 3, Determinism NF-1 (step 9 doesn't cite §5.5) | as WT-B2 | open |
| Architecture N2 ("step 6 under the 6.2 design") | as A-S2 | open |
| Wire and trust NIT (footprint rule only implied) | §1.3: the footprint refusal still applies to every fuel entry | open |
| Executor 1, Physics NF1 (linear heater can't catch centre sampling) | as EX-B4 | open |
| Executor 2 (nodes halved has no bar) | §6's row; 6.1 item 7's list | open |
| Executor 4, Determinism NF-3 (n = 1 divides by zero) | §4.2's log1p form; §6's rates row; 6.1 item 2 | open |
| Determinism NF-3's second half (competing reactions' order) | not answered: no shipped set has competing reactions; the author proposes deferring it to 6.1's chemistry fixtures | open |
| Physics NF2 (q''_fl's site) | as P-B3 | open |
| Physics NF3 (the 1.1 margin) | 6.1 item 7's list | open |
| Determinism NF-2 (§1.4 against `_run`) | as FS-B2 | open |
| Bio-faithful NF1 (6.0b drops the refusal) | as A-B1 | open |
| Bio-faithful NF2 (S0 row says "keep refusing") | `subcell_solids.md` §12's S0 row | open |
| Bio-faithful NF3 (fire note's trigger) | as BF-S3 | open |
| A-N1 of CS-S6 (fire_solid has no status line) | `fire_solid.md`'s header | open |

Also in this branch (the coordinating session's finding on main): 6.0b's start line and the roadmap's 6.0b row opened
when the status pass merged, with its BLOCKERs open; both now need them ruled or folded.
