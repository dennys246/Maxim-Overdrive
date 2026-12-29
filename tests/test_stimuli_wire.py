"""The stimulus wire (`sem_stimuli.md` §3.2, §4.2, §6.2; agents part 1): receipts, binding tables and `BoundFrame`,
each refused on every path its reader has, a round trip, a property over the space of frames, and committed goldens
(CLAUDE.md: wire formats get a round trip plus golden fixtures)."""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.wire import (
    BOUND_FRAME_VERSION,
    MAX_BINDINGS,
    MAX_PID_BYTES,
    Binding,
    BindingTable,
    BoundFrame,
    Receipt,
    ReceiptKind,
    binding_table_document,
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
        "value": np.array([33.2, 37.0]),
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
        (("s", "tissue_temperature", ("p",) * (MAX_BINDINGS + 1), "thermo_skin"), RefusalCode.OUT_OF_RANGE),
        (("s", "tissue_temperature", ("palm", "a:b"), "thermo_skin"), RefusalCode.BAD_IDENTITY_KEY),
    ],
)
def test_a_binding_refuses_what_its_fields_refuse(args, code):
    _refused(code, Binding, *args)


def test_a_binding_table_refuses_two_bindings_of_one_sensor_and_too_many_bindings():
    one = Binding("skin_palm", "tissue_temperature", ("palm",), "thermo_skin")
    _refused(RefusalCode.DUPLICATE_KEY, BindingTable, (one, one))
    many = tuple(Binding(f"s{i}", "core_temperature", ("body",), "thermo_core") for i in range(MAX_BINDINGS + 1))
    _refused(RefusalCode.OUT_OF_RANGE, BindingTable, many)
    with pytest.raises(TypeError):
        BindingTable(({"sensor": "s"},))  # type: ignore[arg-type]


def test_a_binding_tables_document_lists_its_bindings_in_order():
    table = BindingTable((Binding("a", "core_temperature", ("body",), "thermo_core"),))
    assert binding_table_document(table) == {
        "version": 1,
        "bindings": [{"sensor": "a", "row": "core_temperature", "sites": [{"id": "body"}], "receptor": "thermo_core"}],
    }


# -- BoundFrame -------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        ({"schema_version": BOUND_FRAME_VERSION + 1}, RefusalCode.BAD_VERSION),
        ({"registry_digest": "ab" * 32}, RefusalCode.BAD_SHAPE),
        ({"bindings_digest": b"x"}, RefusalCode.BAD_SHAPE),
        ({"npc_key": "a:b"}, RefusalCode.BAD_IDENTITY_KEY),
        ({"tick": -1}, RefusalCode.OUT_OF_RANGE),
        ({"tick": 2**53}, RefusalCode.OUT_OF_RANGE),
        ({"tick": 1.0}, RefusalCode.NOT_INT),
        ({"value": np.array([1, 2])}, RefusalCode.BAD_SHAPE),
        ({"value": np.zeros((1, 2))}, RefusalCode.BAD_SHAPE),
        ({"value": np.zeros(MAX_BINDINGS + 1)}, RefusalCode.OUT_OF_RANGE),
        ({"value": np.array([1.0, math.nan])}, RefusalCode.NOT_FINITE),
        ({"value": np.array([math.inf])}, RefusalCode.NOT_FINITE),
        ({"events": ({"kind": "sound"},)}, RefusalCode.UNKNOWN_KIND),
    ],
)
def test_a_bound_frame_refuses_what_its_fields_refuse(edit, code):
    _refused(code, _frame, **edit)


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
        ({"version": BOUND_FRAME_VERSION + 1}, RefusalCode.BAD_VERSION),  # the plant: bump the version
        ({"version": 0}, RefusalCode.BAD_VERSION),
        ({"version": True}, RefusalCode.BAD_VERSION),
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
    frame = _frame(value=np.array(values, dtype=np.float64), receipts=tuple(receipts), tick=tick)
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
    return _frame(value=np.array([33.2, -0.0, 37.01]), receipts=receipts)


def test_the_committed_bound_frame_golden_reads_and_is_what_v1_writes():
    golden = json.loads((GOLDENS / "bound_frame.json").read_text())
    assert _same(read_bound_frame(golden), _golden_frame())
    assert bound_frame_document(_golden_frame()) == golden


def _same(a: BoundFrame, b: BoundFrame) -> bool:  # a frame has no ==: compare its values' bits and every other field
    rest = ("registry_digest", "bindings_digest", "npc_key", "tick", "receipts", "events", "schema_version")
    return a.value.tobytes() == b.value.tobytes() and all(getattr(a, f) == getattr(b, f) for f in rest)
