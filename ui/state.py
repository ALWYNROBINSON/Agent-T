"""
AGENT-T OS Application State.

Single source of truth for all UI state. Every module that produces output
writes to `app_state.console_buffer`. The renderer reads from it each frame.

Flow:
    response.print_*()         ──┐
    ui.render_command_card()   ──┼──► app_state.console_buffer.append()
    voice / system events      ──┘              │
                                                ▼
                                   DashboardRenderer.render(app_state)
                                                │
                                                ▼
                                          live.update(layout)
"""

import threading
from typing import Any, Dict, List


class ConsoleBuffer:
    """
    Thread-safe, capped ring-buffer for console log entries.

    Rules:
      - Each entry is a Rich markup string (str) or a Rich renderable.
      - Only consecutive identical entries are rejected.
      - Non-consecutive repeats are accepted (same command run twice is valid).
      - Maximum `max_lines` entries retained; oldest are evicted.
    """

    def __init__(self, max_lines: int = 20) -> None:
        self.max_lines = max_lines
        self._messages: List[Any] = []
        self._lock = threading.Lock()

    def append(self, message: Any) -> bool:
        """Append a message. Returns True if accepted, False if rejected."""
        if not message:
            return False
        with self._lock:
            msg_str = str(message).strip()
            if not msg_str:
                return False
            # Reject only back-to-back identical entries
            if self._messages and str(self._messages[-1]).strip() == msg_str:
                return False
            self._messages.append(message)
            if len(self._messages) > self.max_lines:
                self._messages.pop(0)
            return True

    def history(self) -> List[Any]:
        """Return a snapshot of current entries (thread-safe copy)."""
        with self._lock:
            return list(self._messages)

    def clear(self) -> None:
        """Empty the buffer."""
        with self._lock:
            self._messages.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._messages)


class ApplicationState:
    """
    Holds all mutable runtime state consumed by DashboardRenderer.

    State is written by:
      - response.print_*()         → console_buffer
      - ui.render_command_card()   → console_buffer
      - LiveManager telemetry loop → uptime, telemetry
      - LiveManager keyboard loop  → input_buffer, prompt_state

    State is read by:
      - DashboardRenderer.render() on every frame
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()

        # Console log history (shared across all modules)
        self.console_buffer: ConsoleBuffer = ConsoleBuffer(max_lines=20)

        # Header state
        self._uptime: str = "00:00:00"
        self._username: str = "Operator"

        # Telemetry state
        self._telemetry: Dict[str, Any] = {}

        # Input / prompt state
        self._input_buffer: str = ""
        self._prompt_state: str = "default"

    # ── Uptime / Username ──────────────────────────────────────────────────────

    @property
    def uptime(self) -> str:
        with self._lock:
            return self._uptime

    @uptime.setter
    def uptime(self, value: str) -> None:
        with self._lock:
            self._uptime = value

    @property
    def username(self) -> str:
        with self._lock:
            return self._username

    @username.setter
    def username(self, value: str) -> None:
        with self._lock:
            self._username = value

    # ── Telemetry ──────────────────────────────────────────────────────────────

    @property
    def telemetry(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._telemetry)

    @telemetry.setter
    def telemetry(self, value: Dict[str, Any]) -> None:
        with self._lock:
            self._telemetry = dict(value)

    # ── Input / Prompt state ───────────────────────────────────────────────────

    @property
    def input_buffer(self) -> str:
        with self._lock:
            return self._input_buffer

    @input_buffer.setter
    def input_buffer(self, value: str) -> None:
        with self._lock:
            self._input_buffer = value

    @property
    def prompt_state(self) -> str:
        with self._lock:
            return self._prompt_state

    @prompt_state.setter
    def prompt_state(self, value: str) -> None:
        with self._lock:
            self._prompt_state = value


# ── Module-level singleton ─────────────────────────────────────────────────────
# All modules import this single instance. It is the canonical state object.
app_state: ApplicationState = ApplicationState()
