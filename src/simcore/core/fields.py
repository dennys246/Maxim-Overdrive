"""The field registry (`docs/design/sim_core.md` §6), code-primary: a `FieldSpec` per field, an `InputSpec` per input.

Each field lists its writers, the one owner of who may write it (§5.1): the write window hands a writable array only to
a declared writer holding its token (`simcore.core.writers`). Each input names its appender and its one resolving law.
`render()` is the committed artifact `docs/generated/fields.md`, compared byte for byte by `tests/test_fields.py`.

Every reader takes its fields from here (§6): the cell store makes one array per cell field, a published frame carries
each, the snapshot draws each field's channels (`simcore.protocol.encoding`) and the per-tick digest hashes each
digested one (`simcore.core.tick_digest`), so a field added here appears in all four. The body and keyed fuel tables
(5b, 6.0a) and the save's column (step 9) join as their steps land.
"""

from __future__ import annotations

from dataclasses import dataclass

# Writers that are not laws: Topology applies world-edit requests (§5.1), and construction sets the authored state.
TOPOLOGY = "topology"
CONSTRUCTION = "construction"
# The save's loader (§6; step 9 reads the file): a declared writer of every saved field. Step 6a's in-memory restore
# (`simcore.core.checkpoint`) installs a checkpoint's read-only arrays as the cells' owners and writes nothing.
LOADER = "loader"
# The laws' names, in the law tuple's order: a mirror of `simcore.core.physics.DEFAULT_LAWS`, its owner, kept here
# because the registry sits below the laws (tests hold the two to each other).
LAW_NAMES = ("damage.loads", "heat", "damage.thermal")
WRITERS = (*LAW_NAMES, TOPOLOGY, CONSTRUCTION, LOADER)
# Who appends an input (§5.1): the applier, from a record's stage 2, and Simulation, which records which source value
# stood at the end of each tick (§3). Each names the `simcore.core` module that appends; tests hold them to that.
APPLIER = "applier"
SIMULATION = "simulation"
APPENDERS = (APPLIER, SIMULATION)


@dataclass(frozen=True)
class FieldSpec:
    """One field: its storage, what it means, and who writes it, in order (laws, then Topology, construction and the
    save's loader). ``default`` fills a cell field an older save lacks, and is a new grid's value unless construction
    paints another. ``snapshot`` names the field's snapshot channels in order (a channel named for its field is the
    field itself; the others are `simcore.protocol.encoding`'s quantizations), or none."""

    name: str
    dtype: str
    units: str
    container: str
    saved: bool
    digested: bool
    writers: tuple[str, ...]
    default: float = 0.0
    snapshot: tuple[str, ...] = ()


@dataclass(frozen=True)
class InputSpec:
    """One input kind: who appends it, and the one law that resolves it (§5.1: one resolver per input kind)."""

    name: str
    appender: str
    resolver: str


_BUILT = (CONSTRUCTION, LOADER)

FIELDS = (
    FieldSpec("material", "uint8", "material id", "cells", True, True, (TOPOLOGY, *_BUILT), snapshot=("material",)),
    FieldSpec("original_material", "uint8", "material id", "cells", True, True, (TOPOLOGY, *_BUILT)),
    FieldSpec(
        "integrity",
        "float32",
        "1",
        "cells",
        True,
        True,
        ("damage.loads", "damage.thermal", TOPOLOGY, *_BUILT),
        snapshot=("crack",),
    ),
    FieldSpec(
        "temperature", "float64", "degC", "cells", True, True, ("heat", *_BUILT), 20.0, ("glow", "temperature_c")
    ),
    # sim_core.md §7: each cell's one owner, 0 for none. Topology paints and names, so it is its only runtime writer.
    FieldSpec("region_id", "uint16", "region id", "cells", True, True, (TOPOLOGY, *_BUILT)),
    FieldSpec("regions", "region table", "-", "table", True, True, (TOPOLOGY, *_BUILT)),
)


def cell_fields() -> tuple[FieldSpec, ...]:
    """The fields stored one value per cell, in registry order: the cell store's arrays, a frame's, the snapshot's
    sources and the digest's first members. Read from the registry when asked, so every reader sees one registry."""
    return tuple(f for f in FIELDS if f.container == "cells")


INPUTS = (
    InputSpec("sources", APPLIER, "heat"),
    InputSpec("source_exposure", SIMULATION, "heat"),
    InputSpec("loads", APPLIER, "damage.loads"),
)

_WRITERS_OF = {f.name: f.writers for f in FIELDS}


def writers_of(field: str) -> tuple[str, ...]:
    """The declared writers of ``field``, or a KeyError for a field the registry doesn't hold."""
    return _WRITERS_OF[field]


def render() -> str:
    """The registry as the committed artifact `docs/generated/fields.md`."""
    lines = [
        "# Field registry (generated)",
        "",
        "Generated from `src/simcore/core/fields.py` by `simcore.core.fields.render()`; `tests/test_fields.py`",
        "compares it byte for byte. Edit the code, never this file. The contract is `docs/design/sim_core.md` §6.",
        "",
        "| Field | dtype | units | container | saved | digested | default | snapshot channels | writers, in order |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for f in FIELDS:
        default = f"{f.default:g}" if f.container == "cells" else "-"
        channels = ", ".join(f"`{c}`" for c in f.snapshot) or "-"
        lines.append(
            f"| `{f.name}` | {f.dtype} | {f.units} | {f.container} | {'yes' if f.saved else 'no'} | "
            f"{'yes' if f.digested else 'no'} | {default} | {channels} | {', '.join(f.writers)} |"
        )
    lines += ["", "| Input | appended by | resolved by |", "|---|---|---|"]
    lines += [f"| `{i.name}` | {i.appender} | {i.resolver} |" for i in INPUTS]
    return "\n".join(lines) + "\n"
