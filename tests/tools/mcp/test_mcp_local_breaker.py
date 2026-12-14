"""Local divergence: tool-level error payloads never open the MCP circuit breaker."""

from __future__ import annotations

import json

import pytest

from tests.tools.mcp.fixtures import reset_mcp_state
from tools.mcp import models as mcp_models
from tools.mcp import policy as mcp_policy


@pytest.fixture(autouse=True)
def _clean_mcp():
    with reset_mcp_state():
        yield


def test_application_errors_do_not_open_breaker() -> None:
    error = json.dumps({"error": "old_text not found"})
    for _ in range(mcp_models._CIRCUIT_BREAKER_THRESHOLD + 2):
        assert mcp_policy._record_call_outcome("vault", error) == error
    assert mcp_policy._check_circuit_breaker("vault") is None


def test_application_error_clears_earlier_transport_strikes() -> None:
    for _ in range(mcp_models._CIRCUIT_BREAKER_THRESHOLD - 1):
        mcp_models._bump_server_error("vault")
    mcp_policy._record_call_outcome("vault", json.dumps({"error": "no such file"}))
    mcp_models._bump_server_error("vault")
    assert mcp_policy._check_circuit_breaker("vault") is None
