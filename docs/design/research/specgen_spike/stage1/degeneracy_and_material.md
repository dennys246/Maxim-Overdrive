# Stage 1: M2 and M4, degeneracy and material fit

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## M2 and M4, degeneracy and material fit

Ranges are across the eight cells, dev first, then held-out.
- **Degenerate (any of a, b, c) among M1 passes:** S-A3 0.10 [0.06, 0.14] and R-A3 0.08 [0.06, 0.11] on dev. All
  cells: 0.08–0.13 dev, 0.09–0.17 held-out.
  - **(c) a floating part:** 0.04–0.09 dev, 0.06–0.10 held-out. On dev it is the largest flag for every R cell and
    for S-A1 and S-A2.
  - **(a) one primitive where the prompt isn't `single_ok`:** 0.01–0.06 dev, 0.03–0.06 held-out. On dev it exceeds
    (c) in S-A0 and S-A3 (S-A3: 0.056 against 0.041); on held-out S-A3 reverses (0.053 against 0.075).
  - **(b) one material:** at most 0.006 dev, 0.016 held-out.
- **The thin-feature fraction:** on average, 82–94% (dev) and 89–98% (held-out) of a spec's authored volume is in
  primitives whose smallest side is under 0.4 m, the rule's two cells at 0.2 m.
- **M4, material fit:** 0.99–1.00 dev and 0.98–1.00 held-out. It doesn't separate the arms.
