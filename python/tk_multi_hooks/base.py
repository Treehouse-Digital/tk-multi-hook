"""Hook used as base class for all other hooks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sgtk import Context, get_hook_baseclass

if TYPE_CHECKING:
    from tank.context import Context
    from tank.hook import get_hook_baseclass


class BaseHook(get_hook_baseclass()):
    """Dud implementation of a hook."""

    def pre_context_change(self, current: Context, new: Context) -> None:
        """Do something when app's context is about to change."""

    def post_context_change(self, previous: Context, current: Context) -> None:
        """Do something when app's context has finished changing."""

    def post_engine_init_callback(self) -> None:
        """Do something when engine finished init."""
