# Stage 1b C2 build, round 1: the author's folds

Round 1 reviewed `origin/main..aff9bab` on five lenses (`c2_round1_*.md`). This file is the author's account of
each fold; the delta-1 reviewers set each status from the tree at 3f76f2d (O25), copied here from
`c2_delta1_architecture_wire.md` and `c2_delta1_executor_trust_determinism.md`, which hold the evidence. Owner
rulings taken during the folds are O110 (a decline or empty reply ends a sample; full r1 on this side; 16,000 tokens;
the probe's cap apart).

| Finding | Author's fold | Status (reviewer) |
|---|---|---|
| Executor B1: a decline sends an empty assistant turn; the run stalls | O110 (1): `declined` class ends the sample (`loop.ends`); `hosted.request` refuses any empty assistant turn | fixed (Exec delta; a narrower empty-reply case: delta 1 S1/NIT-1) |
| Executor S1, Wire S2, Det SF1, Trust S4: torn tail blocks the C2 resume | `run._start_date` repairs the tail before reading, and refuses a header with no start date | fixed (both deltas) |
| Executor S2, Trust N1, Det N1, Arch N4: meter undercounts (client retries, crash, torn ledger line) | `hosted.Spend`: reserve before each call at worst case × (1 + retries), settle after at reported tokens plus each retry's worst case; an unsettled call stays at its reservation; client retries cut to 2 | fixed (both deltas) |
| Arch S1, Trust S5, Wire N5, Executor S2: cap not pinned, per ledger | O110 (4): `instrument.yaml` `final_test.c2_spend_cap_usd: 150`, the test run's only cap; a probe names its own, at most $10 | fixed in part, open in part: ledger per --out-dir (both deltas, SF-2) |
| Executor S3: retries send text without thinking blocks; schema complexity | not foldable without an API call: the probe is the check (README; O110) | open: no written trigger (Exec delta) |
| Arch S2, Det N2: what C2 is asked sits unfrozen | new frozen `hosted.py` (request, reply, full-schema check, prices, ledger); `serve.py` keeps the client and clock; header `decoding.schema_sent_digest` | fixed, until the refreeze (AW delta) |
| Arch S3: 16,000 tokens unruled | O110 (3) | fixed (AW delta) |
| Arch S4: lockfile headers deleted | restored; `jsonschema` added (O110 (2)) | fixed (AW delta) |
| Trust S1: ledger fails open (NaN, negative) or crashes | ledger read with `strict.read_jsonl`, exact keys, whole call numbers from 1, float costs from 0, no repeats; each rejection tested | fixed (Exec delta) |
| Trust S2: sealed prompts read before refusals; missing key a traceback | `_run_c2` order: model, cap, pack, out path, ledger, client (missing key → refusal), then prompts; tested with a reader that records any call | open: a missing key isn't refused with the real SDK (Exec delta, SF-1) |
| Trust S3: C2 scored on a looser output space | O110 (2): `hosted.schema_errors` in `reply.read`, applied by the loop and the scorer | fixed (Exec delta; residual NIT-2) |
| Wire S1: a capped C2 run blocks §6's rule | `scorer.require_complete` counts B-arm runs only | fixed (AW delta) |
| Det SF2, Wire N6: no shipped-shape C2 in the hash-seed test | `_c2_run` added to the test set's runs; plus a full-schema re-derivation test | fixed (both deltas) |
| Det SF3, Trust N2, Wire N2: context-window stop stops the run; resume redraws | mapped to an overflow, read as truncated | fixed (Exec delta); Trust N2's message: open (NIT) |
| Wire N1: schema digest isn't what was sent | `decoding.schema_sent_digest` | fixed (AW delta) |
| Arch N7, Wire N2: refusals not counted apart | `declined` class shows in each cell's `classes` | fixed (AW delta) |
| Det N3: tests read the wall clock | every C2 run test stands in `serve.today` | fixed (Exec delta) |
| Det N4, Wire N6: stale comment on the A0 C2 test | rewritten | fixed (Exec delta) |
| Trust N3, Executor NIT: `--limit` ≤ 0; bad `--probe-iteration` a traceback | refused | fixed (Exec delta) |
| Arch N6: probe header lacks pack and iteration | added | fixed in part: no spike_tree (AW delta; NIT, author's call) |
| Arch N1, Wire N4: two owners of the header; SDK version twice | not folded: `engine`/`decoding` replacement stays in `run.c2_host`, now one function; `runtime` is the header's existing field and `engine.sdk` the provider block's | rejected, a NIT, the author's call (AW delta) |
| Arch N3: `final_test` as a dataclass | not folded: three keys, each checked in `_check_final_test` | rejected, a NIT, the author's call (AW delta) |
| Wire N3: C2 tokens include thinking beside thinking-off arms | not folded: the header records thinking on; noted for the report | rejected, a NIT, the author's call; the promised report note isn't in the tree (AW delta) |
| Arch N8: the lock change moves every header's `lockfile` | expected; rescoring k01–k04 needs `--rescore-on-this-tree` | rejected, informational (AW delta) |

## Delta 1's findings and the author's folds

The delta-1 statuses above are the reviewers'. The rows below are the author's account of folding delta 1's findings
(after the owner's empty-reply ruling, added to O110 (1)); a reviewer sets their status in delta 2.

| Finding | Author's fold | Status (reviewer) |
|---|---|---|
| Exec SF-1 / Trust S2: a missing key isn't refused with the real SDK | `serve.client` refuses an empty or unset `ANTHROPIC_API_KEY` (plan §7) before the client, and passes the key; tested with the real SDK constructor | fixed (delta 2) |
| Exec SF-2, AW S2: the final test's ledger is per `--out-dir` | the final test's ledger is `run.C2_LEDGERS` (`spikes/specgen1b/runs/`), keyed by pack and model; tested across two out-dirs | fixed within one checkout (delta 2; N2) |
| AW S1, Exec NIT-1: an empty normal reply crashes the run | O110 (1): an empty hosted reply ends the sample, a parse failure, nothing fed back (`loop.run_sample`) | fixed (delta 2) |
| AW N1: the decline rule isn't limited to C2 | `reply.read` declines only when the arm's full schema is given, i.e. a hosted arm | fixed (delta 2) |
| Exec NIT-2, AW N5: 20.0 counts as an integer; repeated keys pass | `reply.breaks_schema` holds integers to JSON integers and refuses a repeated key in a whole-reply object; the "B2's output space" wording narrowed | fixed (delta 2) |
| AW N3, N4: `reply` imports `hosted`; `schema_errors` returns a bool | `DECLINED` and the check (`breaks_schema`) moved into `reply.py`; `hosted.py` imports no validator | fixed (delta 2) |
| Exec S3 and the model-echo NIT: no written trigger | the README lists what the probe must show before the test run | fixed (delta 2; N4) |
| Trust N2: the message should say a resume repeats the call | both `HostedReplyRefused` messages say so | fixed (delta 2) |
| Exec NIT-3: the module docstring shows a refused command | fixed | fixed (delta 2) |
| Exec NIT-4: a resume header mismatch refuses after the sealed read | deferred by the author: frozen `run_cell` builds the header from the prompts; nothing is sent; trigger: the next change to `runcell` | deferred by the reviewer: nothing is sent; trigger: the refreeze listing hosted.py or the next runcell change (delta 2) |
| AW N2: "full schema when hosted" decided in two places | not folded: `check_attempt` has no pack; the re-derivation test holds the two together | rejected by the reviewer: a test holds both sites together (delta 2) |

## Delta 2's findings and the author's folds

Delta 2 (`c2_delta2.md`) set the statuses of delta 1's rows above and found four NITs, folded by the author below and
not reviewed again.

| Finding | Author's fold |
|---|---|
| N1: README and O110 (2) lag the code | README: the final test's ledger place, the empty-reply end, the integer and repeated-key holds; O110 (2) names both |
| N2: the cap holds within one checkout | README: run the final test from one checkout and commit its ledger after each run |
| N3: the refusal test doesn't check the ledger | it asserts no `*.spend.jsonl` exists after any refusal (red when a ledger is touched before the key check) |
| N4: the thinking-size check can't fail | README: the probe's projected test spend must be under $135 (90% of the cap), else the owner rules on the cap |

