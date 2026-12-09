"""App entry point and definition."""

from __future__ import annotations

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

    @property
    def tk_multi_hook(self) -> ModuleType:
        """Imported `.tk_multi_hook` module."""
        return self.import_module("tk_multi_hook")

    @property
    def hook(self):
        """Current hook instance, created on-demand if not already set."""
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
        """Whether app is configured to allow context change (`True` by default)."""
        return bool(self.get_setting("allow_context_change"))

    def init_app(self) -> None:
        """Trigger hook's init app callback.

        Calls hook's `~.BaseHook.init_app` without any arguments as per
        `sgtk.platform.Application.init_app`.  The hook instance is usually created here
        as it's typically the first time the `.hook` property is accessed.
        """
        self.hook.init_app()

    def pre_context_change(
        self,
        current: Context | None,
        new: Context | None,
    ) -> None:
        """Trigger hook's pre context change callback.

        - Calls hook's `~.BaseHook.pre_context_change`
        - With same arguments as `sgtk.platform.Application.pre_context_change`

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
        """Trigger hook's post context change callback.

        - Calls hook's `~.BaseHook.post_context_change`
        - With same arguments as `sgtk.platform.Application.post_context_change`

        Only runs for apps that were reused in the new context. Apps freshly loaded
        in the new context get ``init_app`` instead, and if this raises, the app is
        restarted and this is not called again. Do not rely on this pairing with
        ``pre_context_change``.
        """
        self.hook.post_context_change(previous, current)

    def post_engine_init(self) -> None:
        """Trigger hook's post engine init callback.

        Calls hook's `~.BaseHook.post_engine_init` without any arguments as per
        `sgtk.platform.Application.post_engine_init`.
        """
        self.hook.post_engine_init()

    def destroy_app(self) -> None:
        """Trigger hook's destroy callback.

        Calls hook's `~.BaseHook.destroy_app` without any arguments as per
        `sgtk.platform.Application.destroy_app`.
        """
        self.hook.destroy_app()

    def event_engine(self, event: EngineEvent) -> None:
        """Trigger hook's engine event callback.

        - Calls hook's `~.BaseHook.event_engine`
        - With same arguments as `sgtk.platform.Application.event_engine`

        Called for every engine event. File open and close events also trigger
        ``event_file_open`` and ``event_file_close`` respectively.
        """
        self.hook.event_engine(event)

    def event_file_open(self, event: FileOpenEvent) -> None:
        """Trigger hook's file open event callback.

        - Calls hook's `~.BaseHook.event_file_open`
        - With same arguments as `sgtk.platform.Application.event_file_open`
        """
        self.hook.event_file_open(event)

    def event_file_close(self, event: FileCloseEvent) -> None:
        """Trigger hook's file close event callback.

        - Calls hook's `~.BaseHook.event_file_close`
        - With same arguments as `sgtk.platform.Application.event_file_close`
        """
        self.hook.event_file_close(event)
