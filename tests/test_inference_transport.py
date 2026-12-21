"""The locked stack builds the transport every local model goes through (inference_placement.md §2.2; O256).

`openai_compatible` is pymaxim's `_OpenAIBackend`, which needs the `openai` package. Before the openai lock step the
lockfiles held no `openai`, and building the backend's client raised `OptionalDependencyError` (O229 (3); the status
pass's executor, `docs/design/reviews/inference_placement/status_executor.md`). Nothing here reaches the network: the
endpoint is a loopback port that was bound and closed, and building a client opens no connection.
"""

from __future__ import annotations

import socket

import pytest


def _closed_loopback_port() -> int:
    """A loopback port nothing listens on: bound to port 0 for a free one, then closed."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port: int = s.getsockname()[1]
    return port


def test_the_locked_stack_builds_the_openai_compatible_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    from maxim.models.language.config import LLMConfig  # noqa: PLC0415 - the gate installs pymaxim
    from maxim.models.language.openai_backend import _OpenAIBackend  # noqa: PLC0415 - the gate installs pymaxim

    monkeypatch.setenv("OVERDRIVE_TEST_LOCAL_MODEL_KEY", "not-a-secret")
    base_url = f"http://127.0.0.1:{_closed_loopback_port()}/v1"
    entry = {
        "type": "openai_compatible",
        "base_url": base_url,
        "allow_local_endpoints": True,
        "api_key_env": "OVERDRIVE_TEST_LOCAL_MODEL_KEY",
    }
    cfg = LLMConfig(providers={"local": entry})
    # As the router builds it for this type (router.py's dispatch on `openai_compatible`, pymaxim 1.3.5).
    backend = _OpenAIBackend(cfg, provider_key="local", requires_base_url=True)

    client = backend._ensure_client()  # raised OptionalDependencyError on the lock without `openai`

    assert client is not None
    assert type(client).__module__.split(".")[0] == "openai"
    assert str(client.base_url).rstrip("/") == base_url
