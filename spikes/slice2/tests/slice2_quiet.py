"""An AI that never acts, for the tests that check physics with the fan and the tank held where the test puts them.

Its threshold is the bound's top (``config.BOUNDS``), over any score the value table can give (each act saves at most
its weight, and the weights are the rack's 1 and less, plus ``heed``), so the room, the rack and the fires run alone.
"""

import dataclasses

from slice2_server import config


def quiet(cfg: config.SliceConfig) -> config.SliceConfig:
    mind = dataclasses.replace(cfg.ai.mind, act_threshold=config.BOUNDS["act_threshold"][1])
    return dataclasses.replace(cfg, ai=dataclasses.replace(cfg.ai, mind=mind))
