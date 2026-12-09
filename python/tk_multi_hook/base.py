"""Base class for the hook that ``tk-multi-hooks`` runs.

Set the app's ``hook`` setting to your hook file. In that file, subclass
``sgtk.get_hook_baseclass()``, which resolves to ``BaseHook``, and override only the
callbacks you need. Every callback does nothing by default.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sgtk import Context, get_hook_baseclass
from sgtk.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent

if TYPE_CHECKING:
    from tank.context import Context
    from tank.hook import get_hook_baseclass
    from tank.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent


class BaseHook(get_hook_baseclass()):
    """Base class for app hooks. All callbacks are no-ops by default.

    The app creates one hook instance and keeps it across context changes, so you can
    store state on it. ``self.parent`` is the app, and ``self.parent.engine`` is the
    engine.
    """

    def init_app(self) -> None:
        """Called once per app instance, while the engine is still loading apps.

        Other apps may not be loaded yet, and the engine may not be fully initialised.
        Use ``post_engine_init`` for work that needs the engine to be ready.

        See `sgtk.platform.Application.init_app`.
        """

    def post_hook_created(self) -> None:
        """Called once, immediately after the hook instance is created.

        This runs before ``init_app``, or whenever app's ``hook`` property is first
        accessed, so keep it to setup that doesn't depend on other callbacks.
        """

    def pre_context_change(
        self,
        current: Context | None,
        new: Context | None,
    ) -> None:
        """Called before the engine changes context, for every app in its pool.

        ``current`` is the context being left and ``new`` is the target context. The
        pool includes apps that won't be active in the new context.

        See `sgtk.platform.Application.pre_context_change`.
        """

    def post_context_change(
        self,
        previous: Context | None,
        current: Context | None,
    ) -> None:
        """Called after the engine changes context, for apps reused in the new context.

        ``previous`` is the context being left and ``current`` is the new one. Apps
        loaded fresh for the new context get ``init_app`` instead. If reusing this app
        raises, the engine reloads it and this method isn't called. So don't assume each
        ``pre_context_change`` has a matching call here.

        See `sgtk.platform.Application.post_context_change`.
        """

    def post_engine_init(self) -> None:
        """Called once the engine has finished initialising, including all its apps.

        The engine calls this again after every context change. Guard any one-off work
        with a flag if it must run only once.

        See `sgtk.platform.Application.post_engine_init`.
        """

    def destroy_app(self) -> None:
        """Called when the engine is destroyed, before its ``destroy_engine``.

        Release any resources this hook opened.

        See `sgtk.platform.Application.destroy_app`.
        """

    def event_engine(self, event: EngineEvent) -> None:
        """Called for every engine event, before any type-specific callback.

        To act on one event type, check the event with ``isinstance``. Events can fire
        often, so keep this fast.

        See `sgtk.platform.Application.event_engine`.
        """

    def event_file_open(self, event: FileOpenEvent) -> None:
        """Called for file open events, after ``event_engine``.

        ``event.file_path`` is the file that was opened.

        See `sgtk.platform.Application.event_file_open`.
        """

    def event_file_close(self, event: FileCloseEvent) -> None:
        """Called for file close events, after ``event_engine``.

        ``event.file_path`` is the file that was closed.

        See `sgtk.platform.Application.event_file_close`.
        """
