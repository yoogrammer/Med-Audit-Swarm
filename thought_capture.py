"""
thought_capture.py — Real-time Thought Trace Capture.

Captures CrewAI verbose output (agent reasoning steps) and streams
them to the Streamlit UI. This is the "Wow Feature" — proving the
swarm is actively reasoning on the MI300X, not just prompting.
"""

import sys
import io
import threading
import time
from collections import deque


class ThoughtCapture:
    """
    Intercepts stdout to capture CrewAI agent thought traces in real-time.
    Thread-safe for use with Streamlit's execution model.
    """

    def __init__(self, max_lines: int = 500):
        self._buffer = deque(maxlen=max_lines)
        self._lock = threading.Lock()
        self._original_stdout = None
        self._tee_writer = None
        self._active = False
        self._start_time = None

    def start(self):
        """Begin capturing stdout."""
        self._original_stdout = sys.stdout
        self._tee_writer = _TeeWriter(self._original_stdout, self._push_line)
        sys.stdout = self._tee_writer
        self._active = True
        self._start_time = time.time()
        self._buffer.clear()

    def stop(self):
        """Stop capturing and restore stdout."""
        if self._original_stdout:
            sys.stdout = self._original_stdout
        self._active = False

    def _push_line(self, line: str):
        """Thread-safe push of a new line to the buffer."""
        if not line.strip():
            return
        elapsed = time.time() - self._start_time if self._start_time else 0
        with self._lock:
            self._buffer.append({
                "timestamp": f"{elapsed:.1f}s",
                "content": line.rstrip(),
            })

    def get_lines(self) -> list[dict]:
        """Returns all captured lines."""
        with self._lock:
            return list(self._buffer)

    def get_new_lines(self, after_index: int) -> list[dict]:
        """Returns lines after a given index."""
        with self._lock:
            all_lines = list(self._buffer)
            return all_lines[after_index:]

    @property
    def is_active(self) -> bool:
        return self._active


class _TeeWriter:
    """Writes to both the original stdout and a callback."""

    def __init__(self, original, callback):
        self._original = original
        self._callback = callback
        self._line_buffer = ""

    def write(self, text):
        self._original.write(text)
        self._line_buffer += text
        while "\n" in self._line_buffer:
            line, self._line_buffer = self._line_buffer.split("\n", 1)
            self._callback(line)

    def flush(self):
        self._original.flush()
        if self._line_buffer.strip():
            self._callback(self._line_buffer)
            self._line_buffer = ""
