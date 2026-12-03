# Stage 1b C2 build, round 1: the author's folds

Round 1 reviewed `origin/main..aff9bab` on five lenses (`c2_round1_*.md`). This file is the author's account of
each fold; a reviewer sets each status in the delta round, read from the tree (O25). Owner rulings taken during the
fold are O110 (decline ends a sample; full r1 on this side; 16,000 tokens; the probe's cap apart).

| Finding | Author's fold | Status (reviewer) |
|---|---|---|
| Executor B1: a decline sends an empty assistant turn; the run stalls | O110 (1): `declined` class ends the sample (`loop.ends`); `hosted.request` refuses any empty assistant turn | open |
| Executor S1, Wire S2, Det SF1, Trust S4: torn tail blocks the C2 resume | `run._start_date` repairs the tail before reading, and refuses a header with no start date | open |
| Executor S2, Trust N1, Det N1, Arch N4: meter undercounts (client retries, crash, torn ledger line) | `hosted.Spend`: reserve before each call at worst case × (1 + retries), settle after at reported tokens plus each retry's worst case; an unsettled call stays at its reservation; client retries cut to 2 | open |
| Arch S1, Trust S5, Wire N5, Executor S2: cap not pinned, per ledger | O110 (4): `instrument.yaml` `final_test.c2_spend_cap_usd: 150`, the test run's only cap; a probe names its own, at most $10 | open |
| Executor S3: retries send text without thinking blocks; schema complexity | not foldable without an API call: the probe is the check (README; O110) | open |
| Arch S2, Det N2: what C2 is asked sits unfrozen | new frozen `hosted.py` (request, reply, full-schema check, prices, ledger); `serve.py` keeps the client and clock; header `decoding.schema_sent_digest` | open |
| Arch S3: 16,000 tokens unruled | O110 (3) | open |
| Arch S4: lockfile headers deleted | restored; `jsonschema` added (O110 (2)) | open |
| Trust S1: ledger fails open (NaN, negative) or crashes | ledger read with `strict.read_jsonl`, exact keys, whole call numbers from 1, float costs from 0, no repeats; each rejection tested | open |
| Trust S2: sealed prompts read before refusals; missing key a traceback | `_run_c2` order: model, cap, pack, out path, ledger, client (missing key → refusal), then prompts; tested with a reader that records any call | open |
| Trust S3: C2 scored on a looser output space | O110 (2): `hosted.schema_errors` in `reply.read`, applied by the loop and the scorer | open |
| Wire S1: a capped C2 run blocks §6's rule | `scorer.require_complete` counts B-arm runs only | open |
| Det SF2, Wire N6: no shipped-shape C2 in the hash-seed test | `_c2_run` added to the test set's runs; plus a full-schema re-derivation test | open |
| Det SF3, Trust N2, Wire N2: context-window stop stops the run; resume redraws | mapped to an overflow, read as truncated | open |
| Wire N1: schema digest isn't what was sent | `decoding.schema_sent_digest` | open |
| Arch N7, Wire N2: refusals not counted apart | `declined` class shows in each cell's `classes` | open |
| Det N3: tests read the wall clock | every C2 run test stands in `serve.today` | open |
| Det N4, Wire N6: stale comment on the A0 C2 test | rewritten | open |
| Trust N3, Executor NIT: `--limit` ≤ 0; bad `--probe-iteration` a traceback | refused | open |
| Arch N6: probe header lacks pack and iteration | added | open |
| Arch N1, Wire N4: two owners of the header; SDK version twice | not folded: `engine`/`decoding` replacement stays in `run.c2_host`, now one function; `runtime` is the header's existing field and `engine.sdk` the provider block's | open |
| Arch N3: `final_test` as a dataclass | not folded: three keys, each checked in `_check_final_test` | open |
| Wire N3: C2 tokens include thinking beside thinking-off arms | not folded: the header records thinking on; noted for the report | open |
| Arch N8: the lock change moves every header's `lockfile` | expected; rescoring k01–k04 needs `--rescore-on-this-tree` | open |
