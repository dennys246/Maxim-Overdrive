"""The data center's window (plan §3.1, S2-8): glass through the wall's thickness, drawn see-through by the client,
opaque to radiation's ray (R5)."""

import numpy as np
from slice2_server import alley, config, los, view
from slice2_server.sim import Sim

from maxim_overdrive import data

TABLE = data.materials()
GLASS = TABLE.by_name["glass"].id
C = config.load()


def test_the_window_is_glass_through_the_walls_thickness_on_whole_cells() -> None:
    sim = Sim(C)
    f, dx = sim.frame, sim.frame.dx_m
    (x0, x1), (z0, z1) = alley.WINDOW_X, alley.WINDOW_Z
    window = np.asarray(f.material)[
        round(x0 / dx) : round(x1 / dx), round(3.6 / dx) : round(4.0 / dx), round(z0 / dx) : round(z1 / dx)
    ]
    assert window.shape[1] >= 2, "two cells of the 0.2 m grid at least (CLAUDE.md, thin features)"
    assert (window == GLASS).all()
    assert int((np.asarray(f.material) == GLASS).sum()) == window.size, "and no glass anywhere else"
    assert alley.DATA_CENTER_X[0] < x0 < x1 < alley.DATA_CENTER_X[1], "inside the data center's span of the wall"


def test_the_ray_stops_at_the_glass_but_the_eye_does_not() -> None:
    sim = Sim(C)
    dumpster = sim.fire.fuels["dumpster"].centroid
    mid_x, mid_z = sum(alley.WINDOW_X) / 2, sum(alley.WINDOW_Z) / 2
    assert sim._sight("dumpster", dumpster, (mid_x, 3.5, mid_z), None), "a precondition: clear up to the glass"
    assert not sim._sight("dumpster", dumpster, (mid_x, 3.9, mid_z), None), "the glass stops radiation's ray"
    assert "glass" not in los.PASSING
    assert view.SEE_THROUGH == ("glass",), "and the client draws it see-through"
