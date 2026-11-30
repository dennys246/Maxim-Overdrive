# Stage 1: M3 and M5, the world's side

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## M3 and M5, the world's side (reported only)

These measure simcore, not the generator (§5). §6's last line sends their numbers to `docs/architecture.md`, whose Known
gaps moved to `docs/known_gaps.md` on 2026-11-22 (`architecture.md`, "Known gaps"). The two Known gaps named below
carry these numbers (`docs/known_gaps/`).

- **M3, voxel fidelity at 0.1 m:**

  | Cell | Ratio at the scene offset | Ratio at the half-cell offset | Also accepted at 0.2 m | Refused at either offset |
  |---|---|---|---|---|
  | S-A3 | 0.90 | 0.76 | 0.63 | 126 of 683 (191 refusals over both offsets) |
  | R-A3 | 0.84 | 0.84 | 0.65 | 334 of 1,125 (433 refusals) |

  The ratio is placed volume over authored volume, among M1 passes; a spec refused at an offset counts 0 there, so the
  ratio mixes `too_small` refusals with thin volume lost by placed specs. Every cell's ratios are in `../scores/`. For S-A3
  the loss differs by offset; for R-A3 the two ratios are equal to two places. It measures, on generated objects, the
  Known gap "Whether an imagined object fits in the world can depend on the rig" (D34).
- **M5, burn diagnostic** (100 kW, 0.3 m, 30 turns of 6 s, accepted specs only):
  - **Fire on air at turn 0:** S-A3 0.03, R-A3 0.17 on dev. The other cells are 0.03 to 0.04 for S and 0.11 to 0.20
    for R.
  - **Solid gone from the sphere within 30 turns:** S-A3 126 of 577 lit solid specs, R-A3 183 of 732. From that turn
    the fuel gap ("Fires don't consume fuel") heats air.
  - **Mean region integrity at turns 10, 20 and 30**, uncensored specs: S-A3 0.966, 0.937, 0.925; R-A3 0.986, 0.948,
    0.945.
