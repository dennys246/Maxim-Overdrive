"""The fire fixtures' fuel tables (``tests/fixtures/fire``, synthetic: README.md there) as the store and scene tests use
them: the chemistry, the stick and board recipes, a catalogue of both and an empty store."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from maxim_overdrive import data
from simcore.adapters.loaders import read_recipe_documents, read_yaml
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.config import T3
from simcore.core.fuel import FuelDraft, FuelStore, Tables
from simcore.core.fuel_catalogue import RECIPE, FuelCatalogue, Recipe
from simcore.core.fuel_rows import component_order
from simcore.core.inputs import WorldDocuments
from simcore.core.simulation import Simulation
from simcore.core.world_limits import WorldLimits
from tests._log import documents
from tests._sim import no_needs

FIRE = Path(__file__).parent / "fixtures" / "fire"
CHEMISTRY_FIXTURE = Chemistry.from_document(CHEMISTRY.read(read_yaml(FIRE / "chemistry.yaml"), "chemistry"))
STICK = Recipe.from_document(RECIPE.read(read_yaml(FIRE / "recipes" / "a_stick.yaml"), "recipe"))
BOARD = Recipe.from_document(RECIPE.read(read_yaml(FIRE / "recipes" / "b_board.yaml"), "recipe"))
COMPONENTS = component_order(CHEMISTRY_FIXTURE)
LIMITS = data.world_limits()
CATALOGUE = FuelCatalogue(data.materials(), CHEMISTRY_FIXTURE, (STICK, BOARD), LIMITS)


def _stick(i: int, y: float) -> dict[str, object]:
    return {"kind": "rod", "recipe": "stick_like", "region": f"kindling_{i}", "origin_m": [2.0, y, 0.45],
            "axis": [1, 0, 0], "length_m": 0.3, "radius_m": 0.01}  # fmt: skip


# Six sticks on the alley's floor, clear of every primitive and of each other: 720 orders, so an insertion order drawn
# per hash seed or per unseeded draw differs between two builds all but surely; an order by id need not (review Dd1).
SIX_STICKS = [_stick(i, y) for i, y in enumerate((1.4, 1.7, 2.0, 2.3, 2.6, 2.9))]


def fuelled_documents(fuel: Sequence[dict[str, object]]) -> WorldDocuments:
    """The alley's documents with this fixture's chemistry and recipes, and ``fuel`` as its scene's fuel entries."""
    docs = replace(
        documents(),
        chemistry=read_yaml(FIRE / "chemistry.yaml"),
        recipes=tuple(read_recipe_documents(FIRE / "recipes")),
    )
    assert isinstance(docs.scene, dict)
    return replace(docs, scene={**docs.scene, "fuel": list(fuel)})


def empty_store(limits: WorldLimits = LIMITS) -> FuelStore:
    return FuelStore(Tables.empty(len(COMPONENTS)), limits=limits, components=COMPONENTS)


def draft_of(store: FuelStore) -> FuelDraft:
    """A draft of ``store``'s tables that no window holds, for tests of a draft's own rules: it changes no store."""
    return FuelDraft(store.tables, store.snapshot().limits, store.components)


# A rod standing on the alley's floor against wall_south's face (y = 0.4 m): its box spans x 1.98 to 2.02 m and y 0.40
# to 0.44 m, and its cylinder is the 20 mm radius around (2.0, 0.42). Its region, "rod", is object-only (fire_solid §2).
def rod() -> dict[str, object]:
    """A fresh entry for that rod each call, so no test can change another's (delta 2, N-6)."""
    return {"kind": "rod", "recipe": "stick_like", "region": "rod", "origin_m": [2.0, 0.42, 0.4], "axis": [0, 0, 1],
            "length_m": 0.5, "radius_m": 0.02}  # fmt: skip


def fuelled_sim(fuel: Sequence[dict[str, object]]) -> Simulation:
    """The alley at 0.2 m with ``fuel`` placed at construction, and no needs."""
    return Simulation.from_documents(fuelled_documents(fuel), dx_m=0.2, config=T3, needs=no_needs(T3))
