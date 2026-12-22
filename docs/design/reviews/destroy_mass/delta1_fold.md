# Delta 1's fold

Delta 1 on 778fa66a (fold diff 510c65b9..778fa66a) found no BLOCKER, 4 SHOULD-FIX and 8 NIT; the gate passed on
778fa66a (`prepush: PASS 778fa66a3bc2`). The stop rule ends the rounds here: no reader reviews this fold. Every status
below is therefore **the author's**, not a reviewer's (O25), and says so.

| Finding | Severity | What the fold did | Status (author's) |
|---|---|---|---|
| Physics D1, Determinism N1 | SHOULD-FIX, NIT | `_require_rim` refuses a partial case (and the fire case) that took none of the crate or all of it, with RuntimeError. Planted: PARTIAL at 1 GJ makes all 4 partial cases fail "27 of the crate's 27 cells were destroyed: no rim stands" (216 of 216 at 0.1 m) instead of passing as xfail; restored, 10 xfailed, every case failing on its bar | fixed |
| Architecture N1 | SHOULD-FIX | O226: the ruled words say "fines", they predate Physics B4, and whether "fines" stands against B4 goes back to the owner in the step's brief before building. The roadmap row and the mass gap say the same | fixed |
| Architecture N2 | SHOULD-FIX | The roadmap row and the mass gap no longer state the digest, checkpoint and builder terms as O226's ruling; they point to O226's author's reading, marked not ruled | fixed |
| Architecture N3, Physics P2 (heat half), Executor D1 | SHOULD-FIX, open, NIT | Deferred to the mass ledger step, in writing: the heat gate's reason and the heat gap say it covers strikes only; the roadmap row says the step adds a heat case for destruction by fire. A fire case needs the fire's deposit as an input term, which is the ledger's own work. Trigger: the mass ledger step's brief | deferred |
| Architecture N4 | NIT | O226's edit list adds `fire_solid.md` §5.4 and the 6.0b brief's item 7, which make 6.0b the builder of `removed_with_mass` | fixed |
| Determinism N2 | NIT | O226: re-record the newest replay golden (`sim_core.md` §12), at the scheme after whatever merged last (`raw-2` if 5b's code did) | fixed |
| Physics D2 | NIT | `REL`'s comment says §4's bar is for energy per substep, and that the mass gate holds mass to it once, at the end of its run | fixed |
| Physics D3 | NIT | "first loss is at about 121 s" | fixed |
| Wire D1 | NIT | Not folded: the mass ledger step's order against 5b's code (both change the digest scheme) is a planning choice. Put to the owner in the hand-off; O226's "scheme after whatever merged last" holds either order. Owner ruled "let's run alongside" (O236): beside 5b's code; status set by the author after the owner's ruling | fixed (author's, after the owner's ruling, O236) |
| Wire D2 | NIT | The delta reports are committed here, and round 1's fold table carries each reviewer's status, citing its report | fixed |
