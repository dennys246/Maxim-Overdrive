"""The vertical slice's server (docs/plans/vertical_slice.md): a throwaway prototype lane, not the engine.

It imports ``simcore`` read-only and changes the world only through records it hands ``Simulation.step``, which applies
them through ``simcore.core.applier``. Nothing here is the
real step 5b (bodies), 7 (protocol) or 8 (tile); each piece is deleted or rebuilt through its step at the end.
"""

WIRE_VERSION = "slice2-3"  # the wire and every data file: 1 adds the state's room and reshapes room.yaml (no leak);
# 2 adds the welcome's see_through (the materials the client draws transparent) and room_box (where it draws the room
# behind the window), and the AI: its ai_camera in the welcome, its lines' speaker and the state's tank_full, ai_state
# and exposure, so a client without them is refused; 3 is O199's: a say names its listener (to), the server answers
# each with a heard message, and npc.yaml gains the vendor's hearing range, far safe spot, hysteresis and danger band
# (danger_m; danger_steps, the band's cost, moved in from code by the fix pass's review after 302b0c1, never published)
# The session log's layout (metrics.py reads and writes its header). 1 was the first on step 5a's Simulation; 2 adds
# the data files the session was played on. Older logs are refused by name. Slice 2's 1 copied slice 1's 2; its 2
# adds room.yaml to the logged data files; 3 gives room.yaml's rack its node's constants; 4 drops the room's envelope
# and the intake's cap from it; 5 is rules 5 and the AI: its data file (ai.yaml), room.yaml's tank, the server's ask
# intent and a line's speaker, so a log-4 log is refused by name. Week 2's review folds changed its layout twice more
# before it left the branch (an ask's required answered; room.yaml's tank without evaporated_fraction; ai.yaml's
# reply_gap_s): no log was kept at those commits, so 5 still names one published layout. The header also
# names the engine's tick and physics cadence, refused when they differ; a change to the engine's arithmetic shows as
# a replay that doesn't match, which the committed log in tests/fixtures/ turns red in the gate. 6 is O199's: a say
# names its listener and whether it heard (to, heard), with npc.yaml's new keys; session 1's log is a 5. The fix
# pass's review added danger_steps to the logged npc.yaml after 302b0c1; no log was kept there. 7 is rules 7 (session
# 5's puddle) in log 6's layout: session 4's log is a 6.
LOG_VERSION = "slice2-log-7"
# The slice's rules, bumped when a change to the simulation's rules makes an old log replay differently. The log's
# header records them (from 2026-12-03; older logs don't), so a replay that doesn't match can say the rules changed
# instead of looking like nondeterminism. 1: Overdrive on only while held and moving (to a147467). 2: on while held,
# moving or not (0e0febb). Slice 2's 1 copied slice 1's 2; its 2 adds the data center's wall, the dumpster and the
# room's air node; 3, the rack's node and radiation's line of sight; 4, the review's fold: the dumpster off the wall
# under a ducted intake, CFAST's plume constants, no envelope, a trip that leaves the fan alone, the fan's draw
# debited from the fire and capped by the fan's share of the plume's mass (never published before that cap, so 4 names
# the rules with it); 5, the vendor's stall as a fuel object, the window's glass in the data center's wall, and the AI
# with its tank (none published between them); 6, O199's vendor: it walks by a flow field around obstacles and fires,
# flees to the farther safe spot, and leaves flee and warn by looser thresholds than it enters them. Each of slice
# 2's rule changes bumps LOG_VERSION too, so an old log is refused by name rather than replaying to a different end.
# 7, session 5's change: the puddle at the alley's end, where coolant refills (alley.PUDDLE_XY).
RULES_VERSION = "slice2-rules-7"
# The grids a session runs on: 0.2 m only. The shipped bodies move up to 0.075 m a substep, over half a 0.1 m cell, so a
# 0.1 m world is refused when it is built (body.check_no_tunnelling); slice 2's build review (delta 4) found fold 2 had
# offered it as a choice anyway.
SPACINGS_M = (0.2,)
