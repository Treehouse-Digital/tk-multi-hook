"""Hook used as base class for all other hooks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sgtk import Context, get_hook_baseclass

if TYPE_CHECKING:
    from tank.context import Context
    from tank.hook import get_hook_baseclass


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
        """Do something when app's context is about to change."""

    def post_context_change(
        self,
        previous: Context | None,
        current: Context | None,
    ) -> None:
        """Do something when app's context has finished changing."""

    def post_engine_init_callback(self) -> None:
        """Do something when engine finished init.

        Warning: this may be triggered after every context change! It is up to
        subclasses to handle this behavior as they see fit.
        """
