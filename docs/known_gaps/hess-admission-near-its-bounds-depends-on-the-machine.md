---
version: 1
id: hess-admission-near-its-bounds-depends-on-the-machine
slug: hess-admission-near-its-bounds-depends-on-the-machine
title: A chemistry within rounding of a closure bound may load on one machine and be refused on another
date: '2026-12-17'
kind: trust boundary
gate: 'none: the checks are deterministic on one machine; across machines only their outcome away from the bounds is promised'
closes_at: 'when a shipped chemistry first sits within 10⁻⁹ relative of a bound, or replay across machines grades admission'
---
The Hess solve's rank cut, its conditioning check and its residual test read LAPACK's SVD, which may round
differently by platform library (Review round 1, Determinism D1). So a chemistry whose numbers sit within rounding of a
bound can be admitted on one machine and refused on another. A flip is loud (a refusal at build, before any tick), and
nothing derived from the SVD reaches the world's state, a digest or the log header. The truncation bounds, which read
`math.exp`, are gone with the floor's build (O197 R6); what replaced them at load, each `t_valid_k` at or above
T∞,max + δ, compares sums of the file's own numbers in IEEE arithmetic, which rounds alike on every conforming machine.
The synthetic fixtures sit far from every Hess bound (chemistry v1's delta round, Physics, measured): the largest
residual at 4.7×10⁻¹² of 50 J/kg, and no cycle, so no conditioning check. The shipped chemistry is empty and never
calls numpy.
