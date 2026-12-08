"""Integration tests: a tk-shell engine loads and drives the tk-multi-hook app."""

from typing import TYPE_CHECKING

import pytest
from sgtk.hook import Hook
from sgtk.platform.events import FileCloseEvent, FileOpenEvent

if TYPE_CHECKING:
    from tank.hook import Hook


@pytest.fixture
def hook(engine) -> Hook:
    """Return the hook instance from the tk-multi-hook app."""
    # Must match tests/fixtures/config/env/test.yml:engines:tk-shell:apps
    return engine.apps["tk-multi-hook"].hook


def test_hook_is_created_and_initialised_on_engine_start(hook):
    assert hook.calls == [
        ("post_hook_created", None),
        ("init_app", None),
        ("post_engine_init_callback", None),
    ]


def test_file_open_and_close_events_are_forwarded_to_hook(hook):
    open_event = FileOpenEvent("/tmp/scene.ma")
    close_event = FileCloseEvent("/tmp/scene.ma")
    hook.calls.clear()

    # Host applications emit engine events through the private _emit_event.
    engine = hook.parent.engine
    engine._emit_event(open_event)
    engine._emit_event(close_event)

    assert hook.calls == [
        ("event_engine", open_event),
        ("event_file_open", open_event),
        ("event_engine", close_event),
        ("event_file_close", close_event),
    ]


def test_destroy_app_is_forwarded_when_engine_is_destroyed(hook):
    hook.calls.clear()
    hook.parent.engine.destroy()
    assert hook.calls == [("destroy_app", None)]
