"""The vertical slice's server (docs/plans/vertical_slice.md): a throwaway prototype lane, not the engine.

It imports ``simcore`` read-only and changes the world only through records it hands ``Simulation.step``, which applies
them through ``simcore.core.applier``. Nothing here is the
real step 5b (bodies), 7 (protocol) or 8 (tile); each piece is deleted or rebuilt through its step at the end.
"""

WIRE_VERSION = "slice-0"
# The session log's layout (metrics.py reads and writes its header). 1 was the first on step 5a's Simulation; 2 adds
# the data files the session was played on. Older logs are refused by name. The header also names the engine's tick
# and physics cadence, refused when they differ; a change to the engine's arithmetic shows as a replay that doesn't
# match, which the committed log in tests/fixtures/ turns red in the gate.
LOG_VERSION = "slice-log-2"
# The slice's rules, bumped when a change to the simulation's rules makes an old log replay differently. The log's
# header records them (from 2026-12-03; older logs don't), so a replay that doesn't match can say the rules changed
# instead of looking like nondeterminism. 1: Overdrive on only while held and moving (to a147467). 2: on while held,
# moving or not (0e0febb). A new key in the header and the client records are additions a reader ignores, not a new
# layout, so LOG_VERSION stays.
RULES_VERSION = "slice-rules-2"
# The grids a session runs on: 0.2 m only. The shipped bodies move up to 0.075 m a substep, over half a 0.1 m cell, so a
# 0.1 m world is refused when it is built (body.check_no_tunnelling); slice 2's build review (delta 4) found fold 2 had
# offered it as a choice anyway.
SPACINGS_M = (0.2,)
