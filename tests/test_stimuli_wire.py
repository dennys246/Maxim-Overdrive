"""The stimulus wire (`sem_stimuli.md` §3.2, §4.2, §6.2; agents part 1): receipts, binding tables and `BoundFrame`,
each refused on every path its reader has, a round trip, a property over the space of frames, and committed goldens
(AGENTS.md: wire formats get a round trip plus golden fixtures)."""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from simcore.core.checks import MAX_PID_BYTES
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.wire import (
    BOUND_FRAME_VERSION,
    MAX_BINDINGS,
    MAX_SITES,
    Binding,
    BindingTable,
    BoundFrame,
    Receipt,
    ReceiptKind,
    binding_table_document,
    bindings_digest,
    bound_frame_document,
    hex_float,
    read_bound_frame,
    read_hex_float,
)

ROOT = Path(__file__).resolve().parents[1]
GOLDENS = ROOT / "tests" / "fixtures" / "formats" / "v1"
D1 = "sha256/c14n-1:" + "ab" * 32
D2 = "sha256/c14n-1:" + "cd" * 32


def _frame(**edit: object) -> BoundFrame:
    fields: dict[str, object] = {
        "registry_digest": D1,
        "bindings_digest": D2,
        "npc_key": "vera",
        "tick": 12,
        "value": frozen(np.array([33.2, 37.0])),
        "receipts": (Receipt(4, None, ReceiptKind.ACCEPTED),),
    }
    return BoundFrame(**(fields | edit))  # type: ignore[arg-type]


def _refused(code: RefusalCode, call: object, *args: object, **kwargs: object) -> Refused:
    with pytest.raises(Refused) as caught:
        call(*args, **kwargs)  # type: ignore[operator]
    assert caught.value.code is code, caught.value
    return caught.value


# -- receipts ---------------------------------------------------------------------------------------------------------


def test_the_receipt_kinds_are_the_contracts_in_order():
    # sem_stimuli.md §6.2's marker lists the vocabulary; the enum is its one copy in code
    marker = (ROOT / "docs" / "design" / "sem_stimuli.md").read_text().split("<!-- contract: receipt.kinds: ")[1]
    assert [k.value for k in ReceiptKind] == marker.split(" |")[0].split()


@pytest.mark.parametrize(
    ("seq", "pid", "kind", "code"),
    [
        (True, None, "accepted", RefusalCode.NOT_INT),
        (1.0, None, "accepted", RefusalCode.NOT_INT),
        (-1, None, "accepted", RefusalCode.OUT_OF_RANGE),
        (2**53, None, "accepted", RefusalCode.OUT_OF_RANGE),
        (1, "", "accepted", RefusalCode.NOT_A_PID),
        (1, "x" * (MAX_PID_BYTES + 1), "accepted", RefusalCode.NOT_A_PID),
        (1, "vera:1:é", "accepted", RefusalCode.NOT_A_PID),
        (1, "vera:1:\n", "accepted", RefusalCode.NOT_A_PID),
        (1, 7, "accepted", RefusalCode.NOT_A_PID),
        (1, None, "applied", RefusalCode.UNKNOWN_KIND),
        (1, None, 3, RefusalCode.BAD_SHAPE),
    ],
)
def test_a_receipt_refuses_what_its_fields_refuse(seq, pid, kind, code):
    _refused(code, Receipt, seq, pid, kind)


def test_a_receipt_takes_a_pid_at_its_limit_and_a_kind_by_its_name():
    r = Receipt(2**53 - 1, "x" * MAX_PID_BYTES, "item_spent")  # type: ignore[arg-type]
    assert (r.seq, r.kind) == (2**53 - 1, ReceiptKind.ITEM_SPENT)


# -- bindings ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("a:b", "tissue_temperature", ("palm",), "thermo_skin"), RefusalCode.BAD_IDENTITY_KEY),
        (("s", "", ("palm",), "thermo_skin"), RefusalCode.BAD_IDENTITY_KEY),
        (("s", "tissue_temperature", ("palm",), " r"), RefusalCode.BAD_IDENTITY_KEY),
        (("s", "tissue_temperature", (), "thermo_skin"), RefusalCode.BAD_SHAPE),
        (("s", "tissue_temperature", "palm", "thermo_skin"), RefusalCode.BAD_SHAPE),
        (("s", "tissue_temperature", ("palm", "palm"), "thermo_skin"), RefusalCode.DUPLICATE_KEY),
        (
            ("s", "tissue_temperature", tuple(f"p{i}" for i in range(MAX_SITES + 1)), "thermo_skin"),
            RefusalCode.OVER_BUDGET,
        ),
        (("s", "tissue_temperature", ("palm", "a:b"), "thermo_skin"), RefusalCode.BAD_IDENTITY_KEY),
    ],
)
def test_a_binding_refuses_what_its_fields_refuse(args, code):
    _refused(code, Binding, *args)


def test_a_binding_table_refuses_two_bindings_of_one_sensor_and_too_many_bindings():
    one = Binding("skin_palm", "tissue_temperature", ("palm",), "thermo_skin")
    _refused(RefusalCode.DUPLICATE_KEY, BindingTable, (one, one))
    many = tuple(Binding(f"s{i}", "core_temperature", ("body",), "thermo_core") for i in range(MAX_BINDINGS + 1))
    _refused(RefusalCode.OVER_BUDGET, BindingTable, many)
    with pytest.raises(TypeError):
        BindingTable(({"sensor": "s"},))  # type: ignore[arg-type]


def test_a_binding_tables_document_lists_its_bindings_in_order():
    table = BindingTable((Binding("a", "core_temperature", ("body",), "thermo_core"),))
    assert binding_table_document(table) == {
        "version": 1,
        "bindings": [{"sensor": "a", "row": "core_temperature", "sites": [{"id": "body"}], "receptor": "thermo_core"}],
    }


def test_a_tables_digest_is_its_documents_and_one_a_frame_accepts():
    """O270 (owner, review round 1): the worker recomputes ``bindings_digest`` from the surface it imports, and a
    frame carrying it reads back."""
    from simcore.core.digest import digest  # noqa: PLC0415 - the digest's one owner

    table = BindingTable((Binding("a", "core_temperature", ("body",), "thermo_core"),))
    assert bindings_digest(table) == digest(binding_table_document(table))
    assert _frame(bindings_digest=bindings_digest(table)).bindings_digest == bindings_digest(table)


# -- BoundFrame -------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        ({"schema_version": BOUND_FRAME_VERSION + 1}, RefusalCode.BAD_VERSION),
        ({"registry_digest": "ab" * 32}, RefusalCode.BAD_SHAPE),
        ({"registry_digest": "md5/c14n-1:" + "ab" * 32}, RefusalCode.BAD_VERSION),  # a scheme core.digest doesn't know
        ({"bindings_digest": "sha256/raw-1:" + "ab" * 32}, RefusalCode.BAD_VERSION),
        ({"bindings_digest": b"x"}, RefusalCode.BAD_SHAPE),
        ({"npc_key": "a:b"}, RefusalCode.BAD_IDENTITY_KEY),
        ({"tick": -1}, RefusalCode.OUT_OF_RANGE),
        ({"tick": 2**53}, RefusalCode.OUT_OF_RANGE),
        ({"tick": 1.0}, RefusalCode.NOT_INT),
        ({"value": frozen(np.array([1, 2]))}, RefusalCode.BAD_SHAPE),
        ({"value": frozen(np.zeros((1, 2)))}, RefusalCode.BAD_SHAPE),
        ({"value": frozen(np.zeros(MAX_BINDINGS + 1))}, RefusalCode.OVER_BUDGET),
        ({"value": frozen(np.array([1.0, math.nan]))}, RefusalCode.NOT_FINITE),
        ({"value": frozen(np.array([math.inf]))}, RefusalCode.NOT_FINITE),
        ({"events": ({"kind": "sound"},)}, RefusalCode.UNKNOWN_KIND),
    ],
)
def test_a_bound_frame_refuses_what_its_fields_refuse(edit, code):
    _refused(code, _frame, **edit)


@pytest.mark.parametrize(
    "value",
    [
        np.array([1.0]),  # writable
        np.frombuffer(bytearray(8), dtype=np.float64),  # read-only flag, but its memory is mutable
        [1.0],  # not an array
    ],
    ids=["writable", "mutable-memory", "a-list"],
)
def test_a_bound_frame_refuses_values_not_deep_frozen_rather_than_copying_them(value):
    """§4.2 (review round 1, EX-4): a frame refuses an array anything could write, never copying it. Plant: accept
    any array (red)."""
    if isinstance(value, np.ndarray) and value.flags.writeable and value.base is not None:
        value.flags.writeable = False
    with pytest.raises(TypeError, match=r"readonly\.frozen"):
        _frame(value=value)


def test_only_the_stimulus_core_builds_a_bound_frame():
    """§4.2's constructor-site scan (review round 1, EX-4): outside `simcore.core.stimuli`, no shipped module calls
    `BoundFrame(`, so the adapters only read one. Plant: build one in `adapters/agents/streams.py` (red)."""
    import ast  # noqa: PLC0415 - this scan's tool

    root = Path(__file__).resolve().parents[1]
    stimuli = root / "src" / "simcore" / "core" / "stimuli"
    paths = [p for d in ("src", "scripts") for p in sorted((root / d).rglob("*.py")) if stimuli not in p.parents]
    builders = [p.relative_to(root).as_posix() for p in paths if _builds_a_bound_frame(ast.parse(p.read_text()))]
    assert builders == []


def _builds_a_bound_frame(tree: object) -> bool:
    """A call of ``BoundFrame``, an alias of it at all, or a module that imports it and calls ``replace`` by any
    name an import gives it (delta review, D-EX-2; delta 2, D2-EX-1). Plants: ``BoundFrame as X``; ``replace as r;
    r(frame, ...)``; ``replace(frame, ...)`` (red)."""
    import ast  # noqa: PLC0415 - this scan's tool

    nodes = list(ast.walk(tree))  # type: ignore[arg-type]
    names = {"BoundFrame"}
    for n in nodes:
        if isinstance(n, ast.alias) and n.name == "BoundFrame" and n.asname:
            return True  # an alias hides the constructor from a reader, so none is allowed
    replaces = {"replace"} | {n.asname for n in nodes if isinstance(n, ast.alias) and n.name == "replace" and n.asname}
    called = {getattr(n.func, "id", getattr(n.func, "attr", None)) for n in nodes if isinstance(n, ast.Call)}
    imports = any(isinstance(n, ast.alias) and n.name == "BoundFrame" for n in nodes)
    return bool(called & names) or (imports and bool(called & replaces))


def test_a_bound_frames_receipts_are_receipts_and_its_values_cannot_be_written():
    with pytest.raises(TypeError):
        _frame(receipts=((4, None, "accepted"),))
    frame = _frame()
    with pytest.raises(ValueError, match="read-only"):
        frame.value[0] = 0.0
    with pytest.raises(ValueError, match="WRITEABLE"):
        frame.value.flags.writeable = True


def test_a_float_crosses_as_its_bits_in_hex_and_a_non_finite_one_is_refused():
    assert hex_float(1.0) == "3ff0000000000000"
    assert read_hex_float("3ff0000000000000", "v") == 1.0
    assert read_hex_float(hex_float(-0.0), "v") == 0.0
    assert math.copysign(1, read_hex_float(hex_float(-0.0), "v")) < 0
    for bits in (struct.pack(">d", math.inf), struct.pack(">d", -math.inf), struct.pack(">d", math.nan)):
        _refused(RefusalCode.NOT_FINITE, read_hex_float, bits.hex(), "v")
    for raw in ("3FF0000000000000", "3ff000000000000", "3ff00000000000000", 1.0, None):
        _refused(RefusalCode.BAD_SHAPE, read_hex_float, raw, "v")


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        ({"schema_version": BOUND_FRAME_VERSION + 1}, RefusalCode.BAD_VERSION),  # the plant: bump the version
        ({"schema_version": 0}, RefusalCode.BAD_VERSION),
        ({"schema_version": True}, RefusalCode.BAD_VERSION),
        ({"extra": 1}, RefusalCode.UNKNOWN_FIELD),
        ({"value": "00"}, RefusalCode.BAD_SHAPE),
        ({"value": [1.0]}, RefusalCode.BAD_SHAPE),
        ({"events": [{}]}, RefusalCode.UNKNOWN_KIND),
        ({"events": {}}, RefusalCode.BAD_SHAPE),
        ({"receipts": {}}, RefusalCode.BAD_SHAPE),
        ({"receipts": [{"seq": 1, "pid": None}]}, RefusalCode.MISSING_FIELD),
        ({"receipts": [{"seq": 1, "pid": None, "kind": "applied"}]}, RefusalCode.UNKNOWN_KIND),
        ({"tick": "12"}, RefusalCode.NOT_INT),
    ],
)
def test_a_bound_frames_document_is_refused_on_every_path(edit, code):
    _refused(code, read_bound_frame, bound_frame_document(_frame()) | edit)


def test_a_frames_document_holding_more_values_than_bindings_is_refused_not_cut():
    """Review round 1, TB-1 and WI-4: the reader counts one value past the limit before reading any, so an over-long
    list is refused, never read cut to the limit. Plant: slice to ``[:MAX_BINDINGS]`` (red)."""
    doc = bound_frame_document(_frame()) | {"value": ["0" * 16] * (MAX_BINDINGS + 44)}
    _refused(RefusalCode.OVER_BUDGET, read_bound_frame, doc)
    # Delta review, TB N3: counted before any is decoded, so a bad value past the limit is still over budget. Plant:
    # decode before counting (red: bad_shape).
    doc = bound_frame_document(_frame()) | {"value": ["0" * 16] * MAX_BINDINGS + ["not hex"]}
    _refused(RefusalCode.OVER_BUDGET, read_bound_frame, doc)


def test_a_frame_echoes_a_huge_integer_bounded():
    """Review round 1, TB-3: a refusal echoes its value through `shown`, so even an integer past Python's digit limit
    for text gives a bounded message, never one that raises building itself."""
    caught = _refused(RefusalCode.OUT_OF_RANGE, _frame, tick=10**5000)
    assert len(str(caught)) < 300
    caught = _refused(RefusalCode.OUT_OF_RANGE, Receipt, 10**5000, None, "accepted")
    assert len(str(caught)) < 300


def test_a_document_missing_a_field_or_not_a_mapping_is_refused():
    doc = bound_frame_document(_frame())
    del doc["receipts"]
    _refused(RefusalCode.MISSING_FIELD, read_bound_frame, doc)
    _refused(RefusalCode.BAD_SHAPE, read_bound_frame, [])


_finite = st.floats(allow_nan=False, allow_infinity=False)
_receipts = st.builds(
    Receipt,
    st.integers(0, 2**53 - 1),
    st.one_of(st.none(), st.text(st.characters(min_codepoint=0x20, max_codepoint=0x7E), min_size=1, max_size=128)),
    st.sampled_from(ReceiptKind),
)


@given(
    values=st.lists(_finite, max_size=MAX_BINDINGS),
    receipts=st.lists(_receipts, max_size=16),
    tick=st.integers(0, 2**53 - 1),
)
def test_every_frame_survives_its_document_and_json_bit_for_bit(values, receipts, tick):
    frame = _frame(value=frozen(np.array(values, dtype=np.float64)), receipts=tuple(receipts), tick=tick)
    back = read_bound_frame(json.loads(json.dumps(bound_frame_document(frame))))
    assert back.value.tobytes() == frame.value.tobytes()  # bits, so -0.0 and the last ulp survive
    assert (back.receipts, back.tick, back.npc_key, back.registry_digest) == (
        frame.receipts,
        frame.tick,
        frame.npc_key,
        frame.registry_digest,
    )


def _golden_frame() -> BoundFrame:
    receipts = (Receipt(7, None, ReceiptKind.ACCEPTED), Receipt(8, "vera:life1:3", ReceiptKind.EMPTY_HANDED))
    return _frame(value=frozen(np.array([33.2, -0.0, 37.01])), receipts=receipts)


def test_the_committed_bound_frame_golden_reads_and_is_what_v1_writes():
    golden = json.loads((GOLDENS / "bound_frame.json").read_text())
    assert _same(read_bound_frame(golden), _golden_frame())
    assert bound_frame_document(_golden_frame()) == golden


def _same(a: BoundFrame, b: BoundFrame) -> bool:  # a frame has no ==: compare its values' bits and every other field
    rest = ("registry_digest", "bindings_digest", "npc_key", "tick", "receipts", "events", "schema_version")
    return a.value.tobytes() == b.value.tobytes() and all(getattr(a, f) == getattr(b, f) for f in rest)
