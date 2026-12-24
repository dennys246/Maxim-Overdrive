# Delta 1 status pass: Trust boundary

| Finding | Status | Read from the tree |
|---|---|---|
| TB-D1 SF | **fixed** | `agent_worker.py::check_home` (lines 116-119) keeps the exact-place equality and adds back `value.resolve().is_relative_to(home)`. The new test `test_a_home_directory_that_is_a_symlink_out_of_the_home_is_refused` is parametrized over `tmp` and `.config` and expects `REAL_HOME`. I ran `check_home` in-process, with the export's `src` first on `sys.path` (`simcore.__file__` named the export). A clean home seals. `tmp`, `.cache` and `.config` each symlinked to an outside directory are refused 66, "… leads out of the agent home". With the new clause removed (an exec'd mutant), `.cache` and `.config` both seal, so the clause is what refuses them. I did not run the spawned seal test: its worker imports the venv's checkout, not the export. |
| TB-D2 NIT | **rejected** (reviewer's) | `agent_channel.py::hash_seed` is unchanged by the fold and still raises `TypeError` for out-of-range values. The fold diff touches it only in review text and README line 124 ("partly fixed … `TypeError` is kept"). Reason I accept: the docstring calls a bad run seed a programming error, every caller passes the host's own value, and `spawn_worker` closes the socketpair on the raise. My own report called that reading defensible. No trigger is recorded in `checklists.md`. If a host path ever reads a run seed from a save or a log header, that path's trust-boundary review should file this again. |

## New, for the coordinator
None. The fold's text in `check_home`, its docstring, the new test and README's deletion-proof line ("a home directory linking out admitted (2 failed)", which matches the two parameters) agree with the code. I found no new defect.
