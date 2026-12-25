"""The needs this engine ships (`bodies.md` §8.4): each module, named by itself, so the game that loads their files
(``data/needs/<name>.yaml``) names none (`sem_stimuli.md` §7.4's "no central switch"). A test's need is registered in
its own test, never here (O172 R2)."""

from __future__ import annotations

from simcore.core.body.needs.registry import NeedModule
from simcore.core.body.needs.warmth import Warmth

SHIPPED: tuple[NeedModule, ...] = (Warmth(),)
