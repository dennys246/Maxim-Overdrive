"""Overdrive's per-NPC streams (npcs_and_sem.md §3.4; checklists "Determinism" ST-S3; agents part 2): keyed by stable
identity, never by order, so adding an NPC or a stream leaves every other NPC's draws bit-identical; an NPC key holding
a ``:`` is refused as ``bad_identity_key`` (step 3b)."""

from __future__ import annotations

import numpy as np
import pytest

from simcore.adapters.agents.streams import AGENT_NAMESPACE, WORLD_NAMESPACE, npc_stream, npc_word
from simcore.core.agent_data import StreamKeys
from simcore.core.refusals import RefusalCode, Refused

KEYS = StreamKeys({"percept_noise": 1, "speed_trait": 2})
MORE = StreamKeys({"percept_noise": 1, "speed_trait": 2, "gait": 3})


def _draws(npc: str, stream: str, keys: StreamKeys = KEYS, run_seed: int = 7) -> np.ndarray:
    return npc_stream(run_seed=run_seed, npc_key=npc, stream_key=keys.key(stream)).random(8)


def test_one_npcs_stream_draws_the_same_numbers_every_time():
    assert np.array_equal(_draws("vera", "percept_noise"), _draws("vera", "percept_noise"))


def test_adding_an_npc_or_a_stream_leaves_every_other_npcs_draws_bit_identical():
    alone = _draws("vera", "percept_noise")
    for other in ("ada", "zed"):  # other NPCs' streams built between two of vera's: no spawn() counter to move
        _draws(other, "speed_trait")
    assert np.array_equal(_draws("vera", "percept_noise", MORE), alone)
    assert np.array_equal(_draws("vera", "percept_noise"), alone)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        (("vera", "percept_noise", 7), ("vera", "speed_trait", 7)),
        (("vera", "percept_noise", 7), ("ada", "percept_noise", 7)),
        (("vera", "percept_noise", 7), ("vera", "percept_noise", 8)),
    ],
)
def test_streams_differ_by_npc_by_stream_and_by_run_seed(a, b):
    assert not np.array_equal(_draws(a[0], a[1], run_seed=a[2]), _draws(b[0], b[1], run_seed=b[2]))


def test_a_stream_is_philox_under_the_agent_namespace_never_the_worlds():
    gen = npc_stream(run_seed=7, npc_key="vera", stream_key=KEYS.key("percept_noise"))
    assert isinstance(gen.bit_generator, np.random.Philox)
    seed = gen.bit_generator.seed_seq
    assert isinstance(seed, np.random.SeedSequence)
    assert seed.spawn_key == (AGENT_NAMESPACE, npc_word("vera"), 1)
    assert AGENT_NAMESPACE != WORLD_NAMESPACE


def test_an_npc_word_is_the_first_8_bytes_of_its_sha256_not_hash():
    assert npc_word("vera") == int.from_bytes(__import__("hashlib").sha256(b"vera").digest()[:8], "big")


@pytest.mark.parametrize("npc", ["a:b", "vera:percept_noise", "", " vera", 7])
def test_an_npc_key_holding_a_colon_or_not_a_key_is_refused_as_bad_identity_key(npc):
    with pytest.raises(Refused) as e:
        npc_stream(run_seed=7, npc_key=npc, stream_key=KEYS.key("percept_noise"))
    assert e.value.code is RefusalCode.BAD_IDENTITY_KEY


@pytest.mark.parametrize(
    ("seed", "code"),
    [
        (-1, RefusalCode.OUT_OF_RANGE),
        (2**53, RefusalCode.OUT_OF_RANGE),
        (1.0, RefusalCode.NOT_INT),
        (True, RefusalCode.NOT_INT),
    ],
)
def test_a_run_seed_outside_0_to_2_to_the_53_is_refused(seed, code):
    with pytest.raises(Refused) as e:
        npc_stream(run_seed=seed, npc_key="vera", stream_key=KEYS.key("percept_noise"))
    assert e.value.code is code


@pytest.mark.parametrize(
    ("key", "code"),
    [(-1, RefusalCode.OUT_OF_RANGE), (2**63, RefusalCode.OUT_OF_RANGE), ("percept_noise", RefusalCode.NOT_INT)],
)
def test_a_stream_key_outside_its_formats_range_is_refused(key, code):
    # The worker takes the key, never the name (O270): the host resolved the name, so a bad key is the host's error
    with pytest.raises(Refused) as e:
        npc_stream(run_seed=7, npc_key="vera", stream_key=key)
    assert e.value.code is code


def test_one_npcs_first_draws_are_pinned():
    # round 1 DR-S3: a golden, so a changed namespace, key word or numpy's Philox or SeedSequence turns this red
    # instead of moving every NPC's draws in silence (the drift job then reads it). Raw words, then doubles.
    generator = npc_stream(run_seed=7, npc_key="vera", stream_key=KEYS.key("percept_noise"))
    raw = [10966029745326824635, 3658537296890576798, 2941548093778919649, 3259896281637788246]
    assert generator.bit_generator.random_raw(4).tolist() == raw
    again = npc_stream(run_seed=7, npc_key="vera", stream_key=KEYS.key("percept_noise")).random(2)
    assert again.tolist() == [0.5944696636712002, 0.1983297042704003]
    assert npc_word("vera") == 14408936203957067558


def test_the_shipped_stream_keys_are_pinned():
    # delta 1 DR-D2: a renumbered key moves every NPC's draws of that stream in every recorded run, so a change here is
    # a decision (a new key for a new stream), never an edit; the golden above pins the derivation, this the file
    from maxim_overdrive.data import agents  # noqa: PLC0415

    assert dict(agents().streams.keys) == {"percept_noise": 1, "speed_trait": 2}
