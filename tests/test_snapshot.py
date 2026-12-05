"""`simcore.protocol.encoding.snapshot`: what the client draws from, each channel against its defining formula."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from maxim_overdrive import data
from simcore.core import fields
from simcore.core.readonly import frozen
from simcore.core.scene import Box, Scene
from simcore.protocol.encoding import CHANNELS, GLOW_FULL_C, GLOW_START_C, QUANTIZATIONS, snapshot
from tests._sim import make, physics_steps

LIMITS = data.action_limits()


def _with(frame, **arrays):
    """The frame with some of its cell fields replaced (each a read-only array)."""
    return replace(frame, fields={**frame.fields, **arrays})


def _grid(dx_m, materials):
    """The published frame the encoder reads, never the grid (boundaries §4.2). Tests build their states as frames."""
    return make(
        Scene((2.0, 2.0, 2.0), (Box((0.8, 0, 0), (1.2, 2, 2), "concrete", "wall"),)),
        materials,
        dx_m=dx_m,
        limits=LIMITS,
    ).frames.latest.cells


def test_snapshot_shapes_dtypes_and_metadata(dx_m, materials):
    g = _grid(dx_m, materials)
    s = snapshot(g)
    assert s["shape"] == g.shape
    assert s["cell_size_m"] == g.dx_m
    assert s["time_s"] == g.time_s == 0.0
    sim = make(Scene((2.0, 2.0, 2.0)), materials, dx_m=dx_m, limits=LIMITS)
    physics_steps(sim, 1)  # a later frame, so a constant time_s can't pass (step 3b review, Executor N1)
    assert snapshot(sim.frames.latest.cells)["time_s"] == sim.config.physics_seconds
    for key, dtype in [("material", np.uint8), ("crack", np.uint8), ("glow", np.uint8), ("temperature_c", np.float16)]:
        arr = s[key]
        assert isinstance(arr, np.ndarray)
        assert arr.shape == g.shape, key
        assert arr.dtype == dtype, key


def test_an_intact_cold_world_has_no_crack_and_no_glow(dx_m, materials):
    s = snapshot(_grid(dx_m, materials))
    assert not np.asarray(s["crack"]).any()  # air has integrity 0 but is not "cracked"
    assert not np.asarray(s["glow"]).any()


def test_crack_is_one_minus_integrity_on_solids(dx_m, materials):
    g = _grid(dx_m, materials)
    wall = g.regions["wall"].cells
    g = _with(g, integrity=frozen(np.where(wall, 0.5, g.integrity).astype(np.float32)))
    crack = np.asarray(snapshot(g)["crack"])
    assert (crack[wall] == 128).all()  # round(0.5 * 255) under numpy's round-half-even
    assert (crack[~g.solid] == 0).all()


def test_glow_starts_at_the_draper_point():
    assert GLOW_START_C == 525.0  # where hot solids first glow visibly red
    assert GLOW_FULL_C == 1500.0


@pytest.mark.parametrize(
    ("temp_c", "expected"),
    [
        (GLOW_START_C - 1.0, 0),
        (GLOW_START_C, 0),
        (GLOW_START_C + 0.25 * (GLOW_FULL_C - GLOW_START_C), 64),  # linear: a smoothstep would give 40
        ((GLOW_START_C + GLOW_FULL_C) / 2, 128),
        (GLOW_START_C + 0.75 * (GLOW_FULL_C - GLOW_START_C), 191),
        (GLOW_FULL_C, 255),
        (GLOW_FULL_C + 1000.0, 255),
    ],
)
def test_glow_ramps_from_the_draper_point_on_solids_only(dx_m, materials, temp_c, expected):
    g = _grid(dx_m, materials)
    g = _with(g, temperature=frozen(np.full(g.shape, temp_c)))
    glow = np.asarray(snapshot(g)["glow"])
    assert (glow[g.solid] == expected).all()
    assert (glow[~g.solid] == 0).all()  # hot air does not glow


def test_temperature_is_clamped_to_the_float16_range_it_promises(dx_m, materials):
    g = _grid(dx_m, materials)
    g = _with(g, temperature=frozen(np.full(g.shape, 1.0e9)))
    t = np.asarray(snapshot(g)["temperature_c"])
    assert np.isfinite(t).all()
    assert t.max() == pytest.approx(6000.0, rel=1e-3)
    g = _with(g, temperature=frozen(np.full(g.shape, -1.0e9)))
    t = np.asarray(snapshot(g)["temperature_c"])
    assert t.min() == pytest.approx(-273.0, rel=1e-3)


def test_snapshot_arrays_do_not_alias_the_frame(dx_m, materials):
    g = _grid(dx_m, materials)
    s = snapshot(g)
    np.asarray(s["material"])[:] = 99
    assert (g.material != 99).all()


def test_the_snapshots_channels_are_the_v0_display_set_in_order_and_name_only_registry_fields(materials):
    # Round 1 W6: no test pinned the keys or their order after the snapshot came to read the registry. O119: the
    # protocol names channels (encoding.CHANNELS) and the registry names fields; a stale entry would name neither.
    frame = _grid(0.2, materials)
    assert list(snapshot(frame)) == ["shape", "cell_size_m", "time_s", "material", "crack", "glow", "temperature_c"]
    assert set(CHANNELS) <= {f.name for f in fields.cell_fields()}
    for field_name, channels in CHANNELS.items():
        assert all(c == field_name or c in QUANTIZATIONS for c in channels), field_name
