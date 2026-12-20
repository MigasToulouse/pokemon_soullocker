"""One self-updating line per group of downloads ("Pokémon sprites: 13/649 downloaded"),
followed by a warning that lists exactly what failed and why."""
import threading

from .log import log


class Progress:
    """Progress of a list of downloads in one line of the terminal. Several threads can use it at once."""

    def __init__(self, label, total, done=0):
        """done = items already there before starting (counted as downloaded)."""
        self.label, self.total, self.ok = label, total, done
        self.failed = []            # (item, reason)
        self._lock = threading.Lock()
        self._show()

    def _show(self):
        failed = f" ({len(self.failed)} failed)" if self.failed else ""
        print(f"\r{self.label}: {self.ok}/{self.total} downloaded{failed}", end="", flush=True)

    def success(self):
        with self._lock:
            self.ok += 1
            self._show()

    def fail(self, item, reason):
        log.warning("%s - %s: %s", self.label, item, str(reason) or type(reason).__name__)
        with self._lock:
            self.failed.append((item, str(reason) or type(reason).__name__))
            self._show()

    def finish(self, hint=None):
        """Ends the line and warns about each failure (hint = what the user can do about them)."""
        print()
        if self.failed:
            print(f"\nWARNING: {self.label} - {len(self.failed)} of {self.total} couldn't be downloaded:")
            for item, reason in self.failed:
                print(f"  - {item}: {reason}")
            if hint:
                print(f"\n  {hint}")
            print()
