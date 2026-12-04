"""The slice's test pacing (B47), in a module of its own name: ``conftest`` is a name every tests directory shares, so a
test that imports from it gets whichever ``conftest`` the whole suite loaded first."""

FAST_S = 0.001  # a test's wall pacing: a thousandth of a second per tick, so 30 ticks take about 30 ms
