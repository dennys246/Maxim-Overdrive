# Delta 2 fold status: Executor

| Finding | Status | Read from the tree |
|---|---|---|
| AR2-1 = EX2-1 (NIT), `src/simcore/host/agent_worker.py::_seal_process` | fixed | `tests/test_agents_worker_units.py::test_seal_hands_set_limits_the_os_its_surroundings_name` records the `platform` its `limits` stand-in receives and asserts it equals a `Surroundings.platform` no host has (`"no-host-has-this-os"`). `_seal_process` line 224 passes `around.platform`. |

Ran: in a private copy of src/, tests/, conftest.py and pyproject.toml, with `simcore.__file__` checked to resolve to that copy:
- baseline: the test passes.
- `platform="darwin"` planted in `_seal_process`: red, `assert ['darwin'] == ['no-host-has-this-os']`.
- `platform=sys.platform` planted: red with the same assertion (this host is darwin).
- restored from the export (`cmp` identical): the test is green, and the whole units file passes, 40 tests.

Both failures are the test's own assertion, not a crash or a setup error. My first attempt's backup copy failed, which stacked the second mutant on the first. I redid both mutants from the export's file, and the results above come from that clean rerun.

## New, for the coordinator
None.
