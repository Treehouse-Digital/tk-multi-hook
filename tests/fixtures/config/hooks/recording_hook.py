"""Hook that records the callbacks forwarded to it by MultiHooksApp."""

import sgtk

HookBaseClass = sgtk.get_hook_baseclass()


class RecordingHook(HookBaseClass):
    """Records ``(callback_name, argument)`` tuples in ``self.calls``."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.calls = []

    def post_hook_created(self):
        self.calls.append(("post_hook_created", None))
        super().post_hook_created()

    def init_app(self):
        self.calls.append(("init_app", None))
        super().init_app()

    def post_engine_init_callback(self):
        self.calls.append(("post_engine_init_callback", None))
        super().post_engine_init_callback()

    def destroy_app(self):
        self.calls.append(("destroy_app", None))
        super().destroy_app()

    def event_engine(self, event):
        self.calls.append(("event_engine", event))
        super().event_engine(event)

    def event_file_open(self, event):
        self.calls.append(("event_file_open", event))
        super().event_file_open(event)

    def event_file_close(self, event):
        self.calls.append(("event_file_close", event))
        super().event_file_close(event)
