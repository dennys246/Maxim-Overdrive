"""This game's shipped data: where it lives, and the tables the game runs with.

The engine has no default path into anyone's data (boundaries §3); the game says where its files are and passes the
loaded tables to the engine as required parameters.
"""

from __future__ import annotations

import re
from pathlib import Path

from simcore.adapters.agent_files import load_agent_data
from simcore.adapters.loaders import (
    DataPath,
    existing_directory,
    load_action_limits,
    load_chemistry,
    load_materials,
    load_world_limits,
    read_need_documents,
)
from simcore.core.agent_data import AgentData
from simcore.core.checks import shown
from simcore.core.chemistry import Chemistry
from simcore.core.fuel_catalogue import FuelCatalogue
from simcore.core.inputs import NeedRegistry
from simcore.core.inputs import needs as registered
from simcore.core.limits import ActionLimits
from simcore.core.materials import MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.world_limits import WorldLimits
from simcore.protocol.tiers import RigProfile

__all__ = [
    "action_limits",
    "agents",
    "chemistry",
    "data_dir",
    "fuel_catalogue",
    "materials",
    "needs",
    "rig_profile",
    "world_limits",
]

# This module does path arithmetic only; the file gate (simcore.adapters.loaders) touches the filesystem.
# tests/test_input_allowlist.py holds its Path attributes to PATH_ARITHMETIC (delta round 4, S-d).
RIG_NAME = re.compile(r"[A-Za-z0-9_-]+")


def data_dir(here: Path | None = None) -> DataPath:
    """Bundled data: inside the wheel when installed, the repo's ``data/`` in a checkout. Neither is a FileNotFoundError
    that names both, never a path that silently doesn't exist (boundaries §11.2, W5). ``here`` is this package's
    directory; a test passes another. It is a ``DataPath``, which only the file gates open (B29), so game code can't
    read a data file past the strict YAML gate."""
    # The gate resolves the package first, so a symlinked package finds the data beside the real one (delta round 6,
    # Executor N-h), and hands back only a DataPath.
    package = Path(__file__).parent if here is None else here
    return existing_directory(package, ("_data", "../../data"), "no game data (installed, then checkout)")


def agents() -> AgentData:
    """The game's NPC worker data (``data/agents/``): the limits a host's ``spawn_worker`` passes as ``--limits``
    (agent_channel.md §2, O254), the thought budget and the stream keys."""
    return load_agent_data(data_dir() / "agents")


def materials() -> MaterialTable:
    """The game's material table (``data/materials/core.yaml``)."""
    return load_materials(data_dir() / "materials" / "core.yaml")


def action_limits() -> ActionLimits:
    """The game's action limits (``data/world/actions.yaml``)."""
    return load_action_limits(data_dir() / "world" / "actions.yaml")


def chemistry() -> Chemistry:
    """The game's fire chemistry (``data/materials/chemistry.yaml``): empty until its entries can be cited (owner,
    2026-12-07); the PMMA and pine sets are test fixtures."""
    return load_chemistry(data_dir() / "materials" / "chemistry.yaml")


def needs(tick_us: int) -> NeedRegistry:
    """The game's needs (bodies.md §8.4): each shipped need's file, ``data/needs/<name>.yaml``, parsed at the gate and
    registered with its module at the world's tick, which judges each cadence (a whole number of ticks)."""
    return registered(read_need_documents(data_dir() / "needs"), tick_us=tick_us)


def world_limits() -> WorldLimits:
    """The game's world limits (``data/world/limits.yaml``)."""
    return load_world_limits(data_dir() / "world" / "limits.yaml")


def fuel_catalogue() -> FuelCatalogue:
    """Every fuel table the game ships, judged together. It has no recipes until step 8's ``content/`` brings them."""
    return FuelCatalogue(materials(), chemistry(), (), world_limits())


def rig_profile(name: str) -> RigProfile:
    """A shipped rendering tier by name (``data/rigs/<name>.yaml``). The name is a bare name: no separator, no ``..``
    and no absolute path, so it can't reach a file outside ``data/rigs/`` (delta round 4, D4-N2)."""
    if not isinstance(name, str) or not RIG_NAME.fullmatch(name):
        raise Refused(f"a rig name is letters, digits, '_' and '-' only, got {shown(name)}", code=RefusalCode.BAD_NAME)
    return RigProfile.load(data_dir() / "rigs" / f"{name}.yaml")
