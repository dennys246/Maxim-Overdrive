# Round 1, Determinism and replay lens: phase1/chemistry-v1 at 6d2edec

Base origin/main 3d1f59f. Read-only; everything was run in a `git archive HEAD` export, with `simcore` confirmed to
import from the export.

## Summary

- BLOCKER: 0
- SHOULD-FIX: 0
- NIT: 2 (D1 is in the diff; D2 is older than the diff, and this branch is the first to exercise it)

The branch is clean on determinism. Every dict or set iteration in the new loader code that reaches a float or a
refusal is `sorted` or goes through `math.fsum`, which is exactly rounded and so order-free. The SVD's output never
reaches the world's state, a digest or a header. It only decides whether a document is accepted, and the shipped
(empty) chemistry never calls it. The re-recorded goldens are consistent with the shipped `chemistry.yaml`, and with
each other. Against origin/main, the only change in either golden is the chemistry content entry. An old log that
names chemistry v0 is refused loudly. Commit 5's claims check out, apart from the in-container recording, which I
could not rerun (no Docker).

## Findings

### D1 NIT. src/simcore/core/fuel_closure.py::heats_close (and fuel_catalogue.py::_cuts_negligible via chemistry.py::Reaction.rate_per_s): whether a document loads depends on LAPACK and libm rounding at the bound

Failure scenario: `heats_close` decides with LAPACK's SVD, which differs across BLAS/LAPACK builds and CPU dispatch by
a few ulps of `s[0]`. Three decisions read its output:
- the rank cut `s > s[0] * SUM_TOLERANCE`;
- the conditioning refusal `_conditioned`, which reads κ;
- the residual test `abs(r) > tolerance_j_kg`.

In the same way, `_cuts_negligible` compares `math.exp`-based rates against `MAX_TRUNCATED_MASS` and
`MAX_TRUNCATED_TEMPERATURE_K`, and libm's `exp` can differ by 1 ulp between macOS and glibc. So a chemistry or recipe
document sitting within rounding of one of these bounds could load on one machine and be refused on another. The rank
cut is the least comfortable of the three. It sits at 1e-12 relative, the same scale as the yield slip `sums_to_one`
permits. Across that cut the outcome jumps:
- a singular value just above it is kept, κ is about 1e12, and `_conditioned` refuses;
- one just below it is dropped, and the document is accepted if the residual is small.

A near-cycle whose inconsistency is about 1e-12 therefore sits on a cliff. Which side it lands on depends on machine
rounding only within about 1e-16 of `s[0]`.

Why only a NIT:
1. Nothing derived from the SVD (`h`, `u`, `s`, `vt`) or from these rates reaches the world's state, a digest or the
   header.
2. A flip is loud, never silent. `inputs.build` refuses the document before any identity is compared, so a replay on
   the other machine fails at build, and never drifts.
3. The committed fixtures sit far from every bound. Measured on the fire fixture chemistry: κ·SUM_TOLERANCE·max|b| is
   1.4e-8 of the tolerance, the largest residual is 3.5e-12 of the 50 J/kg tolerance, all three singular values (1.73,
   1.22, 1.0) are far above the 1.7e-12 rank cut, and the truncated mass is at most 0.0135 of `MAX_TRUNCATED_MASS`.
4. The shipped chemistry is empty, so `heats_close` returns before numpy is called.

There is also a smaller, related point. The refusal messages print values that depend on the machine: `worst:g` in
`heats_close`, `kappa:.3g` in `_conditioned`, and `mass:g`, `heat / c_bar:g` and `reach:g`. Their codes are stable;
their words are not.

Fix (unverified): state in `fuel_closure`'s module docstring, or in a known gap, that acceptance within O(eps·κ) of
the Hess bounds, and within 1 ulp of `exp` at the truncation bounds, can differ between machines, and that only the
accept or refuse decision is affected, never state. Optionally, move the rank cut off the yield-slip scale (for
example, eps·max(shape)·s[0], numpy's `matrix_rank` default) so that the cliff no longer coincides with the tolerance
real data is allowed to use. That change needs a Physics reader's view of the conditioning argument.

### D2 NIT (older than this diff). src/simcore/host/replay.py::replay: a content mismatch names the header key "content", not the document

Failure scenario: replaying origin/main's `alley.log` (its header says chemistry v0, digest `0bed0652...`) against
HEAD's documents gives `content_mismatch: the replay's world is not the log's: content`. That is loud, as boundaries
§6.3 requires, but it doesn't say that the chemistry document, version 0 against 1, is what changed. `_differ`
compares whole header keys. `Identity.differences`, which already lists the documents by name, is used only by
`Simulation.restore`. This branch is the first content-version bump on a replay golden, which is where this shows. It
is not introduced here.

Fix (unverified): have `replay` report `Identity.differences` (logical name and version) when `content` differs.
Out of scope for this branch; a candidate for a backlog row.

## Checks that passed

- **Golden consistency (verified, run).** I compared the first lines of origin/main's and HEAD's `alley.log` and
  `intent_log_header.json` key by key:
  - The only difference is `content[1]` (chemistry), which went from v0, `sha256/c14n-1:0bed0652...` to v1,
    `sha256/c14n-1:7559a8cc...`.
  - Lines 2 onward of `alley.log` (every intent and every `tick_digest`) are byte-identical.
  - The environment block is unchanged.
  - The two goldens agree with each other once the environment is removed.
- **Shipped digest (verified, run).** `digest(CHEMISTRY.read(read_yaml(data/materials/chemistry.yaml)))` gives
  `sha256/c14n-1:7559a8cc6dd2c912993cb36a7b46dc30b0fcdd96490b62d039bc9c9177278f64`, version 1, under PYTHONHASHSEED 0,
  1 and 12345. That equals the digest both goldens record.
- **Header golden regeneration (verified, run).** `encode_line(tests.test_intent_log.GOLDEN["intent_log_header.json"]())`
  equals the committed file byte for byte, under two hash seeds.
- **Golden source still current (verified, read).** Commit 5 touches only the two goldens. Since e8c9394 (the
  recorded commit), `git diff e8c9394 HEAD -- src data` shows one change: `_fed_first` dropped its dead
  `other not in order` guard, which reaches no world state. The merge of origin/main brought no `src` or `data`
  change. So the golden still describes HEAD.
- **Commit 5's container claims (not checked).** The ubuntu:26.04 recording, the two byte-identical recordings and the
  31/31 pass are unchecked: no Docker here. CI's golden job is the check.
- **Old v0 chemistry (verified, run).** `CHEMISTRY` is repo-only, with `refused={0: ...}` and no migration, which
  matches the Format rule. `tests/fixtures/formats/v0/chemistry.yaml` stays committed, and
  `test_the_committed_v0_chemistry_is_refused_by_version_not_migrated` holds it. Replaying the old golden is refused
  with `content_mismatch` (see D2 for the wording).
- **Order and hash-seed independence (verified, run and read).**
  - Sorted or fsum'd: `Amounts` key-sorts its values, so yields, atoms and fractions arrive sorted. `_balances_close`
    sorts its moves by name. `heats_close` builds its columns from `sorted({...})`. `_solved` and `_closes` sort.
    `elemental` sorts, then fsums. `_fed_first` iterates `sorted(waiting)` and pops from a sorted `ready`.
    `first_node_m` sorts its set. Everything in `largest_fractions`, `_melts_retained` and `_cuts_negligible` iterates
    sorted.
  - Left in document order: `MapOf` keeps document order, so the Chemistry tables do too. They are read only for
    lookups, by sorted loops, or by the name and id checks. Those checks can report a different first refusal for two
    same-digest spellings of a bad document, but a refused document is never digested into a header.
  - Probe: I ran the fixture chemistry and both recipes through `first_node_m`, `node_reach_m`, `largest_fractions`,
    the truncation margins and the SVD under PYTHONHASHSEED 0, 1 and 999, and with OPENBLAS_NUM_THREADS=1. The output
    is identical (md5 equal), with floats compared as hex.
- **Maths.** `node_reach_m` uses repeated multiplication, which is IEEE-exact on every platform, as its docstring
  says. `math.sqrt` and the RAMP's linear interpolation are correctly rounded IEEE operations. `math.fsum` is exactly
  rounded. `math.exp` is libm's (D1).
- **Tests run in the export.** test_replay, test_intent_log, test_chemistry, test_fuel_catalogue, test_validation and
  test_formats: 2854 passed. The one failure,
  `test_validation.py::test_every_shipped_data_file_is_at_its_formats_current_version`, runs `git ls-files`, and the
  export is not a git repository. That failure comes from my export, not from the branch.
