"""Hook used as base class for all other hooks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sgtk import Context, get_hook_baseclass
from sgtk.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent

if TYPE_CHECKING:
    from tank.context import Context
    from tank.hook import get_hook_baseclass
    from tank.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent


class BaseHook(get_hook_baseclass()):
    """Dud implementation of a hook."""

    def init_app(self) -> None:
        """Do something after hook has been initialized during `.Application.init_app`.

        Cannot guarantee exact stage of engine initialization, or overall application
        setup has been reached when this is called.
        """

    def post_hook_created(self) -> None:
        """Do something immediately after the hook instance has been created.

        This may be triggered when ``hook`` property is accessed before it's initialised
        by `.Application.init_app`.
        """

    def pre_context_change(
        self,
        current: Context | None,
        new: Context | None,
    ) -> None:
        """Do something when app's context is about to change.

        Only called for apps that set ``context_change_allowed`` to ``True``. Runs for
        every app in the engine's persistent app pool, including apps not active in the
        new context.
        """

    def post_context_change(
        self,
        previous: Context | None,
        current: Context | None,
    ) -> None:
        """Do something when app's context has finished changing.

        Only called for apps reused in the new context. Apps freshly loaded in the new
        context get ``init_app`` instead, and this is skipped if reinitialization raises.
        Do not assume it pairs with ``pre_context_change``.
        """

    def post_engine_init_callback(self) -> None:
        """Do something when engine finished init.

        Warning: this may be triggered after every context change! It is up to
        subclasses to handle this behavior as they see fit.
        """

    def destroy_app(self) -> None:
        """Do something when the app is being destroyed by its engine."""

    def event_engine(self, event: EngineEvent) -> None:
        """Do something when the engine emits any event.

        Called for every engine event, including file open and close events.
        """

    def event_file_open(self, event: FileOpenEvent) -> None:
        """Do something when the engine emits a file open event."""

    def event_file_close(self, event: FileCloseEvent) -> None:
        """Do something when the engine emits a file close event."""
