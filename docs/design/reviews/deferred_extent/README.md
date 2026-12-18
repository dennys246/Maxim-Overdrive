# Deferred extent's design review

The design is `docs/design/deferred_extent.md` at `dd2ff9d`, with the links it made in `fire_solid.md` and
`fire_model.md`, the owner's rulings O194 and the proposal `docs/plans/deferred_extent_note.md`. A paper round, before
any code (`docs/code_review.md`, "Design reviews").

## Lenses

Executor, Architecture and Wire integrity (always), Physics and resolution, Determinism and replay, Performance (the
solid's per-node loop) and Bio-faithful integration (always, for a design). Each read independently and was not
given the author's reasons; their reports are kept here verbatim.

## Round 1

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 5 | 4 |
| Architecture | 2 | 7 | 3 |
| Wire integrity | 1 | 11 | 4 |
| Physics and resolution | 1 | 4 | 3 |
| Determinism and replay | 1 | 5 | 3 |
| Performance | 1 | 3 | 2 |
| Bio-faithful integration | 1 | 2 | 2 |

Five of the eight BLOCKERs are one finding seen by five lenses (E1, A2, W13, P1, B1): the inert regime below T_valid
overlaps the stepped one, and as an unbounded truncation it can drop pyrolysis §4.6's FDS verification grades. The
others: sleep moved into 6.1 without a ruling (A1), fire_solid §6 still states the retired law (W1), the digest of a
sleeping object differs from stepping (D1), and the heat test's `math.fsum` costs 181–626 ms a step (F1). Taken to the
owner before any fold, because the shared BLOCKER questions the design itself.

**Ids:** the reports cite the owner's rulings as O194, their id while the rounds ran. It collided with
`phase1/reach-ruling`'s O194, minted first, so this branch's record is O197 (`scripts/records.py renumber`); the
reports are kept verbatim.

## Delta round (fold `af7c00a..51f0861`: the validity floor)

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 1 | 3 |
| Architecture | 1 | 3 | 2 |
| Wire integrity | 1 | 4 | 2 |
| Physics and resolution | 1 | 1 | 2 |
| Determinism and replay | 0 | 1 | 1 |
| Performance | 1 | 0 | 0 |
| Bio-faithful integration | 1 | 1 | 0 |

Six BLOCKERs, one finding (DE1, DA1, DW1, DP1, DF1, DB1): a floor cited where real kinetics' data begin is refused by
§2's load-time bound against FDS, which admits `PMMA1` floors only up to 309.7 K. FDS 6.11.1 has no pyrolysis threshold
(its User's Guide, read), so it cannot take the floor itself. The owner ruled (O197 R6): the floor's distance from
FDS is measured in 6.1's §4.6 verification runs, not bounded at load.

## The fold of the delta round (the author's account)

- **The shared BLOCKER (R6):** `validity_floor.md` §2 drops the load-time bound; 6.1's §4.6 runs use each cited floor at
  the graded tolerances. P2, DP3 and DP4 (the bound's |ΔH| and c̄) fall with it.
- **DF1 (Determinism):** §1 now says a node with every rate zero keeps its densities bit for bit, and §5 owes the test.
- **DW5, DP2:** any closed tag loads; only a `primary` or `secondhand` floor counts toward closing the stability gap.
- **DE2, DW6:** the burnt-out-node gap closes when 6.1's runs pass, as a measured verification distance.
- **DA2, DW3:** fire_solid §4.2 states only the floor's rule and links; the bounds' numbers are gone with the bound.
- **DA3:** O197 carries `amends: [O179, O190]`, a lead matching its title, R4's deferred clause marked fallen.
- **DA4, DW2:** 6.1's brief starts after the floor's build, runs §4.6 with cited floors, and names the floor's tests.
- **DW4, DE4:** §4 names v2's key set, the `lowest_floor_k` rename and the refusal field; DW7's file list waits for the
  build's own brief.
- **A8, DA5, DA6, DW8, DE3, DE5, DB2:** the gaps' bodies, the window's definition, the old vocabulary, the test wording;
  DE5's `np.where` note left §4.2 with the bound.
- **Left, the author's call:** E7 and P8 (§4.2's update written in ρ; trigger: 6.1's closed-form test), F4 (no cap on
  reactions per recipe; trigger: 6.1's measured node limit), DF2 (machine-dependent admission at a bound, now moot with
  the bound gone).

The rounds stop here (CLAUDE.md, "Review finds; it doesn't design"): two rounds have run, and the owner ruled the delta
round's BLOCKER.
