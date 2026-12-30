"""When an agent's intent applies (`docs/design/npcs_and_sem.md` §9's rule; `sem_stimuli.md` §4.1 owns its minimum).

``apply_tick = ceil((observed_tick * tick_us + L_us) / tick_us)``, in integers, where ``L_us`` is the intent's modelled
latency in world microseconds. Every agent intent has ``L_us >= 1``, so it applies at least one tick after the frame
its decision used (``apply_tick > observed_tick``): step 6's physics may then run beside step 5's agents, since
nothing an agent decides at tick T can land before T's physics has run (§4.1, the overlap). An ``L_us`` of 0 would
apply at the observed tick itself, a stamp exactly on its boundary, and is refused. A tick, observed or applied,
is below 2**53, like every tick the log holds (`boundaries.md` §9.1), so an ``L_us`` that would carry it there is
refused too.
"""

from __future__ import annotations

from simcore.core.checks import shown, whole_number
from simcore.core.lines import TICKS
from simcore.core.refusals import RefusalCode, Refused

__all__ = ["apply_tick"]


def apply_tick(*, observed_tick: int, latency_us: int, tick_us: int) -> int:
    """The tick at which an agent's intent applies, or a Refused for a latency below 1 µs (§4.1)."""
    observed = whole_number(observed_tick, "an intent's observed_tick")
    latency = whole_number(latency_us, "an agent intent's L_us")
    if type(tick_us) is not int or tick_us <= 0:  # the world's, never the agent's: a caller's error
        raise TypeError(f"a world's tick is a positive whole number of microseconds, got {shown(tick_us)}")
    if not 0 <= observed < TICKS:
        message = f"an intent's observed_tick is in [0, 2**53), got {shown(observed)}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE)
    if latency < 1:
        message = (
            f"an agent intent's L_us is at least 1, so it applies after the tick it observed; got {shown(latency)}"
        )
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="L_us")
    applies = -(-(observed * tick_us + latency) // tick_us)
    if applies >= TICKS:
        message = f"an agent intent's L_us {shown(latency)} would apply it at or past tick 2**53"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="L_us")
    return applies
