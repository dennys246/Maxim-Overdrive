"""Loaded before every test directory's conftest and every test module: the one Hypothesis profile (O193).

It lives at the root because the test paths include ``spikes/*/tests`` as well as ``tests/``, and a test's settings
take the profile loaded when the test is decorated.
"""

from tests import _hypothesis_profile

_hypothesis_profile.load()
pytest_collection_modifyitems = _hypothesis_profile.refuse_unfixed
