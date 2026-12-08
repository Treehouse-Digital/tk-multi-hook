"""Generic test centric environment picker."""

from sgtk import Context, get_hook_baseclass


class PickEnvironment(get_hook_baseclass()):
    def execute(self, context: Context, **_: object) -> str:
        """Just picks the "test" environment."""
        return "test"
