# Agent line, part 7: the gateway's caches, taint and provenance (`phase1/agents-inference-2`)

Part 7 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It
completes the lane's model on part 6's gateway: what may be cached and replayed, what a guest's text taints, what a
reply's provenance records, and the invariant that placement never changes what an NPC can do. **Start when** part 6 has
merged (and with it O205's fold and the `openai` lock step); if it hasn't, stop and tell the owner. Follow
[`rules.md`](rules.md).

**Your one job:** a reply is used live, cached, tainted and recorded exactly as the two designs say, and no dial of
placement is visible to an NPC.

## Scope

The designs own the contract; the tests are `checklists.md`'s "The lane's model", its first paragraph's list, but
those that need a save, a rerun or `purge` (item 5):
1. **The response cache** (`inference_placement.md` §4.2): one entry per occurrence; a poisoned entry ignored live.
2. **Provenance and its bounds** (IP §4.1), and the rerun manifest's inference items (§4.3) as formats.
3. **Consent and taint** (`inference_gateway.md` §6): taint from every guest-string channel; what each class can promise
   (§7); `NO_PROXY=*` in the gateway's environment. Pymaxim 1.3.5 exposes `strict_address_check` per provider (#1782,
   #1822), so OD-I10's ask is met; build and test the confirm-and-pin half to §6 as the fold (`phase1/inference-fold`)
   left it. 3b. **O229's carried TB-2, first:** the imagine generator's own model call (O57) is tied to the authoring
   NPC's taint (`docs/design/reviews/inference_placement/status_pass.md` §3); fold it into IG §6 in place before the
   taint tests, with Bio-faithful integration added to this part's lenses for that commit.
4. **Credentials and the import set** (IG §8): the gateway log as the only place an endpoint may appear, no credential
   anywhere; the transitive import set and the no-effect allowed set; the dial-invisibility test of IP §6.4.
5. **Moved to part 11 (restore, Phase 4):** a branch cache cut at the save point; a held reply across save and load; a
   rerun that skips, per request, only the request in flight when its terminal record is logged, cancels and
   `thought_failed` both, and reads every request live play landed (NW1); taint cleared by `purge`. Write none of them
   here.
6. **The delta round's deferrals** whose tests are this part's (`checklists.md`, "Deferred from the delta round"): the
   proxy re-read at each client build (trust D-S3) with the `NO_PROXY` test, the no-effect allowed set (D-S5) and
   call-time import capture (E-S9) with the import-set tests, and a dial-test failure schedule that stays recoverable
   (determinism N1) with the dial test. D8, D9, D-5 and C12 are part 6's, D11 part 8's; those naming Phase 4 stay named.

**Not yours:** the files, queues, lifecycle and classification (part 6); the save and restore items (part 11); real
transports (Phase 4).

## Files you may touch

The gateway adapter and `inference_wire` (`inference_gateway.md` §1), `tests/`, `tests/fixtures/`,
`docs/design/inference_placement.md` and `docs/design/inference_gateway.md` (errata, and TB-2, in place),
`docs/plans/checklists.md` (as state), `docs/roadmap.md` (the Agents row, OD-I10's status) and
`docs/design/reviews/agents_inference_2/`.

## Review

Executor, Architecture, Trust boundary, Determinism and replay, and Wire integrity. One round, one delta, then stop
([`rules.md`](rules.md)).

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
.venv/bin/pytest -q tests/test_input_allowlist.py
ls tests/ | grep -q 'inference'
.venv/bin/pytest -q tests/ -k 'dial'   # IP §6.4's invariant
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The taint and dial tests are each proved red by a plant named in the commit. Then `prepush: PASS <sha>` and every CI
job read as `rules.md` says (six jobs since O169).
