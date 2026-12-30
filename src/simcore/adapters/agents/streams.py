"""Overdrive's per-NPC random streams (npcs_and_sem.md §3.4; DR-S4, Wire S3): a ``Philox`` generator keyed by stable
identity, never by order, from the run seed (boundaries.md §6.3).

``SeedSequence(run_seed, spawn_key=(AGENT_NAMESPACE, npc word, stream key))``, never ``spawn()``, which numbers children
by spawn order: so adding an NPC, or a stream, leaves every other NPC's draws bit-identical. The NPC key becomes its
spawn-key word as the first 8 bytes of its SHA-256, never ``hash()``; the stream's word is its fixed key in
``data/agents/streams.yaml``. The World's generator, when it arrives, is ``spawn_key=(WORLD_NAMESPACE,)`` from the same
seed, so the two trees can't overlap. Maxim's own streams derive by O40, not here.
"""

from __future__ import annotations

import hashlib

import numpy as np

from simcore.core.checks import RUN_SEED_LIMIT, STREAM_KEY_MAX, identity_key, whole_number
from simcore.core.refusals import RefusalCode, Refused

WORLD_NAMESPACE = 0  # reserved for the World's generator (npcs_and_sem.md §3.4)
AGENT_NAMESPACE = 1


def npc_word(npc_key: str) -> int:
    """``npc_key``'s spawn-key word: the first 8 bytes of its UTF-8 SHA-256, big-endian. Refuses a key with a ``:``
    as ``bad_identity_key`` (step 3b)."""
    key = identity_key(npc_key, "an NPC key")
    return int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big")


def npc_stream(*, run_seed: int, npc_key: str, stream_key: int) -> np.random.Generator:
    """The generator of ``npc_key``'s stream under ``run_seed``: the same three give the same draws on every run, in
    every process, whatever other NPCs or streams exist. ``stream_key`` is the stream's fixed key, which the host
    resolves from its name in ``data/agents/streams.yaml`` (``agent_data.StreamKeys.key``), so the worker's package
    never imports the format reader or the field registry (``AGENTS_SURFACE``, sem_stimuli.md §7.3; owner, O270)."""
    seed = whole_number(run_seed, "a run seed")
    if not 0 <= seed < RUN_SEED_LIMIT:
        raise Refused(f"a run seed is a whole number below 2**53, got {seed}", code=RefusalCode.OUT_OF_RANGE)
    key = whole_number(stream_key, "a stream's key")
    if not 0 <= key <= STREAM_KEY_MAX:  # as streams.yaml's format bounds it
        raise Refused(f"a stream's key is a whole number in [0, 2**63), got {key}", code=RefusalCode.OUT_OF_RANGE)
    words = (AGENT_NAMESPACE, npc_word(npc_key), key)
    return np.random.Generator(np.random.Philox(np.random.SeedSequence(seed, spawn_key=words)))
