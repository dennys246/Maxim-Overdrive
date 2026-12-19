"""The slice's alley: the tile spec's boxes (``tile_and_client.md`` §1), authored in metres.

The crate is plain wood here, not the tile spec's porous bed: the bed is step 6's, and the slice's fire is its own
fuel budget (plan §3.3). Week 2 adds the pallet stack beside the crate, close enough for the crate's fire to light
it by radiation, and the puddle: a patch of floor under a gap in the awning where rain keeps it wet (moved to the
alley's end in slice 2's week 3). Week 3 adds the glass and drywall.

Slice 2 (plan §3.1) puts the data center behind the north wall, not the south one the plan first named: the north
side is where the stall and the crate already stand, so the dumpster, the stall and the vendor can share it without
moving every authored point. The wall's span in front of the room is wood, 0.4 m thick (two cells of the 0.2 m grid),
a barrier and not fuel, with a glass window through its full thickness so the player sees the room (S2-8): drawn
transparent, opaque to radiation's ray (``los.PASSING``). The room itself is not in the grid: it is one air node behind
the wall (``room.py``), so nothing in the cells stands for its air; the client draws a panel from its state.
"""

from __future__ import annotations

from simcore.core.scene import Box, Scene

EXTENT_M = (12.0, 4.0, 4.8)
FLOOR_TOP_M = 0.4
WALL_TOP_M = 4.4  # the walls' tops, 0.4 m under the grid's ceiling
SPAWN_M = (0.6, 2.0)  # on the pavement at the alley's mouth (x 0-1.2 m)
# The pallet stack, on whole cells: a 0.4 m gap east of the crate. Its near face is 0.7 m from the crate's centroid,
# so the crate's fire at full burn puts about 17 kW/m^2 on it (the point-source law), above wood's critical flux for
# ignition of about 12 kW/m^2.
PALLET_MIN_M, PALLET_MAX_M = (7.0, 2.6, FLOOR_TOP_M), (7.6, 3.2, 1.0)
# The puddle, (x0, y0, x1, y1) in metres: in the corner of the north wall and the end wall, away from every fuel.
# Session 4 (``session4.md``) found it 0.4 m from the stall and the dumpster, where five fires made a player hotter in
# it than out of it. Here, with every fuel at its peak at once, the worst flux in it is about 3.6 kW/m^2, under the
# 4.5 kW/m^2 that its boiling alone outruns (``tests/test_slice2_sim_fire.py`` holds it). No floor inside the walls is
# cool enough to run Overdrive in it with every fire at peak; it cools you once you stop.
PUDDLE_XY = (10.4, 2.4, 11.6, 3.6)
# The data center's wall: the north wall's span in front of the room, which runs 4 m along it and 3 m deep behind it.
DATA_CENTER_X = (2.0, 6.0)
# The room behind the wall, from its back face to 3 m deep: outside the grid, since the room is one air node. Only the
# client reads it, to place the panel it draws behind the window from the room's state (S2-8).
DATA_CENTER_Y = (4.0, 7.0)
# The window: 1.6 m wide and 1.2 m tall, its sill at 0.8 m above the floor, on whole cells and through the wall's
# 0.4 m, east of the dumpster so its plume never stands between the player and the glass.
WINDOW_X, WINDOW_Z = (3.6, 5.2), (1.2, 2.4)
# The dumpster's burnable contents, on whole cells 1 m out from the wall, so its fire rises as a free plume (owner,
# 2026-12-14; against the wall it would rise as its mirror image's, room.py): 0.8 x 0.6 x 0.6 m. Resting on the floor
# it exposes 2.16 m^2, so it peaks near 430 kW at the fuel file's burn rate, under the action limits' 500 kW (C3).
DUMPSTER_MIN_M, DUMPSTER_MAX_M = (2.6, 2.0, FLOOR_TOP_M), (3.4, 2.6, 1.0)
# The fan's intake, at the end of a duct from the wall that hangs over the dumpster (owner, 2026-12-14): 1.6 m over the
# contents' top, over their centre. A free plume is narrow (its 1/e radius here is about 0.35 m), so an intake on the
# wall 1 m away would draw only clean air. The duct is not in the grid: thinner than two cells, it would be a thin
# feature (CLAUDE.md), and nothing in this slice reads it. What the fan draws here is a mixed sample of the plume, not
# its centreline (``room.draws``).
INTAKE_M = (3.0, 2.3, 2.6)
# The vendor's stall: a wooden counter and its stock, two cells east of the dumpster and level with it, a metre off the
# wall so its own fire rises as a free plume too. 0.6 x 0.6 x 0.8 m on whole cells, exposing 2.28 m^2, so it peaks
# near 450 kW, under the action limits' 500 kW. Its nearest face is 0.8 m from the dumpster's centroid: inside the
# band where the dumpster's fire lights it (plan §3.1, §5), whose edge the fire's skin puts at 0.96 to 0.98 m and
# whose steady-state bound is about 1.08 m (``tests/test_slice2_stall.py`` holds all three). The vendor stands at its
# north-east corner (``data/npc.yaml``).
STALL_MIN_M, STALL_MAX_M = (3.8, 2.0, FLOOR_TOP_M), (4.4, 2.6, 1.2)


def scene() -> Scene:
    return Scene(
        EXTENT_M,
        (
            Box((0.0, 0.0, 0.0), (12.0, 4.0, FLOOR_TOP_M), "concrete", "floor"),
            Box((1.2, 0.0, 0.4), (12.0, 0.4, 4.4), "concrete", "wall_south"),
            Box((1.2, 3.6, 0.4), (DATA_CENTER_X[0], 4.0, 4.4), "concrete", "wall_north_west"),
            Box((DATA_CENTER_X[0], 3.6, 0.4), (WINDOW_X[0], 4.0, 4.4), "wood", "data_center_wall"),
            Box((WINDOW_X[0], 3.6, 0.4), (WINDOW_X[1], 4.0, WINDOW_Z[0]), "wood", "data_center_sill"),
            Box((WINDOW_X[0], 3.6, WINDOW_Z[0]), (WINDOW_X[1], 4.0, WINDOW_Z[1]), "glass", "data_center_window"),
            Box((WINDOW_X[0], 3.6, WINDOW_Z[1]), (WINDOW_X[1], 4.0, 4.4), "wood", "data_center_lintel"),
            Box((WINDOW_X[1], 3.6, 0.4), (DATA_CENTER_X[1], 4.0, 4.4), "wood", "data_center_wall_east"),
            Box((DATA_CENTER_X[1], 3.6, 0.4), (12.0, 4.0, 4.4), "concrete", "wall_north"),
            Box((11.6, 0.4, 0.4), (12.0, 3.6, 4.4), "concrete", "wall_end"),
            Box((6.0, 2.6, 0.4), (6.6, 3.2, 1.0), "wood", "crate"),
            Box(PALLET_MIN_M, PALLET_MAX_M, "wood", "pallet"),
            Box((9.0, 0.8, 0.4), (9.6, 1.4, 1.0), "wood", "crate_far"),
            Box(DUMPSTER_MIN_M, DUMPSTER_MAX_M, "wood", "dumpster"),
            Box(STALL_MIN_M, STALL_MAX_M, "wood", "stall"),
        ),
    )


def in_puddle(x: float, y: float) -> bool:
    x0, y0, x1, y1 = PUDDLE_XY
    return x0 <= x <= x1 and y0 <= y <= y1
