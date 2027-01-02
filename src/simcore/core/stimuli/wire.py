"""The SEM stimulus contract's wire half (`docs/design/sem_stimuli.md` §3.2, §4.2 and §6.2 own it): what crosses the
channel to an NPC's worker. A binding table, a `BoundFrame` and the receipts it carries, each a closed, versioned format
with a document form in `agent_channel.md` §4's encodings: a float as
its IEEE-754 bits in 16 lowercase hex, a digest as its ``scheme:hex`` string, a dataclass as an object keyed by its
field names.

The worker reads this module, so it imports only `checks`, `digest`, `readonly`, `refusals` and numpy
(``AGENTS_SURFACE``, §7.3): nothing here reaches a body, a field or the world. A digest is `core.digest`'s, its one
owner, so a scheme this reader doesn't know is refused by name, and the worker recomputes ``bindings_digest`` itself
(O270). Rows, sites and receptors are names here; what a row
measures, whether a binding fits a body, and the binding table's reader (a join logs the table, so it is a
declared `Format`) are `schema.py`'s.
"""

from __future__ import annotations

import math
import re
import struct
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
import numpy.typing as npt

from simcore.core.checks import MAX_PID_BYTES, identity_key, known_keys, shown, whole_number
from simcore.core.digest import canonical, check_digest, digest
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused

__all__ = [
    "BINDING_TABLE_VERSION",
    "BOUND_FRAME_VERSION",
    "MAX_BINDINGS",
    "MAX_SITES",
    "MAX_TABLE_BYTES",
    "RECEIPT_VERSION",
    "Binding",
    "BindingTable",
    "BoundFrame",
    "Receipt",
    "ReceiptKind",
    "binding_table_document",
    "bindings_digest",
    "bound_frame_document",
    "hex_float",
    "read_bound_frame",
    "read_hex_float",
]

BINDING_TABLE_VERSION = 1
BOUND_FRAME_VERSION = 1  # a receipt's format rides it (§5)
RECEIPT_VERSION = 1  # the receipt vocabulary's version, the log header's `receipt_version` (§6.2)

# Counts, each refused `over_budget` wherever it is met (a document's list or a constructor's), each counted before
# its items are read. The worker can't import the body, so `test_stimuli_rows` ties them to it.
MAX_SITES = 256  # a binding's sites lie in one site set, which holds at most `body.spec.MAX_POINTS` points
MAX_BINDINGS = 768  # every receptor class v1's rows feed (3), each bound alone at every point a site set holds
# A table's document in c14n-1 UTF-8 bytes (O295): what the largest join line leaves of the log's MAX_LINE_BYTES once
# every other member is at its longest, so every join a reader accepts is one the writer logs and §3.2's refusal stays
# a logged `bindings_invalid`. The core can't import the host's budget; `test_agents_log` derives this exactly.
MAX_TABLE_BYTES = 1_010_861
SEQ_LIMIT = 2**53  # a record's seq, like every integer on the wire, is below 2**53 (`boundaries.md` §9.1)

_HEX64 = re.compile(r"[0-9a-f]{16}")


class ReceiptKind(StrEnum):
    """v1's receipt kinds (§6.2, D15): target-independent, so a receipt never says whether a target existed."""

    MALFORMED = "malformed"
    LIMIT = "limit"
    ACCEPTED = "accepted"
    HANDS_FULL = "hands_full"
    EMPTY_HANDED = "empty_handed"
    ACT_NOT_OFFERED = "act_not_offered"
    ITEM_SPENT = "item_spent"
    SUPERSEDED = "superseded"
    AGENT_DOWN = "agent_down"


@dataclass(frozen=True)
class Receipt:
    """An intent's outcome as its NPC perceives it (§6.2): its record seq, the pid it carried (copied, never minted;
    null until G17) and its kind."""

    seq: int
    pid: str | None
    kind: ReceiptKind

    def __post_init__(self) -> None:
        seq = whole_number(self.seq, "a receipt's seq")
        if not 0 <= seq < SEQ_LIMIT:
            raise Refused(f"a receipt's seq must be in [0, 2**53), got {shown(seq)}", code=RefusalCode.OUT_OF_RANGE)
        if self.pid is not None and not _pid_shape(self.pid):
            raise Refused(
                f"a pid is ASCII of 1 to {MAX_PID_BYTES} bytes, got {shown(self.pid)}", code=RefusalCode.NOT_A_PID
            )
        object.__setattr__(self, "seq", seq)
        object.__setattr__(self, "kind", _choice(ReceiptKind, self.kind, "a receipt's kind"))


def _pid_shape(pid: object) -> bool:
    return type(pid) is str and pid.isascii() and pid.isprintable() and 0 < len(pid) <= MAX_PID_BYTES


@dataclass(frozen=True)
class Binding:
    """One Maxim sensor fed by one row over its sites, pooled by its receptor class (§3.2): one site is a single
    reading; more are pooled, the pooling being the class's, so a table never names one."""

    sensor: str
    row: str
    sites: Sequence[str]
    receptor: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "sensor", identity_key(self.sensor, "a binding's sensor"))
        object.__setattr__(self, "row", identity_key(self.row, "a binding's row"))
        object.__setattr__(self, "receptor", identity_key(self.receptor, "a binding's receptor"))
        if isinstance(self.sites, (str, bytes)) or not isinstance(self.sites, Sequence) or not self.sites:
            raise Refused(
                f"binding {self.sensor}: sites is a non-empty list, got {shown(self.sites)}", code=RefusalCode.BAD_SHAPE
            )
        if len(self.sites) > MAX_SITES:
            raise Refused(f"binding {self.sensor}: at most {MAX_SITES} sites", code=RefusalCode.OVER_BUDGET)
        sites = tuple(identity_key(s, f"binding {self.sensor}'s site") for s in self.sites)
        if len(set(sites)) != len(sites):
            raise Refused(f"binding {self.sensor} names a site twice", code=RefusalCode.DUPLICATE_KEY, field="sites")
        object.__setattr__(self, "sites", sites)


@dataclass(frozen=True)
class BindingTable:
    """An NPC's bindings, in binding order, which is `BoundFrame.value`'s order (§3.2). Two bindings never feed one
    sensor, which would give it two writers (§4.4)."""

    bindings: tuple[Binding, ...]

    def __post_init__(self) -> None:
        bindings = tuple(self.bindings)
        if len(bindings) > MAX_BINDINGS:
            raise Refused(f"a binding table holds at most {MAX_BINDINGS} bindings", code=RefusalCode.OVER_BUDGET)
        if not all(type(b) is Binding for b in bindings):
            raise TypeError("a binding table holds Bindings")
        sensors = [b.sensor for b in bindings]
        if len(set(sensors)) != len(sensors):
            raise Refused("two bindings feed one sensor", code=RefusalCode.DUPLICATE_KEY, field="sensor")
        object.__setattr__(self, "bindings", bindings)
        size = len(canonical(binding_table_document(self)).encode())  # the counts above bound this work
        if size > MAX_TABLE_BYTES:
            raise Refused(f"a binding table's document is at most {MAX_TABLE_BYTES} bytes, got {size}",
                          code=RefusalCode.OVER_BUDGET)  # fmt: skip


@dataclass(frozen=True, eq=False)  # an array field makes == ambiguous: a frame is compared by its document
class BoundFrame:
    """What one NPC perceives at one tick (§4.2): its bound values in binding order, its receipts since the last
    delivery (never coalesced), and the digests that tie both to what its worker loaded. v1 has no stimulus event
    kind, since no law produces one until sound lands, so ``events`` is empty and a frame holding one is refused."""

    registry_digest: str
    bindings_digest: str
    npc_key: str
    tick: int
    value: npt.NDArray[np.float64]
    receipts: tuple[Receipt, ...]
    events: tuple[object, ...] = ()
    schema_version: int = BOUND_FRAME_VERSION  # its document keys it by this name, as an intent record does

    def __post_init__(self) -> None:
        if self.schema_version != BOUND_FRAME_VERSION:
            raise Refused(
                f"a BoundFrame is version {BOUND_FRAME_VERSION}, got {shown(self.schema_version)}",
                code=RefusalCode.BAD_VERSION,
            )
        check_digest(self.registry_digest, "a BoundFrame's registry_digest")
        check_digest(self.bindings_digest, "a BoundFrame's bindings_digest")
        object.__setattr__(self, "npc_key", identity_key(self.npc_key, "a BoundFrame's npc_key"))
        tick = whole_number(self.tick, "a BoundFrame's tick")
        if not 0 <= tick < SEQ_LIMIT:
            message = f"a BoundFrame's tick must be in [0, 2**53), got {shown(tick)}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE)
        object.__setattr__(self, "tick", tick)
        object.__setattr__(self, "value", _values(self.value))
        if self.events != ():
            raise Refused(
                "a v1 BoundFrame carries no stimulus event (§4.2)", code=RefusalCode.UNKNOWN_KIND, field="events"
            )
        if not all(type(r) is Receipt for r in self.receipts):
            raise TypeError("a BoundFrame's receipts are Receipts")
        object.__setattr__(self, "receipts", tuple(self.receipts))


def _values(value: object) -> npt.NDArray[np.float64]:
    """A frame's values: a one-dimensional, finite float64 array that is deep frozen already, its memory an immutable
    ``bytes`` (`readonly.frozen`), never copied here (§4.2; §4.3: a non-finite value in the core is a world bug, and
    the decoder refuses one)."""
    if not isinstance(value, np.ndarray) or not _deep_frozen(value):
        raise TypeError("a BoundFrame's value is an array `readonly.frozen` made (§4.2)")
    arr = value
    if arr.dtype != np.float64 or arr.ndim != 1:
        raise Refused(
            f"a BoundFrame's value is one-dimensional float64, got {arr.dtype}, {arr.ndim}-D",
            code=RefusalCode.BAD_SHAPE,
        )
    if len(arr) > MAX_BINDINGS:  # one value per binding
        raise Refused(f"a BoundFrame holds at most {MAX_BINDINGS} values", code=RefusalCode.OVER_BUDGET)
    if not np.all(np.isfinite(arr)):
        raise Refused("a BoundFrame's values are finite", code=RefusalCode.NOT_FINITE, field="value")
    return arr


def _deep_frozen(arr: npt.NDArray[np.generic]) -> bool:
    """True if nothing can make ``arr`` writable: not writeable, and its memory, down its bases, an immutable bytes."""
    base: object = arr
    while isinstance(base, np.ndarray):
        if base.flags.writeable:
            return False
        base = base.base
    return isinstance(base, bytes)


def _choice[E: StrEnum](kind: type[E], value: object, what: str) -> E:
    if type(value) is not str and not isinstance(value, kind):
        raise Refused(f"{what} must be a string, got {shown(value)}", code=RefusalCode.BAD_SHAPE)
    try:
        return kind(value)
    except ValueError:
        raise Refused(f"{what}: no such kind {shown(value)}", code=RefusalCode.UNKNOWN_KIND) from None


# -- documents (`agent_channel.md` §4) --------------------------------------------------------------------------------


def _version(doc: Mapping[str, object], current: int, what: str) -> None:
    version = doc["schema_version"]
    if type(version) is not int or version != current:
        raise Refused(f"{what} is version {current}; got {shown(version)}", code=RefusalCode.BAD_VERSION)


def _list(value: object, what: str) -> Sequence[object]:
    if type(value) is not list:
        raise Refused(f"{what} must be a list, got {shown(value)}", code=RefusalCode.BAD_SHAPE)
    return value


def binding_table_document(table: BindingTable) -> dict[str, object]:
    """The table as its document: ``{version, bindings}``, each binding an object keyed by its field names and each
    site ``{id}``, as an archetype lists one; `schema.BINDING_TABLE` reads it."""
    rows = [
        {"sensor": b.sensor, "row": b.row, "sites": [{"id": s} for s in b.sites], "receptor": b.receptor}
        for b in table.bindings
    ]
    return {"version": BINDING_TABLE_VERSION, "bindings": rows}


def bindings_digest(table: BindingTable) -> str:
    """The table's digest, which ``load`` and every `BoundFrame` carry and the worker recomputes from its own table
    (§3.2, O270): its document's ``sha256/c14n-1:`` digest."""
    return digest(binding_table_document(table))


def hex_float(value: float) -> str:
    """A float64 as its IEEE-754 bits in 16 lowercase hex (`agent_channel.md` §4)."""
    return struct.pack(">d", value).hex()


def read_hex_float(raw: object, what: str) -> float:
    """A float64 from its 16 hex digits, refusing one whose bits encode NaN or an infinity (§4.3)."""
    if type(raw) is not str or _HEX64.fullmatch(raw) is None:
        raise Refused(f"{what} must be 16 lowercase hex digits, got {shown(raw)}", code=RefusalCode.BAD_SHAPE)
    value: float = struct.unpack(">d", bytes.fromhex(raw))[0]
    if not math.isfinite(value):
        raise Refused(f"{what} encodes a non-finite number", code=RefusalCode.NOT_FINITE)
    return value


def bound_frame_document(frame: BoundFrame) -> dict[str, object]:
    """The frame as its document, every field by name, its values in hex and its receipts as objects."""
    receipts = [{"seq": r.seq, "pid": r.pid, "kind": r.kind.value} for r in frame.receipts]
    return {
        "schema_version": frame.schema_version,
        "registry_digest": frame.registry_digest,
        "bindings_digest": frame.bindings_digest,
        "npc_key": frame.npc_key,
        "tick": frame.tick,
        "value": [hex_float(float(v)) for v in frame.value],
        "events": [],
        "receipts": receipts,
    }


_FRAME_KEYS = ("schema_version", "registry_digest", "bindings_digest", "npc_key", "tick", "value", "events", "receipts")


def read_bound_frame(raw: object) -> BoundFrame:
    """A `BoundFrame` from its document, or a Refused naming the first thing wrong with it."""
    doc = known_keys(raw, "a BoundFrame", required=_FRAME_KEYS)
    _version(doc, BOUND_FRAME_VERSION, "a BoundFrame")
    hexes = _list(doc["value"], "a BoundFrame's value")
    if len(hexes) > MAX_BINDINGS:  # counted before any is decoded (delta review, TB N3)
        raise Refused(f"a BoundFrame holds at most {MAX_BINDINGS} values", code=RefusalCode.OVER_BUDGET)
    values = frozen(np.array([read_hex_float(h, "a BoundFrame's value") for h in hexes], dtype=np.float64))
    if _list(doc["events"], "a BoundFrame's events"):
        raise Refused("a v1 BoundFrame carries no stimulus event (§4.2)", code=RefusalCode.UNKNOWN_KIND, field="events")
    receipts = []
    for entry in _list(doc["receipts"], "a BoundFrame's receipts"):
        r = known_keys(entry, "a receipt", required=("seq", "pid", "kind"))
        receipts.append(Receipt(r["seq"], r["pid"], r["kind"]))  # type: ignore[arg-type]
    return BoundFrame(
        registry_digest=doc["registry_digest"],  # type: ignore[arg-type]
        bindings_digest=doc["bindings_digest"],  # type: ignore[arg-type]
        npc_key=doc["npc_key"],  # type: ignore[arg-type]
        tick=doc["tick"],  # type: ignore[arg-type]
        value=values,
        receipts=tuple(receipts),
    )
