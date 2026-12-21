import threading
from typing import Callable, Any


def run_in_background(
    target: Callable[[], Any],
    on_success: Callable[[Any], None] | None = None,
    on_error: Callable[[Exception], None] | None = None,
    widget=None,
) -> threading.Thread:
    """Runs a blocking function in a daemon thread and schedules callbacks on the Tk main loop."""
    def worker():
        try:
            result = target()
            if on_success and widget is not None:
                widget.after(0, lambda: on_success(result))
            elif on_success:
                on_success(result)
        except Exception as exc:
            if on_error and widget is not None:
                widget.after(0, lambda e=exc: on_error(e))
            elif on_error:
                on_error(exc)

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    return t
