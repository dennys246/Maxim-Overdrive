# Delta 1 status pass: Architecture

| Finding | Status | Read from the tree |
|---|---|---|
| AR-D1 | **deferred**. Reason: latent, since `agent_channel` does not import the clock today. Trigger: the channel's first import of the clock. Recorded in `docs/plans/checklists.md` (part 2 State paragraph, about line 642: "must stop any other host module reading it through the channel (AR-D1, DR-D1)") | Grepped `src/simcore/host/*.py` for `clock`: no import of `adapters.agents.clock` in the channel or any other host module. Read the checklist line. |
| AR-D2 | **deferred**. Reason: the fix needs AR-N5 (a numpy-free `Citation`) and then AR-N1's leaf module, neither of which is this part's. Trigger: AR-N1's (part 3, the codec), folded together with AR-N5. Recorded only in `delta1_architecture.md` AR-D2; neither the checklist nor the README row names a trigger | `agent_worker.py:28` still has `from simcore.core.agent_data import WorkerLimits`, and `agent_data.py:20` still has `from simcore.core.fuel_fields import Citation`. The fold left both unchanged. |
| AR-D3 | **fixed** | `thought_budget.yaml` header: "their check and its triggers are docs/plans/checklists.md's ATR-S10 item". `AgentData` docstring: "once enforced (ATR-S10, `checklists.md`)", and "part 2 ships its values only" is gone. The part 2 paragraph points to Precedence without restating the triggers. The ATR-S10 bullet (about line 759) is the one place that holds the two triggers. |
| AR-D4 | **fixed** (minimum fix) | `agent_data.py:28–31`: `RUN_SEED_LIMIT` now sits above the "A worker's hard limits" comment, which sits directly over `WORKER_LIMITS` (fold.diff, about lines 995–998). The constant stays in `agent_data`, and its only readers are `agent_channel` and `streams` (grep). That matches the fix's condition: move it only when a consumer outside the agent line appears. |

## New, for the coordinator

- `docs/design/reviews/agents_worker/README.md` (Delta 1 table, row AR-D2): the author's claim "not folded" names no trigger and no home. Unlike AR-D1, CL-D3, DR-D5 and WI-D2, AR-D2 has no `checklists.md` entry, and neither do AR-N1 and AR-N5, the round 1 NITs it depends on. Failure scenario: part 3 edits `agent_channel` for the codec, reads only the checklist, and builds a leaf module that still pulls numpy in through `agent_data`, so the deferral is missed.
