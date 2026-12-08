"""App entry point and definition."""

from __future__ import annotations

from functools import cached_property
from types import ModuleType
from typing import TYPE_CHECKING

from sgtk import Context
from sgtk.platform import Application

if TYPE_CHECKING:
    from tank.context import Context
    from tank.platform import Application


class MultiHooksApp(Application):
    """Setup hook to receive different callbacks."""

    @cached_property
    def tk_multi_hooks(self) -> ModuleType:
        """Cached, imported `.tk_multi_hooks` module."""
        return self.import_module("tk_multi_hooks")

    @cached_property
    def hook(self):
        """Cached hook instance, created on-demand if not already set."""
        if not getattr(self, "_hook", None):
            hook_path = self.get_setting("hook")
            self.logger.debug(f"self.get_setting('hook') = {hook_path!r}")
            self._hook = self.create_hook_instance(
                hook_path,
                base_class=self.tk_multi_startup.BaseStartupHook,
            )
            self._hook.post_hook_created()
        return self._hook

    # --- End of new additions, begin existing Application methods ---

    def init_app(self) -> None:
        """Set internal hook."""
        self.hook.init_app()

    def pre_context_change(
        self,
        current: Context | None,
        new: Context | None,
    ) -> None:
        """Trigger hook's context change callback."""
        self.hook.pre_context_change(current, new)

    def post_context_change(
        self,
        previous: Context | None,
        current: Context | None,
    ) -> None:
        """Trigger hook's context change callback."""
        self.hook.post_context_change(previous, current)

    def post_engine_init(self) -> None:
        """Trigger hook's post engine init callback."""
        self.hook.post_engine_init_callback()
