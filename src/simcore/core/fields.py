"""The field registry (`docs/design/sim_core.md` §6), code-primary: a `FieldSpec` per field, an `InputSpec` per input.

Each field lists its writers, the one owner of who may write it (§5.1): the write window hands a writable array only to
a declared writer holding its token (`simcore.core.writers`). Each input names its appender and its one resolving law.
`render()` is the committed artifact `docs/generated/fields.md`, compared byte for byte by `tests/test_fields.py`.

Every reader takes its fields from here (§6): the cell store makes one array per cell field, a published frame carries
each, the snapshot draws each field's channels (`simcore.protocol.encoding`, which owns the channels' names, O119) and
the per-tick digest hashes each digested one (`simcore.core.tick_digest`), so a field added here appears in all four.
The keyed fuel tables (fire_solid §1.1), declared reserved at 6.0a as world_model §7 reserves its channels, are
6.0b's `FuelStore`'s: Topology writes them, holding its token (`FuelDraft.append`), and the digest hashes them as its
member 10. `fuel_contact`, derived, stays reserved until contact (6.0b PR (6)). The body tables (5b) and the save's
column (step 9) join as their steps land.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType

# Writers that are not laws: Topology applies world-edit requests (§5.1), and construction sets the authored state.
TOPOLOGY = "topology"
CONSTRUCTION = "construction"
# The save's loader (§6; step 9 reads the file): a declared writer of every saved field. Step 6a's in-memory restore
# (`simcore.core.checkpoint`) installs a checkpoint's read-only arrays as the cells' owners and writes nothing.
LOADER = "loader"
# The laws' names, in the law tuple's order: a mirror of `simcore.core.physics.DEFAULT_LAWS`, its owner, kept here
# because the registry sits below the laws (tests hold the two to each other).
LAW_NAMES = ("damage.loads", "heat", "damage.thermal")
# The body store's window (sem_stimuli.md §7.1, O195): its holder, the orchestrator, narrows the store to one per-tick
# law at a time, and the store checks the law against its fields' writers in the registry the simulation assembled.
STORE = "store"
# The applier writes the body store's rows at a record's stage 2 (a join's initial values, a leave's removal;
# boundaries.md §6.4), after the loader in a field's writers; it is also an input appender (below).
APPLIER = "applier"
WRITERS = (*LAW_NAMES, TOPOLOGY, CONSTRUCTION, LOADER, APPLIER, STORE)
# Who appends an input's rows (§5.1), and who ends them: the applier, from a v0 record's stage 2; `body.held`, a held
# act's stage 2 (kindle, douse); `body.stage2`, a leave's, and `body.motion`, step 2's expiry, which end a pilot and its
# source through the pilots table; and Simulation, which records which source value stood at the end of each tick
# (§3). Each names the `simcore.core` module whose code asks for the write; the table's own methods are its mechanism,
# not a writer. An ownership scan holds each write it can read in the source (not through an alias or a dunder call)
# and every table call to them (tests/test_ownership.py).
HELD = "body.held"
STAGE2 = "body.stage2"
MOTION = "body.motion"
SIMULATION = "simulation"
APPENDERS = (APPLIER, HELD, SIMULATION)
ENDERS = (APPLIER, HELD, STAGE2, MOTION)
# The world-edit requests each law may hand Topology (§5.1), by kind. Topology writes its fields on these laws' behalf,
# so a lane's producers count a requesting law upstream of every field Topology writes (O195), and the orchestrator
# refuses a law's request of a kind not listed here (`simcore.core.physics`).
REQUEST_KINDS = ("destroy", "paint", "name_region", "insert_fuel")
REQUESTS = MappingProxyType({"damage.loads": ("destroy",), "damage.thermal": ("destroy",)})


# The one closed unit vocabulary (sim_core.md §6, O176 R1): every unit any module carries, physical or delivered, by
# name, with what it means. A field, every format's field annotation, an item type's consumable, a need file's store,
# effector or parameter, a frame's quantity, the wire catalogue and a stimulus row take units only from here
# (`tests/test_fields.py` holds the fields, `tests/test_formats.py` the rest); each conversion between two of them is
# stated once, at its seam.
UNITS = MappingProxyType(
    {
        "-": "no unit: a table or record whose rows or members carry their own",
        "1": "dimensionless",
        "ratio": "a fraction from 0 to 1",
        "flag": "0 or 1: false or true",
        "id": "an identifier into a table the document or the catalogue names",
        "material id": "an index into the material table",
        "region id": "an index into the region table",
        "index": "a 1-based index into a list a document or welcome declares, 0 for none",
        "celsius": "degrees Celsius",
        "K": "kelvin",
        "K, quantity": "a ramp's points: kelvin, then the quantity's own unit",
        "J": "joules",
        "J/K": "joules per kelvin: a heat capacity",
        "J/kg": "joules per kilogram",
        "J/kg reactant": "joules per kilogram of a reaction's reactant",
        "J/mol": "joules per mole",
        "J/(kg K)": "joules per kilogram per kelvin: a specific heat",
        "J/(m3 K)": "joules per cubic metre per kelvin: a volumetric heat capacity",
        "W": "watts",
        "W/K": "watts per kelvin: a conductance",
        "W/(m K)": "watts per metre per kelvin: a thermal conductivity",
        "W/(m2 K)": "watts per square metre per kelvin: a heat transfer coefficient",
        "W/K per L/min": "watts per kelvin per litre a minute: a conductance carried by a flow",
        "m": "metres",
        "m2": "square metres",
        "m/s": "metres a second",
        "1/m": "per metre",
        "mm": "millimetres",
        "um": "micrometres",
        "mrad": "milliradians",
        "cielab_hundredths": "a CIELAB (D65) coordinate in hundredths",
        "s": "seconds",
        "1/s": "per second",
        "kg": "kilograms",
        "kg/kg": "kilograms per kilogram: a mass fraction",
        "kg/kg reactant": "kilograms per kilogram of a reaction's reactant",
        "kg/m3": "kilograms per cubic metre",
        "kg/m3 of bulk": "kilograms per cubic metre of a fuel's bulk volume",
        "g": "grams",
        "L": "litres",
        "L/min": "litres a minute",
        "g/min": "grams a minute",
        "g/s": "grams a second",
        "K/s": "kelvin a second",
        "1/K": "per kelvin",
        "L/min per K": "litres a minute per kelvin: a flow's gain on a temperature signal",
        "g/min per K": "grams a minute per kelvin: a mass flow's gain on a temperature signal",
        "W/K2": "watts per kelvin squared: a heat rate's gain on a product of two temperature signals",
        "atoms": "a count of atoms",
        "characters": "a count of characters",
        "nodes": "a count of nodes",
        "objects": "a count of objects",
        "primitives": "a count of primitives",
        "segments": "a count of segments",
        "ticks": "a count of ticks",
    }
)


@dataclass(frozen=True)
class FieldSpec:
    """One field: its storage, what it means, and who writes it, in order (laws, then Topology, construction and the
    save's loader). ``default`` fills a cell field an older save lacks, and is a new grid's value (temperature's is the
    scene's ambient, which construction sets). A ``reserved`` field is declared before its store exists: no reader
    allocates, publishes or digests it, and its writers arrive with the step that builds it."""

    name: str
    dtype: str
    units: str
    container: str
    saved: bool
    digested: bool
    writers: tuple[str, ...]
    default: float = 0.0
    reserved: bool = False
    perceivable: bool = False  # a stimulus model may read it (sem_stimuli.md §7.4): a reviewed choice, never a default


@dataclass(frozen=True)
class InputSpec:
    """One input kind: the modules that append its rows, the one law that resolves it (§5.1: one resolver per input
    kind), and the modules that end its rows before their resolver is done with them."""

    name: str
    appenders: tuple[str, ...]
    resolver: str
    enders: tuple[str, ...] = ()


_BUILT = (CONSTRUCTION, LOADER)

FIELDS = (
    FieldSpec("material", "uint8", "material id", "cells", True, True, (TOPOLOGY, *_BUILT)),
    FieldSpec("original_material", "uint8", "material id", "cells", True, True, (TOPOLOGY, *_BUILT)),
    FieldSpec(
        "integrity",
        "float32",
        "1",
        "cells",
        True,
        True,
        ("damage.loads", "damage.thermal", TOPOLOGY, *_BUILT),
    ),
    FieldSpec("temperature", "float64", "celsius", "cells", True, True, ("heat", *_BUILT), 20.0),
    # sim_core.md §7: each cell's one owner, 0 for none. Topology paints and names, so it is its only runtime writer.
    FieldSpec("region_id", "uint16", "region id", "cells", True, True, (TOPOLOGY, *_BUILT)),
    FieldSpec("regions", "region table", "-", "table", True, True, (TOPOLOGY, *_BUILT)),
    # world_model.md §2 (O249): destroyed solid mass and heat per material, and the air that filled the cells. Topology
    # books them as it destroys; a checkpoint's loader restores them; construction destroys nothing.
    FieldSpec("debris_pool", "table keyed by material id", "-", "pool", True, True, (TOPOLOGY, LOADER)),
    FieldSpec("air_fill", "kg and J", "-", "pool", True, True, (TOPOLOGY, LOADER)),
    # fire_solid §1.1's keyed tables: Topology inserts an object's rows (§1.4), and a checkpoint's loader restores
    # them (sim_core §2); construction inserts through Topology. `contact` is derived (F15), so neither saved nor
    # digested, and reserved until contact (6.0b PR (6)).
    *(
        FieldSpec(name, f"table keyed by {key}", "-", "fuel table", True, True, (TOPOLOGY, LOADER))
        for name, key in (
            ("fuel_objects", "object_id u32"),
            ("fuel_segments", "(object_id, seg)"),
            ("fuel_nodes", "(object_id, seg, part, node)"),
        )
    ),
    FieldSpec(
        "fuel_contact", "table keyed by (cell, object_id, seg)", "-", "fuel table", False, False, (), reserved=True
    ),
    # sem_stimuli.md §7.1's seams, reserved by the SEM 5a half (O177). The exchange is contact's two-rate flux, booked
    # antisymmetrically (world_model §4): written by contact each tick it runs and read by the solid law at its physics
    # step, so it is carried state, saved and digested (sim_core §5.1). The emitters are rebuilt each tick: neither.
    FieldSpec(
        "contact_exchange",
        "table keyed by (contact component, object_id)",
        "J",
        "exchange",
        True,
        True,
        (),
        reserved=True,
    ),
    FieldSpec(
        "radiant_emitters",
        "table keyed by (writer law, object_id, primitive id)",
        "W",
        "emitter table",
        False,
        False,
        (),
        reserved=True,
    ),
)


def cell_fields() -> tuple[FieldSpec, ...]:
    """The fields stored one value per cell, in registry order: the cell store's arrays, a frame's, the snapshot's
    sources and the digest's first members. Read from the registry when asked, so every reader sees one registry."""
    return tuple(f for f in FIELDS if f.container == "cells")


INPUTS = (
    InputSpec("sources", (APPLIER, HELD), "heat", (APPLIER, HELD, STAGE2, MOTION)),
    InputSpec("source_exposure", (SIMULATION,), "heat"),
    InputSpec("loads", (APPLIER,), "damage.loads"),
    InputSpec("pilots", (HELD,), "heat", (HELD, STAGE2, MOTION)),  # a pilot's power reaches heat through its source
)

_WRITERS_OF = {f.name: f.writers for f in FIELDS}


def writers_of(field: str) -> tuple[str, ...]:
    """The declared writers of ``field``, or a KeyError for a field the registry doesn't hold."""
    return _WRITERS_OF[field]


def requests_of(law: str) -> tuple[str, ...]:
    """The request kinds ``law`` may hand Topology: none for a law the registry lists none for."""
    return REQUESTS.get(law, ())


def render() -> str:
    """The registry as the committed artifact `docs/generated/fields.md`."""
    lines = [
        "# Field registry (generated)",
        "",
        "Generated from `src/simcore/core/fields.py` by `simcore.core.fields.render()`; `tests/test_fields.py`",
        "compares it byte for byte. Edit the code, never this file. The contract is `docs/design/sim_core.md` §6.",
        "",
        "| Field | dtype | units | container | saved | digested | perceivable | default | writers, in order |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for f in FIELDS:
        default = f"{f.default:g}" if f.container == "cells" else "-"
        lines.append(
            f"| `{f.name}` | {f.dtype} | {f.units} | {f.container} | {'yes' if f.saved else 'no'} | "
            f"{'yes' if f.digested else 'no'} | {'yes' if f.perceivable else 'no'} | {default} | "
            f"{', '.join(f.writers) or 'reserved'} |"
        )
    lines += ["", "| Unit | meaning |", "|---|---|"]
    lines += [f"| `{name}` | {meaning} |" for name, meaning in UNITS.items()]
    lines += ["", "| Input | appended by | resolved by | ended by |", "|---|---|---|---|"]
    lines += [
        f"| `{i.name}` | {', '.join(i.appenders)} | {i.resolver} | {', '.join(i.enders) or '-'} |" for i in INPUTS
    ]
    lines += ["", "| Law | may request of Topology |", "|---|---|"]
    lines += [f"| {law} | {', '.join(kinds)} |" for law, kinds in REQUESTS.items()]
    return "\n".join(lines) + "\n"
