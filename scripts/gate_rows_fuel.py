"""The gate registry's rows for step 6.0b's fuel store (fire_solid §1, §5.2): a scene's ``fuel:`` entries, the
placements they make and the store that admits them. ``gate_rows.py`` merges them into its table; ``lint_gates.py``
checks both (the 6.0b PR (2) review, W2 and T4).
"""

from __future__ import annotations

from gate_row import Gate

_V = "validation"
_STORE = "tests/test_fuel_objects.py"
_SCENE = "tests/test_scene_fuel.py"
_OBJECT_ONLY = "tests/test_object_only.py"

FUEL_GATE_MODULES = (
    "src/simcore/core/fuel_geometry.py",
    "src/simcore/core/scene_fuel.py",
    "src/simcore/core/fuel.py",
)

FUEL_GATES: dict[str, Gate] = {
    # a scene's entries: the axis rule (O267) at the entry, then what the scene alone and the catalogue judge
    **{
        f"src/simcore/core/scene_fuel.py::{n}": Gate(_V, _SCENE, "meets")
        for n in ("FuelEntry.from_document", "check_entries", "check_ambient", "requests")
    },
    "src/simcore/core/scene_fuel.py::FuelEntry": Gate(_V, _SCENE, "no input"),
    # a placement refuses an axis off x, y and z, and a coordinate or size not a whole number of micrometres
    **{
        f"src/simcore/core/fuel_geometry.py::{n}": Gate(_V, _STORE, "meets")
        for n in ("Placement", "axis_of", "coordinate_um", "strips_um")
    },
    # what a placement derives, after it has refused
    **{
        f"src/simcore/core/fuel_geometry.py::{n}": Gate(_V, _STORE, "no input")
        for n in (
            "Axis",
            "Axis.unit",
            "node_thicknesses_m",  # its raises are invariants no input reaches (delta review Td2)
            "Placement.box_um",
            "Placement.depth_m",
            "Placement.face_axis",
            "Placement.footprint",
            "Placement.length_m",
            "solid_of",
        )
    },
    # the store: the world limits, the counter and fuel against fuel refuse an object before anything is appended
    **{
        f"src/simcore/core/fuel.py::{n}": Gate(_V, _STORE, "meets")
        for n in ("judge", "FuelDraft.admit", "FuelDraft.refuse_past_objects")
    },
    # their raises are invariants no input reaches until a save loader or `imagine` does (delta review Td2)
    **{f"src/simcore/core/fuel.py::{n}": Gate(_V, _STORE, "no input") for n in ("FuelDraft.append", "FuelStore")},
    # what acts and readings ask of the store and a shape (fire_solid §2, O215, O299): a region name the applier or
    # the frame has found, and a strike point stage 1 has judged finite, though of any size: a huge coordinate squares
    # to inf and compares False (review, Trust SF2); none of them raises
    **{
        f"src/simcore/core/fuel.py::{n}": Gate(_V, _OBJECT_ONLY, "no input")
        for n in ("object_only", "object_holds", "object_shape", "object_shapes")
    },
    **{f"src/simcore/core/fuel_geometry.py::{n}": Gate(_V, _OBJECT_ONLY, "no input") for n in ("holds_m", "holds_um")},
    **{
        f"src/simcore/core/fuel.py::{n}": Gate(_V, _STORE, "no input")
        for n in (
            "appended",
            "FuelDraft",
            "FuelDraft.close",  # by its store's window as it closes (round 1's A1, C2)
            "FuelDraft.next_object_id",
            "FuelDraft.tables",
            "FuelStore.components",
            "FuelStore.drafting",
            "FuelStore.of",  # from a catalogue `FuelCatalogue` has judged
            "FuelStore.restored",  # an in-memory checkpoint's; a save's loader moves it to "meets" (Td2)
            "FuelStore.snapshot",
            "FuelStore.tables",
            "FuelStore.version",
            "FuelSnapshot",
            "Tables",
            "Tables.empty",
            "Tables.nodes_count",
            "Tables.objects_count",
            "Tables.padded_nodes",
            "Tables.segments_count",
            "Tables.solids",
            "Tables.widest_part",
        )
    },
    # a checkpoint's restore: its parts' types, its documents against its run's, its state against its digests, for
    # a checkpoint `take` built. An in-memory one's today; step 9's save loader, which builds `Checkpoint` and `Member`
    # itself, moves it to "meets" with `FuelStore.restored` (reviews Tr5, Tx3)
    "src/simcore/core/simulation.py::Simulation.restore": Gate(_V, "tests/test_inputs.py", "no input"),
}
