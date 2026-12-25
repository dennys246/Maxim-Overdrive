"""The fire fixtures' fuel tables (``tests/fixtures/fire``, synthetic: README.md there) as the store and scene tests use
them: the chemistry, the stick and board recipes, a catalogue of both and an empty store."""

from __future__ import annotations

from pathlib import Path

from maxim_overdrive import data
from simcore.adapters.loaders import read_yaml
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.fuel import FuelStore, Tables
from simcore.core.fuel_catalogue import RECIPE, FuelCatalogue, Recipe
from simcore.core.fuel_rows import component_order
from simcore.core.world_limits import WorldLimits

FIRE = Path(__file__).parent / "fixtures" / "fire"
CHEMISTRY_FIXTURE = Chemistry.from_document(CHEMISTRY.read(read_yaml(FIRE / "chemistry.yaml"), "chemistry"))
STICK = Recipe.from_document(RECIPE.read(read_yaml(FIRE / "recipes" / "a_stick.yaml"), "recipe"))
BOARD = Recipe.from_document(RECIPE.read(read_yaml(FIRE / "recipes" / "b_board.yaml"), "recipe"))
COMPONENTS = component_order(CHEMISTRY_FIXTURE)
LIMITS = data.world_limits()
CATALOGUE = FuelCatalogue(data.materials(), CHEMISTRY_FIXTURE, (STICK, BOARD), LIMITS)


def empty_store(limits: WorldLimits = LIMITS) -> FuelStore:
    return FuelStore(Tables.empty(len(COMPONENTS)), limits=limits, components=COMPONENTS)
