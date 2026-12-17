# Stage 1c step 5b, delta 2: fold

Delta 2 read the delta 1 fold at 1c122b2 (`step5b_delta2.md`): 0 BLOCKER, 0 SHOULD-FIX, 2 NIT. It set D1-S1, D1-N1,
D1-N2 and trust N4 `fixed`, D1-N3 `rejected` (reason accepted), and S6, E12 and D1-N4 `deferred` (reason: the gate has
no node; trigger: before step P's labels close, or the owner's ruling on node). The mini gate passed 1c122b2
(`prepush: PASS 1c122b2d5eac`). With NITs only, the rounds stop.

**A correction comes first.** The delta 1 commit and its fold note say `check_plan` passes, as if it held the plan's
budget. `scripts/check_plan.py` checks another plan; this plan's 2,497 words were counted by whitespace, the rule
delta 1 used.

| Finding | Fold (author's status) |
|---|---|
| D2-N1 (the static test pins each guard's text, not its behaviour) | Deferred with S6: the run of the page's script that S6 defers checks the three edits this report names (`const own = r;`, a header refusal without its `return`, a decoder that falls back to `f.text()`). |
| D2-N2 (the docstring says a resume takes only the save's lines) | The docstring says an empty note, which the save leaves out, is taken, as `read_labels` takes it. |
