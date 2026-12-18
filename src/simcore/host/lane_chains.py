"""The intent log's lane chains (`docs/design/sim_core.md` §14, its one owner; lanes `sem_stimuli.md` §5).

Each row lane the header lists has a chain over the segment: 32 zero bytes at its start, then SHA-256 of the last chain
and the lane's `TickReport` digest, advanced on published ticks only (an unpublished tick has no report). A published
line's ``lanes`` is SHA-256 over every chain in header order (by name). ``lane_chains`` lists each lane's chain by name
on the segment's first published line and on the first published line ``INTERVAL`` or more ticks after the last that
carried them; both are null on every other line, and on every line when the header lists no lane.

`Chains` is the rule the writer, the reader and replay share, so a writer can't log chains its reader refuses: the
writer and replay advance it with digests (`advance`), and the reader holds each line's values to where they may be
(`placed`).
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass

from simcore.core.refusals import RefusalCode, Refused

__all__ = ["INTERVAL", "NO_LANES", "Chains", "LaneLine"]

INTERVAL = 100  # ticks between per-lane checkpoints: O191 item 2
_START = bytes(32)


@dataclass(frozen=True)
class LaneLine:
    """A tick line's lane members: the combined hash, and each lane's chain by name where the line carries them."""

    lanes: bytes | None = None
    lane_chains: tuple[tuple[str, bytes], ...] | None = None


NO_LANES = LaneLine()  # an unpublished line's, or any line's when the header lists no lane


def _chain(last: bytes, digest: bytes) -> bytes:
    return hashlib.sha256(last + digest).digest()


def _combined(chains: Sequence[bytes]) -> bytes:
    return hashlib.sha256(b"".join(chains)).digest()


class Chains:
    """One segment's lane chains, over the lanes its header lists, in that order."""

    def __init__(self, names: Sequence[str]) -> None:
        self.names = tuple(names)
        self._chains = dict.fromkeys(self.names, _START)
        self._last: int | None = None  # the last tick whose line carried lane_chains

    def _due(self, tick: int) -> bool:
        return self._last is None or tick - self._last >= INTERVAL

    def advance(self, tick: int, digests: Sequence[tuple[str, bytes]]) -> LaneLine:
        """The lane members of published tick ``tick``, whose report gave ``digests`` (name, digest) in name order."""
        if not self.names:
            return NO_LANES
        if tuple(name for name, _ in digests) != self.names:
            # The writer and replay build Chains from the simulation whose reports they pass: a mismatch is their bug.
            raise RuntimeError(f"tick {tick} digested lanes {[n for n, _ in digests]}; the header lists {self.names}")
        for name, digest in digests:
            self._chains[name] = _chain(self._chains[name], digest)
        return self._line(tick)

    def _line(self, tick: int) -> LaneLine:
        joint = _combined([self._chains[n] for n in self.names])
        if not self._due(tick):
            return LaneLine(joint)
        self._last = tick
        return LaneLine(joint, tuple((n, self._chains[n]) for n in self.names))

    def placed(self, tick: int, status: str, line: LaneLine) -> None:
        """Refuse ``line``'s lane members (``bad_shape``) unless they are where the rule puts them: null off a published
        line or with no lane, a combined hash on every published line, and per-lane chains naming exactly the header's
        lanes, on the lines due them only, whose combined hash is the line's ``lanes``."""
        if status != "published" or not self.names:
            if line != NO_LANES:
                raise Refused(f"a {status} tick line with these lanes carries none", code=RefusalCode.BAD_SHAPE)
            return
        if line.lanes is None:
            raise Refused("a published tick line carries its lanes", code=RefusalCode.BAD_SHAPE, field="lanes")
        due = self._due(tick)
        if (line.lane_chains is not None) != due:
            message = "lane_chains ride a segment's first published line and one 100 or more ticks after the last"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="lane_chains")
        if line.lane_chains is None:
            return
        if tuple(name for name, _ in line.lane_chains) != self.names:
            message = "lane_chains name exactly the header's lanes"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="lane_chains")
        if _combined([value for _, value in line.lane_chains]) != line.lanes:
            raise Refused("lane_chains don't combine to the line's lanes", code=RefusalCode.BAD_SHAPE, field="lanes")
        self._last = tick
