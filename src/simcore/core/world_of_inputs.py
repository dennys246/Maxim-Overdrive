"""A world made from its inputs, and a restore's inputs checked against the run's (6.0b; fire_solid §1.4, O152).

`constructed` is construction, tick 0, as a whole: the scene painted and its fuel inserted into the store, with the
store's draft committed only after construction's window has. `check_documents` refuses a restore's documents
unless they are the ones its checkpoint's run was built from. Neither is one of the steps it calls:
`scene.constructing` is construction's window alone, `Scene.build` the paint inside it, and `inputs.build` the reading
of a world's documents into the inputs this module takes. `Simulation` calls both; nothing else does.
"""

from __future__ import annotations

from simcore.core.checkpoint import Checkpoint
from simcore.core.fuel import FuelSnapshot, FuelStore
from simcore.core.fuel_catalogue import FuelCatalogue
from simcore.core.inputs import WorldInputs
from simcore.core.limits import ActionLimits
from simcore.core.materials import MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Scene
from simcore.core.world import World
from simcore.core.world_limits import WorldLimits

__all__ = ["check_documents", "constructed"]


def constructed(
    scene: Scene, materials: MaterialTable, *, dx_m: float, limits: ActionLimits, catalogue: FuelCatalogue | None
) -> World:
    """Construction (tick 0): the scene painted and its fuel inserted in one batch, into a store built from
    ``catalogue``, whose draft commits only after construction's window has, so a scene the build refuses leaves no
    store behind (fire_solid §1.4). Without a catalogue the world has no store."""
    if catalogue is None:
        return World(scene.build(materials, dx_m=dx_m), limits=limits)
    store = FuelStore.of(catalogue)
    draft = store.draft()
    grid = scene.build(materials, dx_m=dx_m, catalogue=catalogue, fuel=draft)
    store.commit(draft)
    return World(grid, limits=limits, fuel=store)


def check_documents(inputs: WorldInputs, checkpoint: Checkpoint) -> None:
    """Refuse ``inputs`` unless they are the documents ``checkpoint``'s run was built from: every entry of its
    identity, the material table and action limits its world holds, and the fuel store's shape the catalogue gives
    (its world limits and density columns; its tables are the digest's to check)."""
    if checkpoint.named is None:
        raise Refused("the checkpoint's run was built without its documents", code=RefusalCode.CONTENT_MISMATCH)
    differ = inputs.identity.differences(checkpoint.named)
    if dict(inputs.materials.by_name) != dict(checkpoint.materials.by_name) or inputs.limits != checkpoint.limits:
        differ = differ or ["material table or action limits"]
    if not _fuel_fits(inputs.catalogue, checkpoint.fuel):
        differ = differ or ["fuel store"]
    if differ:
        raise Refused(
            f"the documents are not the checkpoint's run's: {', '.join(differ)}", code=RefusalCode.CONTENT_MISMATCH
        )


def _fuel_fits(catalogue: FuelCatalogue, fuel: FuelSnapshot | None) -> bool:
    """Whether ``fuel`` is a store ``catalogue`` builds (`FuelStore.of`, their one holder): present, with its world
    limits and density columns. Anything not of those exact types is no such store, refused before any comparison
    could raise (review Td1); a field forged past its own type's constructor is the loader's (Td2)."""
    if not (
        type(fuel) is FuelSnapshot
        and type(fuel.limits) is WorldLimits
        and type(fuel.components) is tuple
        and all(type(c) is str for c in fuel.components)
    ):
        return False
    built = FuelStore.of(catalogue).snapshot()
    return fuel.limits == built.limits and fuel.components == built.components
