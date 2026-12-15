# Stage 1c step 3, delta 2: fold, and the rounds stop

Delta 2 reviewed the delta 1 fold (`7929305..ffed679`) with one reader, who found 0 BLOCKER, 0 SHOULD-FIX and 4
NIT, and set every row of `step3_delta1_fold.md` fixed (its reviewer column). With no blocker or SHOULD-FIX left,
the rounds stop here: the NITs below are folded or deferred, and no delta 3 reviews this fold. Its code change is one
test and one docstring, each mutation-proven below.

The proposed statuses are **the author's**; no further round sets a reviewer column.

| Report | Id | Finding | What was done | Author's proposal |
|---|---|---|---|---|
| Delta 2 | N-1 | The warning's cut, escaping and `!r` untested; its docstring overclaims ("the sample is its prompt and seed") | A test with a prompt over 40 characters holding quotes and a newline pins the exact line, one line. The docstring says the warning names the sample for a reader, and the record's sample key is its identity. Red: the whole prompt, a 30-character cut, no `!r` | fixed |
| Delta 2 | N-2 | Plan step 6 restates part of O110 ("reading A0 and ending on a decline"), leaving out its end on an empty hosted reply | Step 6 now says T2's and T3's loops on that path "(O110's ends included)", citing the owner instead of restating it | fixed |
| Delta 2 | N-3 | Delta 1's remark (hold `t.inst.retries == RETRIES` at step 6's frozen instrument) is carried nowhere | Deferred: the seed schedule's `RETRIES` is today's instrument's; when step 6 freezes a new instrument, the runner asserts the two agree. Trigger: step 6's frozen instrument | deferred |
| Delta 2 | N-4 | The S4 row in `step3_round1_fold.md` leaves out the Architecture reader's "shares SF3's open half" | No change: SF3 is fixed (delta 1 fold, delta 2's status), so the note would name nothing open | rejected (moot) |

The plan is 2,494 words after this fold.
