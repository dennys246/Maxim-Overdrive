# Stage 1c step 3, round 1: fold

Round 1 reviewed `3d997b2..80e8e22` with three readers: Executor with Trust boundary, Architecture with Wire
integrity, and Determinism and replay. Each report is `step3_round1_<lens>.md`. The counts are 0 BLOCKER, 9
SHOULD-FIX (5 of them the same three defects seen twice) and 12 NIT.

The commit claimed "11 mutants, all red". That was true of those 11, but the Executor's 29 left 16 survivors, so the
claim overstated how well step 3 was guarded. Each "red" below was run in the tree with `PYTHONDONTWRITEBYTECODE=1`,
the file restored after. The Executor's survivors were rerun one at a time against the fold: all red, except the
three geometry-grammar mutants and the `DECLINED` one, whose code the fold removes. Three new survivors were found and
closed: the budget count's role filter could not change the count (only a list call has a `parts_budget`), so it is
gone; and no arm in the table lacks exactly one of the refusal's flags, so a test changes each flag alone on B3.

The proposed statuses are **the author's**. The delta round's readers set the reviewer status column. The reviewer column is copied from the delta 1 reports
(`step3_delta1_*.md`). Delta 1 showed one claim above false: the two geometry `grammar` mutants did not lose their
code; it became the literal `grammar=True`, which no test held (D2, folded in `step3_delta1_fold.md`).

| Report | Id | Finding | What was done | Author's proposal | Reviewer status |
|---|---|---|---|---|---|
| Exec | S1 | Stage 1b's faults on the geometry call never exercised: O165's sentences, the record and the growing conversation unguarded | The reader's test (seat 10 cm above the legs: `plan_rest`), plus `scored == 2`. Red: frozen sentences, no stage 1b faults fed, none recorded, no append | fixed | fixed (delta 1 Exec); order gap is D1 |
| Exec | S2 | The overflow branch untested in both loops | Two tests on llama-server's 400 overflow answer; the list one also asserts the `parts_read truncated` fault. Red: each loop's branch removed | fixed | fixed (delta 1 Exec) |
| Exec | S3 | Stage 1b's "else the last that passed M1" untested on T2 | `test_an_m1_pass_short_of_its_count_stays_scored_when_later_attempts_fail`. Red: score the last attempt | fixed | fixed (delta 1 Exec) |
| Exec | S4 | The budget count can't fail on a wrong filter; the per-step count has no owner | A sample with a `parts_ref` list fault, a budget refusal and a geometry fault counts 1 (red: count every fault). The role filter is removed (it can't change the count). Plan step 5's "Deferred here" now says the runner counts a step's refusals (O164) | fixed | fixed (delta 1 Exec); leftovers D5, D7 |
| Arch | SF3 | Same as S4's second half | Folded with S4 | fixed | fixed (delta 1 Exec); open (delta 1 AWD: O164's count by code) |
| Exec | S5 | `run_sample` runs arms and settings it can't (B0, B1, B2; `constrained=False`) | Refused by flags (`hosted`, form not r1, no H3) before any call; `constrained` is gone: the brief has both calls "under a grammar from its schema", and the unconstrained parse was only for hosted arms, which T2 refuses. Tests: B0, B1, B2, C2 refused with nothing sent; each flag alone on B3. Red: each condition removed | fixed | fixed (delta 1 Exec); leftovers D2, D3 |
| Arch | SF1 | Same as S5's arms | Folded with S5 | fixed | fixed (both delta 1 readers) |
| Arch | SF2 | `constrained` recorded nowhere; `formats.yaml` in no hash | No free value is left to record (S5). `formats.yaml` is a loader's input, so plan step 5's F1 item now names it. Adding it to the pipeline now would change the brief's "three text files": left for step 5's runner, which writes the pipeline | fixed (flag); deferred (hash), trigger step 5's runner | fixed (flag); deferred (hash), trigger step 5's runner (both) |
| Det | SF-1 | Same as SF2 | Folded with S5 | fixed | fixed; hash deferred (both) |
| Exec | N1 | `DECLINED` in `_ends` unreachable | Removed; the docstring says only a hosted schema declines | fixed | fixed (delta 1 Exec) |
| Exec | N2 | `verdict`, `diagnostics` read by no test | Asserted on the passing stool (`refused too_small`, which passes M1 by D34). Red: the keys dropped | fixed | fixed (delta 1 Exec) |
| Exec | N3 | The budget warning names no sample | It names the seed. Red: seed 0 | fixed | open (delta 1 Exec, D4: a seed isn't a sample) |
| Arch | NIT6 | Same as N3 | Folded with N3 | fixed | fixed (AWD); open (Exec, D4) |
| Exec | N4 | The coverage command fails at 99.97% on `conftest.py` | No change: pre-existing; every module of the package is at 100% | rejected (not from this diff) | rejected (delta 1 Exec) |
| Arch | NIT4 | `_ends`, `fed_back` restate stage 1b's | No change. `loop.ends` ends on stage 1b's pass, which T2's count check can overrule, so calling it ends an attempt short of a count. `feedback_1b.message` sorts faults through stage 1b's sentence table, which can't name a `parts_count` part (that needs the list) | rejected | rejected (both) |
| Arch | NIT5 | `chat.loop_chat`'s docstring says the runner records its calls, but T2 doesn't use it | No change: `chat.py` is T1's harness (plan step 2), its caller the replay now and T1's runner in step 5; T2 has its own loop | rejected | rejected (both) |
| Arch | NIT7 | `PACK_4` defined in three test modules | Moved to `_support1c.py` | fixed | fixed (both) |
| Det | NIT1 | `formats.yaml` has no hash | Folded with SF2 | deferred, trigger step 5's runner | deferred, trigger step 5's runner (both) |
| Det | NIT2 | `formats.yaml`'s header says pack 4 | It and `parts.py`'s `_COPIES` comment say pack 5 | fixed | fixed (both) |
| Det | NIT3 | Loops count retries from `seeds.RETRIES`, not `t.inst.retries` | No change: `seeds.RETRIES` is `load_instrument().retries` (`seeds.py`), one source | rejected | rejected (both) |
| Det | NIT4 | `replay.compare` pairs by index | No change in step 3: the replay refuses stage 1c records. Trigger: any step that reuses `compare` on stage 1c calls pairs by role, attempt and round | deferred | deferred, trigger any reuse of `compare` on stage 1c calls (both) |
