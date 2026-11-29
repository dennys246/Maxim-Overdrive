# Person re-identification probe: delta round 2

**Scope:** D1–D8, the P items they reopened, and only the text those folds added to §2–§7 of
`docs/design/research/person_reid_probe/protocol.md` (uncommitted). I ran nothing new this round.

## Statuses (read from the text)

| # | Status | Evidence, or what is left |
|---|---|---|
| D1 | fixed | §7 "meets", map, rows 1–7; §3 held-out seeds (residue S1, S4) |
| D2 | fixed | §5 mechanism cross; 1,280 cells checked |
| D3 | fixed | §5 Stage 3 |
| D4 | fixed | §3 (residue N2, N3, E ruling) |
| D5 | fixed | §6 majority rule (residue S5) |
| D6 | open | the floor and the positive control can now void a correct run (S2, S3) |
| D7 | fixed | §2 (residue N4) |
| D8 | fixed | §4, §5, §6, §7 |
| P4 | fixed | as D4 |
| P5 | open | the threshold-selection rule is not written (S1) |
| P7 | open | the first encounter unresolved (S5) |
| P8 | open | as D6 |
| P11 | fixed | §5 |
| P13 | open | the threshold pair for row 6 (S1) |

## New defects in the folded text

### S1. SHOULD-FIX. §3, §5 and §7: "chosen on seeds 0–24" names no rule

**Defect.** Every layer, Stage 3's "centre's held-out threshold" and "meets" depend on a threshold pair picked on
seeds 0–24, but no rule says how.

**Fix.** Write the rule down: for example, the adjacent pair minimizing max(median false-match, median miss) on seeds
0–24, lowest threshold first on a tie. Row 6 is fixed-threshold: "meets on seeds 25–49 at 0.85 and at 0.80 or
0.90", with no selection.

### S2. SHOULD-FIX. §6: the floor voids a correct run by chance

**Defect.** In the no-identity arm, labels carry no information, so its observed rates are a draw from the
permutation null itself. Each rate falls outside the 5th–95th percentile with probability 0.10.

Two rates over many cells make a spurious void near certain.

**Fix.** Check the floor at the centre only, on the median over seeds 25–49, against the null distribution of that
median, at its 2.5th–97.5th percentile. Report the floor in every other cell without a void.

### S3. SHOULD-FIX. §6: the positive control can fail legitimately

**Defect.** At σ_w = 0, a miss of 0 is guaranteed only with a frozen prototype: the person's own node scores cos 1.0.
With a running centroid, other people's matches move that node, and an identical frame can best-match another node.
In A-world, the environment changes between places, so the miss is above 0 by design.

**Fix.** Require miss = 0 for A-person with a frozen centroid, at `min_delta` 0, at every threshold. Report the
running-centroid and A-world values at σ_w = 0 as results, not as controls.

### S4. SHOULD-FIX. §7: "meets" at 0.20 pairwise doesn't support "it works"

**Defect.** The band is a 1:1 matching error. A pairwise false-match of 0.20 at P = 20 means 1 − 0.8¹⁹ ≈ 0.99 of
people share a cluster with someone; at 0.10 it is about 0.86. And §7 cites only a hit rate (about 82%); no
false-alarm figure is cited, so the 0.20 applied to false-match is assumed, not sourced.

**Fix.** Rename the readings in rows 5 and 6 to "meets the human pairwise band", and print the per-person merge at
that condition's P beside every row 5 or 6 cell. Label the false-match bar an assumption until a false-alarm figure
is found. Whether pairwise parity is the game's bar is the owner's ruling.

### S5. SHOULD-FIX. §6: the miss has no reference when a first encounter is unresolved

**Defect.** The miss is measured against "their first encounter's cluster", and an unresolved first encounter has
none.

**Fix.** Use the first resolved encounter as the reference, and count returns before it as misses. If nothing
resolves, every return is a miss. Report the count of such people.

### N1. NIT. §7: cells without online runs

Rows 3 to 7 need L-online-ideal and L-shipped, which exist only in Stage 2's cells. Say that the other cells of the
map read rows 1 and 2 only, marked "offline".

### N2. NIT. §3: A-world's jitter

"0.02 of its range, under `min_delta`" holds only for normalized inputs. With physical inputs, 0.02 of a range wider
than 2.5 units exceeds 0.05. State which, or that it differs by units.

### N3. NIT. §3: a same-place condition

The #1810 vendor case (same place every time) isn't tested; one cheap level.

### N4. NIT. §2: "inside the human band"

At 0.95 the false-match is 0.050 at N = 6, which is below the band (10–20%), not inside it. Say "at or below".

### N5. NIT. §3 and §5: details

- L-online-ideal is not said to be Maxim's EC at frozen and `min_delta` 0, or a separate implementation. If
  separate, run the matching EC cell once to check them against each other.
- "E" names both the environment count and a name set.
- Say which E the mechanism cross uses for A-world.

## The E ruling

E ∈ {0, 6, 20} as a sweep is right while the slice has no fixed sensor count per entity. But §3 then names "the
as-shipped cell" at E = 20 as "today's only route", which turns one sweep point into the shipped answer.

**Fix.** Report the as-shipped cell at all three values of E, with E = 0 isolating gain and the frozen centroid from
dilution. Mark E = 20 as an assumption, not a count, until the slice fixes one.

## Verdict

**Fold S1–S5, then freeze**, with no further round: each is a one- or two-sentence definition. S2 and S3 matter most
(a correct run can be voided); S1 reopens the threshold leak; S4's bar goes to the owner. NITs (N1–N5, the E ruling)
fold alongside or go in the results.
