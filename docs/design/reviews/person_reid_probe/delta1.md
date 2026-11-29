# Person re-identification probe: delta round 1

**Reviewed:** the folded `protocol.md`, read whole. Maxim paths are `Maxim 0dd412e4:<path>`. Source figures not
checked, as asked.

**New measurement.** To test whether staging and the layer split could mislead, I ran an ideal online leader
clustering (exact cosine, frozen first prototype, no cache) on the same reimplemented embedding (scratch script,
`reimpl.md`'s encoder plus 20 lines). Setting: N = 6, tight, σ_w = 0.1, K = 5, one frame per encounter, 10 seeds.
Offline pairwise false-match against online "the two people share a cluster":

| | P = 20 | P = 100 |
|---|---|---|
| t = 0.95 | 0.067 vs 0.068 | 0.065 vs 0.063 |
| t = 0.97 | 0.019 vs 0.017 | 0.018 vs 0.020 |

Online costs nothing over offline at the centre, so L-encoding against L-shipped is fair for a frozen centroid
(running not checked).

## Status of P1–P16 (read from the text)

| # | Status | Evidence, or what is left |
|---|---|---|
| P1 | fixed | §6 pairwise primary (residue D8) |
| P2 | fixed | §5 to 0.99; §6 AUC, d′ |
| P3 | fixed | §3 both units, gate logged |
| P4 | open | A-world under-specified (D4) |
| P5 | open | L-shipped threshold choice, "meets" (D1) |
| P6 | fixed | §4 redrawn (residue D8) |
| P7 | open | tie rule (D5) |
| P8 | open | floor can't fail (D6) |
| P9 | fixed | §4 (residue D8) |
| P10 | fixed | §4 table (residue D8) |
| P11 | open | ablation fixed; two name sets, no random subsets |
| P12 | fixed | §4 |
| P13 | open | §7 ambiguous (D1) |
| P14–P16 | fixed | §6, §1, §3 |

## New findings

### D1. BLOCKER. §7: the rows still can't be read without a choice made after the run

**Defects.**
- "Meets the reference" names no rate, statistic or number. Is it the false-match rate against the human
  false-alarm rate, the miss rate against the human miss rate, or both? Median or 90th percentile? Which figure from
  the papers?
- The rows name no condition set. Rows 1 and 2 come from Stage 1 over every N, range, σ_w and twin setting, so "at
  every threshold" and "where L-features meets it" can hold in some cells and fail in others. Tight against loose
  ranges will split rows 2 and 5 by the preview's own numbers.
- Row 3 names no arm, and L-shipped's threshold isn't chosen on held-out seeds.
- The rows aren't exhaustive. A-person meeting the reference at one threshold only, or nowhere, while L-encoding
  meets it, matches no row once row 3's "where" is taken per cell.

**Fix (unverified).**
- Read §7 per condition cell, as a map.
- "Meets" means: on seeds 25–49, median false-match ≤ the checked human false-alarm figure, and median miss ≤ the
  human miss figure, at two adjacent thresholds chosen on seeds 0–24 by one written rule, for every layer.
- Row 3 is A-person. It decomposes against the online ideal (frozen, `min_delta` 0, normalized), which the
  measurement above shows matches offline at the centre.
- Add a final row, "no row holds": report the nearest miss.

### D2. BLOCKER. §5: the staged design hides interactions that the source already shows

**Defect.** The mechanism core (centroid × `min_delta` × units) is crossed only at the centre. Several of its
interactions follow from the code, not from data.
- **Gate × ranges.** With normalized inputs, a feature's delta is its raw delta divided by the range width. Loose
  ranges shrink every delta, so the gate fires more often within a person and between people
  (`SensorEncoder._max_delta` against `_normalize_value`).
- **Centroid × P and twins.** Running-mean drift grows with the number of matches and the number of near neighbours.

The centre is the easiest corner by the preview: within-person p10 cos 0.999, between 0.85, false-match 0.013 at
0.97. So the mechanism effects can read about zero there, and no main-effect rule can then trigger Stage 3.

**Is the centre fair?** For A-person's best case, yes. As the only place the mechanisms are crossed, no.

**Fix (unverified on cost).**
- Cross the mechanism core with ranges {tight, loose} × σ_w {0.1, 0.4} × P {20, 100}. That is 160 × 8 = 1,280
  cells, mostly at P ≤ 100.
- Measure its wall time first, as §5 does.

### D3. SHOULD-FIX. §5: the Stage 3 rule is undefined and can be gamed

**Defects.**
- "The PRIMARY rates" no longer exist: §6 has two pairwise rates and no PRIMARY.
- "Moves" doesn't say at which of the 10 thresholds, by which statistic, or against which spread (the centre's or
  the level's; SD or 10th–90th percentile).
- At 10 thresholds × 2 rates × several levels × 7 factors, the rule triggers somewhere by chance, or nowhere,
  depending on the reading.
- It crosses a factor only with ranges and σ_w, never with the mechanisms, so it can't reach a row 3 interaction.

**Fix (unverified).**
- Trigger on either of two conditions: (a) a level changes the §7 reading of its cell; or (b) a level moves the
  median false-match or median miss, at the centre's held-out threshold, beyond the centre's 10th–90th seed range.
- Cross the triggered factor with ranges, σ_w and the mechanism core.

### D4. SHOULD-FIX. §3: A-world is not yet a fair stand-in for "as shipped"

**Defects.**
- **Places.** It doesn't say how many places there are, or whether a person is met in the same place each time. If
  places are shared and fixed, clusters track places. If a person meets a new place each time, clusters split.
  Test both.
- **Environment values under gain.** Gain weights each sensor by (|v − 0.5|·2)³. Person features near the population
  median weigh almost nothing, so the result is set by where the environment values sit in their ranges, which is
  unstated.
- **Jitter.** The environment jitter's size against `min_delta` in raw units is unstated, so the gate's behaviour on
  A-world is unknown.
- **"20" has no source.** It should be the slice's own world-sensor count, or swept {0, 6, 20}. k = 0 separates
  gain and freezing from dilution.
- **Crossing.** Crossing A-world over the centroid policy and threshold leaves the as-shipped setting. Name the one
  as-shipped cell (gain on, frozen, 0.85) and label the others (A5 included).
- **One person per tick** is assumed (two would collide by name). Say so in §9.

### D5. SHOULD-FIX. §6: the tie rule credits recognition

**Defect.** "A tie goes to the cluster formed first in the run." On a return encounter that splits 1/1/1, the
person's old cluster is the oldest, so one matching frame out of three counts as recognized.

**Fix.** Count an unresolved tie as a miss, and report the tie rate. Also state that "encounters share a cluster" in
the false-match rate means modal clusters.

### D6. SHOULD-FIX. §6: the floor can't fail

**Defect.** The features-redrawn arm is gone. A permutation null on its own is a reference, not a control, yet §6
says the run is void "if either fails". The positive control (offline miss = 0 at σ_w = 0) passes trivially:
cos = 1 at every threshold below 1.

**Fix.**
- Restore the no-identity arm, and void the run if its rates fall outside the null's 95% interval.
- Add the positive control on L-shipped: A-person, `min_delta` 0, σ_w = 0. Its miss must be 0, and its false-match
  must equal L-encoding's within the seed spread.

### D7. SHOULD-FIX. §2: the preview overstates what was measured

- "About half of all pairs falsely match at 0.85" holds at tight ranges only (0.54–0.57); at loose ranges it is
  1.00.
- "Frames stay at cos ≥ 0.97" is the 10th percentile against the noiseless person, not frame to frame.
- "With loose ranges, everyone is above 0.95": the measured 10th percentile is 0.948–0.962, at the reimpl's assumed
  SD of 0.08, not the protocol's physical limits.
- "Above 0.95 … below the human reference": at N = 4 and 0.95, the false-match rate is 0.113.

Otherwise the disclosure is honest.

### D8. NIT. Residues

- List the loose ranges' limits in §4.
- Say whether the tight range comes from the distribution or from the sample.
- Hue is two sensors: does N count features or sensors?
- What 20% of P = 5 means.
- Make name sets five in Stage 1, where it's cheap.
- Publish the degenerate values.
- State that the human figures (simultaneous matching) are indicative for recognition after a gap, and take the bar
  from the papers' spread.

## Verdict

**Not ready to freeze.** D1 and D2 must fold: as written, the §7 reading can be chosen after the run, and the staging
can hide a mechanism × ranges interaction that would flip row 3. D3 to D7 are short text folds. After the folds, a
delta round on those sections only.
