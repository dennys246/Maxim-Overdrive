"""Step 0 of the person re-identification probe: can Maxim's real sensor encoder be driven at all?

Protocol: docs/design/research/person_reid_probe/protocol.md §3 (frozen at c9b3070). Run with the probe's own Maxim
venv (a local clone at 0dd412e4), never Overdrive's:

    <maxim-clone>/.venv/bin/python -I spikes/person_reid_probe/step0.py

It checks, and prints one line per check:
1. ``encode_sensors`` accepts the ``"person"`` modality on a fresh ``EntorhinalCortex`` with no runtime;
2. the same person's frames pattern-complete and a clearly different person separates;
3. nothing in the path opens a socket (sockets are replaced by one that raises);
4. nothing is written to disk (HOME and the working directory are a fresh temporary directory);
5. two identical runs give the same partition (node ids are uuid4, so partitions are compared).
"""

from __future__ import annotations

import importlib
import os
import socket
import sys
import tempfile
from pathlib import Path


class _NoNetwork(socket.socket):
    def __init__(self, *args: object, **kwargs: object) -> None:
        raise RuntimeError("step0: a socket was opened")


def _files_under(root: Path) -> set[Path]:
    return {p for p in root.rglob("*") if p.is_file()}


def _run_once() -> list[str | None]:
    # Imported here, after main() has replaced sockets, so import-time network access is caught too.
    ec_mod = importlib.import_module("maxim.similarity.ec")
    enc_mod = importlib.import_module("maxim.similarity.encoder")
    ec = ec_mod.EntorhinalCortex(
        ec_mod.ECConfig(frozen_centroid_modalities=frozenset({"person"}), persistence_path=None)
    )
    encoder = enc_mod.SensorEncoder(
        ec=ec,
        config=enc_mod.SensorEncoderConfig(pattern_threshold=0.95, min_delta=0.0, gain_modalities=frozenset()),
    )
    ranges = {"height": (0.0, 1.0), "shoulder": (0.0, 1.0), "pitch": (0.0, 1.0)}
    person_a = {"height": 0.30, "shoulder": 0.40, "pitch": 0.20}
    person_a_again = {"height": 0.31, "shoulder": 0.40, "pitch": 0.21}
    person_b = {"height": 0.80, "shoulder": 0.70, "pitch": 0.90}
    frames = [person_a, person_a_again, person_b, person_a]
    return [encoder.encode_sensors(agent_id="observer", sensors=f, modality="person", ranges=ranges) for f in frames]


def _partition(ids: list[str | None]) -> list[int]:
    seen: dict[str | None, int] = {}
    return [seen.setdefault(i, len(seen)) for i in ids]


def main() -> int:
    work = Path(tempfile.mkdtemp(prefix="reid_step0_"))
    os.environ["HOME"] = str(work)
    os.chdir(work)
    socket.socket = _NoNetwork  # type: ignore[misc]
    before = _files_under(work)
    first = _run_once()
    second = _run_once()
    written = _files_under(work) - before
    print(f"1 person modality accepted: {all(i is not None for i in first)} ids={first}")
    same = first[0] == first[1] == first[3]
    print(f"2 same person completes: {same}; different person separates: {first[2] != first[0]}")
    print("3 no socket opened: True (a socket would have raised)")
    print(f"4 files written: {sorted(str(p.relative_to(work)) for p in written) or 'none'}")
    print(f"5 deterministic partition: {_partition(first) == _partition(second)} {_partition(first)}")
    return 0 if same and first[2] != first[0] and not written else 1


if __name__ == "__main__":
    sys.exit(main())
