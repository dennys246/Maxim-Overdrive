# Chemistry v1's review

The step's brief is `docs/plans/next_steps/chemistry_v1.md`. The diff reviewed is `phase1/chemistry-v1` against
`origin/main` (3d1f59f), frozen at 6d2edec after `scripts/prepush.sh` passed there on the Mac mini.

## Lenses

Executor, Architecture and Wire integrity (always), Trust boundary (every loader is a gate), Physics and resolution
(the closure, the cutoff bounds and the node rule) and Determinism and replay (the intent-log header and the replay
golden changed). Each read independently and was not given the author's reasons; their reports are kept here verbatim,
one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded, or answered in writing, or goes to the owner where it changes contract.
- A fold that changes code gets one delta round on the fold's diff, from the lenses whose findings were folded and
  Wire integrity. A BLOCKER the delta round finds goes to the owner, not to another round.
- A NIT is the author's call, recorded here with its reviewer's trigger.
- Reviewers, not the author, set each finding's status (O25).

## Round 1

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 4 | 2 |
| Architecture | 0 | 2 | 4 |
| Wire integrity | 0 | 0 | 5 |
| Trust boundary | 1 | 5 | 1 |
| Physics and resolution | 0 | 5 | 5 |
| Determinism and replay | 0 | 0 | 2 |

The owner ruled four findings on 2026-12-17 (O190): P1 is fixed in v1, P3's bound stays per object (ruled per residue, then reversed the same day: R5), A2's two bounds are
confirmed, and T2's remaining load time is a known gap until step 8.

## The fold of round 1 (the author's account; the delta round sets each status)

Folds: `31afc91` (code), `75e598b` (O190), `4c0e158` (Kirchhoff), and the commit holding this section (P3's reversal,
load time, the contract text and the gaps).

- **Folded in code:** T1/E1 (a solved composition is held to an authored value's precision), E2/T5 (a melt's solid and
  liquid are one pool), E3/P5 (retention reaches liquids through reactions; loadings at their least dense liquid), E4
  (a corner test), P1 (Kirchhoff, O190 R4), P2 (w^min(n,1)), P4 (κ only with a cycle, against ‖ΔH‖₂), T2 (the graph and
  what no corner changes are built once; the per-call walk the first fold left measured at 16 s of 22, now gone), T3/P9
  (c ≥ 100 J/(kg K)), T4/E5 (RAMP values held to their quantity's bounds), T6 (a catalogue fuzz, yield shifts, the fuel
  loaders in the file fuzz; reach in `31afc91`'s message), T7/E6, W2, W3, W4, A1/A6 (the module split).
- **P3, ruled twice:** per remainder (`31afc91`), then reversed to per object (O190 R5) when the author's claim behind
  the first ruling proved wrong; the burnt-out case is the known gap `cutoff-heat-bound-is-per-kilogram-of-the-object`.
- **Recorded, not changed:** T2's remaining load time (`fuel-catalogue-load-time-inside-the-file-budgets`, O190 R6), D1
  (`hess-admission-near-its-bounds-depends-on-the-machine`), A2 (O190 R1–R3).
- **In the contract text:** A3 (§5.1's `retention_cap`), A4 (one "least c" in each of §4.2 and §5.1; the shipped file's
  ambient provenance text is unchanged, since editing it re-records the goldens; §4.2 now says 6.0b refuses a warmer
  scene), P10 (§5.1: an m-move cycle closes within m times the per-move tolerance), W1 (§4.2 names 6.0b).
- **Left, the author's call (NIT):** P6 (the node rule's α reads components only at one temperature, each at its own
  density; 6.1's node-halving test is the check, trigger 6.1), P7 (a solved fraction may hold a negative within its
  precision, 5×10⁻⁶ at most; nothing reads it), P8 (c̄ read at T∞,max + δ only; trigger: a RAMP falling with
  temperature in shipped data), D2 (replay names `content` without the document; trigger: the next content-version
  bump), A5/W5 (`checklists.md` updated; the roadmap's rows move at merge).

## The delta round (fold `8f0f176..b5b1a64`)

Executor, Architecture, Trust boundary, Physics and Wire integrity; each set its own round-1 statuses in its report
(`delta_*.md`). New: 1 BLOCKER (DT1), 6 SHOULD-FIX (DA1 = DP2 = DW1 = DE1, one finding four times; DP1; DT2; DT3), and
NITs. The BLOCKER went to the owner, who ruled the root fix with one Trust boundary check on its own diff (O190 R7).

Folded (the author's account): DT1 and DP1 (error carried down chained solves; the best move solves a name, whatever
the names; a coarse solve waits for a better one), DA1 (O190 retitled, the index regenerated, this README), DT2 (the
gap's numbers: a dense graph, about 89 minutes), DT3 (the open fuzz shifts a solved yield down: 8.4% of examples now
reach a solve's precision refusal), DE2 (§5.1 names ‖b‖₂), DE3 (an exact-value test for each safe-side mechanism),
DA2/DW3 (the gap cites §4.2), DA3 (`fuel_fields`' roles), DP3 and DP4 (the gaps' margins and trigger), DW2 (one
specific-heat floor, `materials.SPECIFIC_HEAT_J_KGK`).
Left, the author's call: DA4 (`FuelCatalogue.feeds` stays public; trigger: 6.1 reads it or builds its own), A6
(`fuel_catalogue.py` at 479 lines; trigger: 6.1's first addition moves the node rule to a module of its own), P9's
rest (°C and kJ in RAMPs and heats; trigger: the first FDS data entered, 6.1), the roadmap's rows (at merge).

## The Trust boundary recheck of DT1's fix (O190 R7; `recheck_trust_boundary.md`)

On `b5b1a64..46e5219`: DT1, DT3 and DP1 fixed (the reviewer's statuses); 3 new SHOULD-FIX. Folded (the author's
account): RT1 (solves are taken one at a time, the single best each time, so a route one solve opens displaces a
coarser one), RT2 (a move closes to `ATOM_TOLERANCE` plus the error its solved names carry; over 40,000 random graphs
of the reviewer's fuzz no outcome depends on move order, against 4 with the bare tolerance, one of which is now a
test), RT3 (the fuzz's shift helper skips a junk yield, with the reproducing sequence as a test). The owner's stop rule
held: no further round.
