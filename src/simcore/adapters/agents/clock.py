"""The host's one wall clock for the agent line (npcs_and_sem.md §1; inference_placement.md §6.4): the named host-only
timeout module the agent step path's sealed set leaves out. The worker's per-park ceiling (agent_channel.md §11) and
the gateway's ceilings, delays and cooldowns read the clock they are handed, never ``time`` themselves, so a test
hands them a scripted one and waits for each reply before advancing it.

Nothing it reads reaches the world or an agent: ``tests/test_determinism.py::NOT_SIMULATION`` exempts this module
alone, and no other module of this package may import it (pyproject.toml, ``agents-step-path-has-no-clock``).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


class HostClock(Protocol):
    """A monotonic wall clock in seconds, injected wherever the host times a worker or a model call."""

    def monotonic_s(self) -> float: ...


@dataclass(frozen=True)
class WallClock:
    """A ``HostClock`` over a function that reads seconds: ``time.monotonic`` in play, a script in a test."""

    read: Callable[[], float]

    def monotonic_s(self) -> float:
        return self.read()


HOST_CLOCK = WallClock(time.monotonic)  # the real one: a host hands it in once, where it builds its lane
