"""The gate registry's rows for step 5b's bodies (bodies.md; O176, O221): their data files, the vocabulary v1 lines and
acts a log carries, and v1's migration. ``gate_rows.py`` merges them into its table; ``lint_gates.py`` checks both.
"""

from __future__ import annotations

from gate_row import Gate

_V = "validation"
_ACT = "tests/test_act_validation.py"
_LOG = "tests/test_intent_log.py"
_ITEMS = "tests/test_item_types.py"
_BODY = "tests/test_body_spec.py"
_NEEDS = "tests/test_needs.py"
_NEED_LAWS = "tests/test_need_laws.py"

BODY_GATE_MODULES = (
    "src/simcore/core/item_types.py",
    "src/simcore/core/body/spec.py",
    "src/simcore/core/body/need_files.py",
    "src/simcore/core/acts.py",
    "src/simcore/core/lines.py",
    "src/simcore/host/intent_log_v1.py",
)

BODY_GATES: dict[str, Gate] = {
    # 5b (bodies.md §5.1, O176): item types and the append-only index that numbers them
    "src/simcore/adapters/loaders.py::load_item_types": Gate(_V, _ITEMS, "meets"),
    # the cross-field rules a format can't state, over a document ITEM_TYPE or ITEM_TYPE_INDEX read
    **{f"src/simcore/core/item_types.py::{n}": Gate(_V, _ITEMS, "meets") for n in ("ItemTypes.build", "type_numbers")},
    # builders from a document their Format has already read: the Format is the gate (Trust S1, as RigProfile's)
    **{
        f"src/simcore/core/item_types.py::{n}": Gate(_V, _ITEMS, "no input")
        for n in ("ItemType", "ItemType.from_document", "ItemTypes", "Consumable")
    },
    # 5b (bodies.md §3, §4, §8.2): the archetype, the body instance, and need and coupling files
    "src/simcore/adapters/loaders.py::load_archetype": Gate(_V, _BODY, "meets"),
    "src/simcore/adapters/loaders.py::load_need_file": Gate(_V, _NEEDS, "meets"),
    "src/simcore/adapters/loaders.py::load_coupling_file": Gate(_V, _NEEDS, "meets"),
    # 5b PR (3b) (bodies.md §8.2, O277 C4): the tissue reservoir, each refusal
    "src/simcore/adapters/loaders.py::load_tissue": Gate(_V, _BODY, "meets"),
    # the shipped needs, a file for each and no other, each judged at the world's tick
    "src/simcore/adapters/loaders.py::read_need_documents": Gate(_V, "tests/test_warmth.py", "meets"),
    "src/simcore/core/inputs.py::needs": Gate(_V, "tests/test_warmth.py", "meets"),
    # a join carries the instance inline from a log others hold: it reads its own document (Trust S1)
    "src/simcore/core/body/spec.py::BodyInstance.read": Gate(_V, _BODY, "meets"),
    # builders from a document their Format has already read: the Format is the gate, and the cross-field rules a
    # format can't state are each tested by its refusal (Trust S1)
    **{
        f"src/simcore/core/body/spec.py::{n}": Gate(_V, _BODY, "no input")
        for n in ("Archetype", "Archetype.from_document", "BodyInstance", "Pose", "Posture", "SkinPoint", "Thermal")
    },
    **{
        f"src/simcore/core/body/need_files.py::{n}": Gate(_V, _NEEDS, "no input")
        for n in (
            "NeedFile",
            "NeedFile.from_document",
            "CouplingFile",
            "CouplingFile.from_document",
            "Range",
            "Store",
            "Effector",
            "Exchange",
            "Band",
            "need_document",  # a read file as plain data for the header's digest: it reads nothing new (5b PR 3)
            "coupling_document",
        )
    },
    # 5b PR (3a) (bodies.md §8.2, O261, O263): registration refuses a need or coupling its file and module disagree on,
    # and a linear store's rate; a join's starting values refuse an override or an archetype with no initial value
    # (PR 3a's review, Trust SF-3).
    "src/simcore/core/body/needs/registry.py::NeedRegistry": Gate(_V, _NEED_LAWS, "meets"),
    # 5b PR (3b) Trust S1: a need module's constants and exchanges, refused at registration, never at a tick
    "src/simcore/core/body/needs/module.py::require_constants": Gate(_V, "tests/test_warmth.py", "meets"),
    "src/simcore/core/body/needs/warmth.py::Warmth.check": Gate(_V, "tests/test_warmth.py", "meets"),
    "src/simcore/core/body/needs/initial.py::initial_values": Gate(_V, _NEED_LAWS, "meets"),
    # 5b PR (3b) delta 1 (Trust N-B): the world's build refuses exchange initials no steady skin balances (S2) and a
    # need slower than its plant is stable at (P-2), each with its code, before any tick
    "src/simcore/core/simulation.py::Simulation.from_documents": Gate(_V, "tests/test_warmth.py", "meets"),
    "src/simcore/core/body/needs/run.py::laws": Gate(_V, "tests/test_warmth.py", "meets"),
    # vocabulary v1 (5b, O221): the lifecycle lines and the body acts, each refused at its own constructor
    "src/simcore/core/lines.py::read_line": Gate(_V, _LOG, "meets"),
    **{
        f"src/simcore/core/lines.py::{n}": Gate(_V, _LOG, "meets")
        for n in ("Join", "Leave", "AgentReady", "AgentFailed")
    },
    **{
        f"src/simcore/core/lines.py::{n}": Gate(_V, _LOG, "no input")
        for n in (
            "Join.document",
            "AgentReady.document",
            "AgentReady.reason_number",
            "AgentFailed.document",
            "AgentFailed.reason_number",
        )
    },
    **{
        f"src/simcore/core/acts.py::{n}": Gate(_V, _ACT, "meets")
        for n in (
            "whole",
            "whole_vector",
            "point3",
            "Move",
            "MoveTo",
            "Kindle",
            "Kindle.check",
            "Douse",
            "Grab",
            "Drop",
            "Posture",
            "Gaze",
            "Gaze.check",
            "Regulate",
        )
    },
    "src/simcore/core/acts.py::canonical_dir": Gate(_V, _ACT, "no input"),  # called on whole numbers already read
    "src/simcore/host/intent_log_v1.py::from_v1": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log_v1.py::to_v1": Gate(_V, _LOG, "no input"),
}
