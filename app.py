"""App entry point and definition."""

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

    def init_app(self) -> None:
        """Set internal hook and the run-once flag for ``post_engine_init``."""
        hook_path = self.get_setting("hook")
        self.logger.debug(f"self.get_setting('hook') = {hook_path!r}")
        self._hook = self.create_hook_instance(
            hook_path,
            base_class=self.tk_multi_startup.BaseStartupHook,
        )

    @cached_property
    def tk_multi_hooks(self) -> ModuleType:
        """Cached, imported `.tk_multi_hooks` module."""
        return self.import_module("tk_multi_hooks")

    def pre_context_change(self, current: Context, new: Context) -> None:
        """Trigger hook's context change callback."""
        self._hook.pre_context_change(current, new)

    def post_context_change(self, previous: Context, current: Context) -> None:
        """Trigger hook's context change callback."""
        self._hook.post_context_change(previous, current)

    def post_engine_init(self) -> None:
        """Trigger hook's post engine init callback."""
        self._hook.post_engine_init_callback()
