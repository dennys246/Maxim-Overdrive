"""A gate registry row (boundaries §5.2, §5.4; B-4): the type ``gate_rows.py`` and ``gate_rows_bodies.py`` fill."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Gate:
    kind: str
    tests: str  # the module that holds its rejection paths
    status: str  # "meets", "no input", "partial: <what is missing>", or "to-be: <the step that hardens it>"
