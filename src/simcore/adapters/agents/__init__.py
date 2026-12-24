"""The agent adapter (boundaries.md §3, §8.1): the agent step path, a second sealed set under the core's banned list
and AST scan, less one named host-only module, ``clock``, the injected host wall clock.

It imports no ``maxim``: the worker's entry, ``simcore.host.agent_worker``, is the one agent module that does
(agent_channel.md §1), and the worker hands this package what it builds. ``streams`` derives Overdrive's per-NPC
random streams (npcs_and_sem.md §3.4).
"""
