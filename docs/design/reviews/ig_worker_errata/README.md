# Review: IG worker errata (`phase1/ig-worker-errata`)

**Scope.** Errata to the accepted `inference_gateway.md` (IG; O229, O240), carrying part 0's AD-S7 and Exec S1
(`../agents_design/delta1_architecture.md`, `../agents_design/delta1_fold.md`), deferred to this step. The diff is
`git diff origin/main...HEAD` from the round-1 commit: IG §1–§7, the record
`decisions/inference_gateway/O259-the-gateway-launches-and-pairs-by-its-own-rules.md`, and the indexes
`scripts/records.py index` regenerates.

**What the diff states** (facts to check, not a case for them):
- IG §2: how the host starts a gateway, and its interpreter flags.
- IG §3: which of `agent_channel.md` §4's and §5's rules the gateway channel takes.
- **One contract addition:** IG §3's `open` check now cites §7's class rules. §7's private-address refusal for
  `owner_lan` (O232) had no error code in IG; it is now `error(endpoint_refused)`.
- Cuts that hold IG within its budget (an existing design doesn't grow, O22): main 2480 words, branch 2479
  (`wc -w`). Each cut is meant to remove a restatement or a reason, never a rule.

**Lenses:** Architecture, Wire integrity, Concurrency and lanes (`docs/code_review.md`). One round, no delta round
(the step's kickoff). Each reader writes `round1_<lens>.md` here, at most 3,000 words, and after the fold sets each of
its findings' statuses (`fixed`, `deferred` with a reason and trigger, `rejected` with a reason, or `open`) from the
tree.
