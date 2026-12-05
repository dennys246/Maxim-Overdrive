"""Display quantization: the arrays a client uploads as 3-D textures, made from a published frame's cells.

Presentation only (boundaries §8.3): the core never imports this module, and neither does the SEM membrane, so what
a renderer is shown can't feed back into physics or perception. It reads a frame (``World.frames.latest.cells``),
never the grid, so the protocol layer reaches no cells, laws or geometry (boundaries §2.2, the skip-layer rule).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any

import numpy as np
import numpy.typing as npt

from simcore.core import fields as registry
from simcore.core.frames import CellFrame

# Glow starts near the Draper point (~525 °C), where hot solids first emit visible red light.
GLOW_START_C = 525.0
GLOW_FULL_C = 1500.0

Quantize = Callable[[CellFrame, npt.NDArray[Any]], npt.NDArray[Any]]


def _crack(frame: CellFrame, integrity: npt.NDArray[Any]) -> npt.NDArray[Any]:
    crack: npt.NDArray[np.uint8] = np.round((1.0 - np.clip(integrity, 0.0, 1.0)) * frame.solid * 255).astype(np.uint8)
    return crack


def _glow(frame: CellFrame, temperature: npt.NDArray[Any]) -> npt.NDArray[Any]:
    glow = np.clip((temperature - GLOW_START_C) / (GLOW_FULL_C - GLOW_START_C), 0.0, 1.0) * frame.solid
    return np.round(glow * 255).astype(np.uint8)


def _temperature_c(frame: CellFrame, temperature: npt.NDArray[Any]) -> npt.NDArray[Any]:
    shown: npt.NDArray[np.float16] = np.clip(temperature, -273.0, 6000.0).astype(np.float16)
    return shown


# The quantized channels and how each is drawn from its field.
QUANTIZATIONS: Mapping[str, Quantize] = MappingProxyType(
    {"crack": _crack, "glow": _glow, "temperature_c": _temperature_c}
)

# Which channels this legacy snapshot (the slice viewer's display set) draws from each registry cell field, in order
# (O119: the protocol names channels, the registry fields). The wire's channels are client_rendering.md §4.2's,
# implemented by catalogue.V0; this set differs from them (glow, no region) until step 7 builds the wire's frames from
# fields. A channel named for its field is the field as it is; a field with no entry is drawn that way under its own
# name, so a field the registry gains reaches the snapshot without an edit here.
CHANNELS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "material": ("material",),
        "original_material": (),
        "integrity": ("crack",),
        "temperature": ("glow", "temperature_c"),
        "region_id": (),
    }
)


def snapshot(frame: CellFrame) -> dict[str, object]:
    """Quantized per-cell state for a renderer: the arrays a client uploads as 3-D textures, each registry cell field's
    channels (``CHANNELS``) in registry order (sim_core.md §6).

    ``crack`` (1 - integrity) and ``glow`` are ready shader inputs, so the finest physical state shows up directly as
    cracks, scorching and glowing metal without the renderer knowing any physics.
    """
    out: dict[str, object] = {"shape": frame.shape, "cell_size_m": frame.dx_m, "time_s": frame.time_s}
    for spec in registry.cell_fields():
        values = frame.fields[spec.name]
        for channel in CHANNELS.get(spec.name, (spec.name,)):
            out[channel] = values.copy() if channel == spec.name else QUANTIZATIONS[channel](frame, values)
    return out
