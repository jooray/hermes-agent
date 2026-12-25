"""``approvals.yolo_shared_platforms``: opt-in ``/yolo`` in shared group sessions (fork-local patch)."""

from types import SimpleNamespace

import pytest

import approval.context as approval_context
import gateway.run as gateway_run
from approval.gate import disable_session_yolo, is_session_yolo_enabled
from gateway.config import Platform
from gateway.platforms.event import MessageEvent
from gateway.session import SessionSource


@pytest.mark.asyncio
@pytest.mark.parametrize("platforms, allowed", [
    (None, False), ([], False), (["simplex"], False), ("telegram", False), (["telegram"], True)])
async def test_shared_group_needs_the_platform_opt_in(monkeypatch, platforms, allowed):
    monkeypatch.setattr(approval_context, "_get_approval_config", lambda: {"yolo_shared_platforms": platforms})
    runner = object.__new__(gateway_run.GatewayRunner)
    runner.session_store = None
    runner.config = SimpleNamespace(group_sessions_per_user=False, thread_sessions_per_user=False)
    event = MessageEvent(text="/yolo", source=SessionSource(
        platform=Platform.TELEGRAM, user_id="u", chat_id="g", user_name="t", chat_type="group"))
    key = runner._session_key_for_source(event.source)
    disable_session_yolo(key)
    try:
        await runner._handle_yolo_command(event)
        assert is_session_yolo_enabled(key) is allowed
    finally:
        disable_session_yolo(key)
