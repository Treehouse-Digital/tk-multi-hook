"""App entry point and definition."""

from __future__ import annotations

from functools import cached_property
from types import ModuleType
from typing import TYPE_CHECKING

from sgtk import Context
from sgtk.platform import Application
from sgtk.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent

if TYPE_CHECKING:
    from tank.context import Context
    from tank.platform import Application
    from tank.platform.events import EngineEvent, FileCloseEvent, FileOpenEvent


class MultiHookApp(Application):
    """Setup hook to receive different callbacks."""

    @cached_property
    def tk_multi_hook(self) -> ModuleType:
        """Cached, imported `.tk_multi_hook` module."""
        return self.import_module("tk_multi_hook")

    @cached_property
    def hook(self):
        """Cached hook instance, created on-demand if not already set."""
        if not getattr(self, "_hook", None):
            hook_path = self.get_setting("hook")
            try:  # In-case called before logger is initialised
                self.logger.debug(f"self.get_setting('hook') = {hook_path!r}")
            finally:
                self._hook = self.create_hook_instance(
                    hook_path,
                    base_class=self.tk_multi_hook.BaseHook,
                )
                self._hook.post_hook_created()
        return self._hook

    # --- End of new additions, begin existing Application methods ---

    @property
    def context_change_allowed(self) -> bool:
        """Always allow context change for this app."""
        return True

    def init_app(self) -> None:
        """Set internal hook."""
        self.hook.init_app()

    def pre_context_change(
        self,
        current: Context | None,
        new: Context | None,
    ) -> None:
        """Trigger hook's context change callback.

        Only runs for apps that set ``context_change_allowed`` to ``True``. Other
        apps are restarted by the engine instead, so this is never called for them.

        Runs for every app in the engine's persistent app pool, including apps that
        are not active in the new context, so it is not a guaranteed pair of
        ``post_context_change``.
        """
        self.hook.pre_context_change(current, new)

    def post_context_change(
        self,
        previous: Context | None,
        current: Context | None,
    ) -> None:
        """Trigger hook's context change callback.

        Only runs for apps that were reused in the new context. Apps freshly loaded
        in the new context get ``init_app`` instead, and if this raises, the app is
        restarted and this is not called again. Do not rely on this pairing with
        ``pre_context_change``.
        """
        self.hook.post_context_change(previous, current)

    def post_engine_init(self) -> None:
        """Trigger hook's post engine init callback."""
        self.hook.post_engine_init_callback()

    def destroy_app(self) -> None:
        """Trigger hook's destroy callback."""
        self.hook.destroy_app()

    def event_engine(self, event: EngineEvent) -> None:
        """Trigger hook's engine event callback.

        Called for every engine event. File open and close events also trigger
        ``event_file_open`` and ``event_file_close`` respectively.
        """
        self.hook.event_engine(event)

    def event_file_open(self, event: FileOpenEvent) -> None:
        """Trigger hook's file open event callback."""
        self.hook.event_file_open(event)

    def event_file_close(self, event: FileCloseEvent) -> None:
        """Trigger hook's file close event callback."""
        self.hook.event_file_close(event)
