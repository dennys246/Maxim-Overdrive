# The core node's worked figures for the joint scheme (moved from `bodies.md` §11)

`bodies.md` §11's core-node bar was illustrated with figures for backward Euler on the joint two-node system. O277
(C3) makes warmth's exchange lag tissue by one tick, a partitioned scheme, so the figures no longer describe the
scheme the bar applies to; the bar is re-derived for it before measuring (B30). They are kept here verbatim, as
evidence that the bar can fail: a 10× capacity error and a cadence-5 law stepping one tick each exceed it.

> *Derived* for an illustrative body (core 231.7 kJ/K, skin 13.3 kJ/K, perfusion 20 W/K, surface 30 W/K; time
> constants 264 s and 19,500 s) over 600 s: backward Euler at 0.1 s errs 6.3 × 10⁻⁴ K against a bound of 1.5 × 10⁻³
> K, order 1 from 0.4 s to 0.05 s, while a 10× capacity error moves the core 2.2 K and a cadence-5 law stepping one
> tick 5.0 K; neither moves the steady state.
