"""
AGENT-T OS UI Live Manager.
Orchestrates the single synchronized Rich Live loop, monitors keystrokes,
and handles thread-safe layout refresh cycles.

Rendering contract:
  - Every panel owns exactly ONE renderable.
  - DashboardRenderer reads from app_state on every render() call.
  - layout[section].update() is called for every section on every render.
  - live.update() is called ONCE per render, with the complete layout.
  - console.print() is NEVER called inside a Live() context.
  - stdout/stderr are NOT redirected — response.py writes directly to app_state.

Data flow:
  response.print_*()          ──► app_state.console_buffer.append()
  ui.render_command_card()    ──► app_state.console_buffer.append()
                                          │
                              DashboardRenderer.render()
                                          │
                                  live.update(layout)
"""

import sys
import time
import threading
import msvcrt
from typing import Dict, Any

try:
    from rich.console import Console
    from rich.live import Live
    from rich.markup import escape
except Exception:
    pass

from ui.renderer import create_main_layout
from ui.dashboard import TelemetryPanel
from ui.panels import (
    HeaderPanel,
    DirectoryPanel,
    ConsolePanel,
    InputPanel,
    COLOR_PRIMARY,
    COLOR_DANGER,
)
from ui.state import app_state

# ── Singleton guard ────────────────────────────────────────────────────────────
_global_live_manager = None
_global_lock = threading.Lock()


def get_live_manager():
    """Retrieves the active global LiveManager singleton."""
    global _global_live_manager
    with _global_lock:
        return _global_live_manager


# ── Dashboard renderer ─────────────────────────────────────────────────────────
class DashboardRenderer:
    """
    Builds the complete Rich layout on every render() call.

    Rules:
      - Each build_*() method returns exactly ONE fresh Panel renderable.
      - render() calls all build_*() methods, updates every layout section,
        then calls live.update() exactly once.
      - All state is read from the shared app_state singleton.
      - No console.print() is ever called from inside this class.
    """

    def __init__(self, layout, live=None):
        self.layout = layout
        self.live = live
        self._lock = threading.RLock()

    # ── Panel builders — each returns ONE fresh Panel ──────────────────────────

    def build_header(self) -> "HeaderPanel":
        return HeaderPanel(app_state.uptime, app_state.username)

    def build_telemetry(self) -> "TelemetryPanel":
        panel = TelemetryPanel()
        t = app_state.telemetry
        if t:
            panel.update_values(t)
        return panel

    def build_console(self) -> "ConsolePanel":
        return ConsolePanel(app_state.console_buffer.history())

    def build_directory(self) -> "DirectoryPanel":
        return DirectoryPanel()

    def build_input(self) -> "InputPanel":
        return InputPanel(app_state.input_buffer, app_state.prompt_state)

    # ── Single render pass ─────────────────────────────────────────────────────

    def render(self) -> None:
        """
        Rebuilds all panels and issues a single live.update().
        This is the ONLY place live.update() is ever called.
        """
        with self._lock:
            if self.live is None:
                return
            try:
                self.layout["header"].update(self.build_header())
                self.layout["left"].update(self.build_telemetry())
                self.layout["middle"].update(self.build_console())
                self.layout["right"].update(self.build_directory())
                self.layout["footer"].update(self.build_input())
                # Single, authoritative live.update() call
                self.live.update(self.layout, refresh=True)
            except Exception:
                pass

    # ── Legacy compatibility shims (keep external callers working) ─────────────

    def set_header(self, uptime: str, username: str) -> None:
        app_state.uptime = uptime
        app_state.username = username

    def set_telemetry(self, telemetry: Dict[str, Any]) -> None:
        app_state.telemetry = telemetry

    def set_input(self, input_buffer: str, prompt_state: str) -> None:
        app_state.input_buffer = input_buffer
        app_state.prompt_state = prompt_state

    def update_header(self, uptime: str, username: str) -> None:
        self.set_header(uptime, username)

    def update_telemetry(self, telemetry: Dict[str, Any]) -> None:
        self.set_telemetry(telemetry)

    def update_console(self) -> None:
        pass  # No-op: console is always rebuilt from app_state.console_buffer in render()

    def update_input(self, input_buffer: str, prompt_state: str) -> None:
        self.set_input(input_buffer, prompt_state)


# ── Live manager orchestrator ──────────────────────────────────────────────────
class LiveManager:
    """
    Manages the Rich Live layout, background telemetry loop, and keyboard input.
    Does NOT redirect stdout/stderr — response.py writes directly to app_state.
    """

    def __init__(self):
        self.layout = create_main_layout()
        self.running = False
        self._lock = threading.RLock()
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        self.live = None
        self.thread = None

        # Renderer reads from shared app_state
        self.renderer = DashboardRenderer(self.layout)

        # Pre-populate boot log into the shared console buffer
        try:
            app_state.console_buffer.append("[bold white]SYSTEM   [/][#1F51FF]│[/] [bright_white]Initializing AGENT-T OS Core Subsystems...[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]Neural Engine Core          [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]Memory Matrix Cells         [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]AI Generative Core          [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]Security Firewall Matrix    [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]Voice Synthesizer Mode      [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]SQLite Database Interface   [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("[bold green]BOOT     [/][#1F51FF]│[/] [bright_white]Network Adapters Layer      [/][bold green]ONLINE[/]")
            app_state.console_buffer.append("         [#1F51FF]│[/]")
            app_state.console_buffer.append("[bold white]SYSTEM   [/][#1F51FF]│[/] [bright_white]AGENT-T Intelligence Framework Online[/]")
            app_state.console_buffer.append("         [#1F51FF]│[/] [dim gray]Think • Learn • Execute[/]")
            app_state.console_buffer.append("         [#1F51FF]│[/]")
        except Exception:
            pass

    # ── Public output API (used by legacy callers and voice engine) ────────────

    def append_stdout_line(self, line: str) -> None:
        """Escapes brackets in raw strings before appending to app_state buffer."""
        try:
            escaped = escape(line)
            self.append_markup_line(escaped)
        except Exception:
            pass
        return None

    def append_markup_line(self, line: Any) -> None:
        """Appends a markup string or Rich renderable to app_state.console_buffer."""
        added = False
        try:
            if isinstance(line, str):
                clean_line = line.replace("\r", "").strip()
                if clean_line:
                    added = app_state.console_buffer.append(clean_line)
            else:
                # Store Rich renderables (Panel, Columns, Table, etc.) directly.
                # ConsolePanel.update_values() handles non-strings via its else-branch,
                # appending them to a Group without any re-parsing or conversion.
                # Converting to ANSI string here would produce garbled output.
                added = app_state.console_buffer.append(line)

            if added:
                with self._lock:
                    self.renderer.render()
        except Exception:
            pass
        return None

    def set_prompt_state(self, state: str, message: str = "") -> None:
        """Thread-safe update of bottom prompt display."""
        with self._lock:
            try:
                app_state.prompt_state = state
                if message:
                    app_state.input_buffer = message
                self.renderer.render()
            except Exception:
                pass
        return None

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def start(self) -> None:
        """Initializes and runs the rendering loop session."""
        global _global_live_manager
        with _global_lock:
            if _global_live_manager is not None:
                raise RuntimeError("An active LiveManager dashboard instance is already running.")
            _global_live_manager = self

        self.running = True

        try:
            # Console writes directly to original stdout (no stdout redirection)
            console = Console(file=self.original_stdout)
            self.live = Live(self.layout, console=console, auto_refresh=False)

            # Wire live reference into renderer
            self.renderer.live = self.live

            self.live.start()

            # Initial full render
            self.renderer.render()

            # Spawn background telemetry refresher at 1 Hz
            self.thread = threading.Thread(target=self._telemetry_loop, daemon=True)
            self.thread.start()
        except Exception:
            self.stop()
        return None

    def stop(self) -> None:
        """Shuts down telemetry threads and stops Rich Live."""
        self.running = False

        if self.live is not None:
            try:
                self.live.stop()
            except Exception:
                pass

        global _global_live_manager
        with _global_lock:
            if _global_live_manager is self:
                _global_live_manager = None
        return None

    # ── Background loops ───────────────────────────────────────────────────────

    def _telemetry_loop(self) -> None:
        """Centralized telemetry loop updating all panels at 1.0-second intervals."""
        from modules import dashboard, processor
        last_tick = 0.0
        while self.running:
            try:
                now = time.time()
                if now - last_tick >= 1.0:
                    last_tick = now
                    telemetry = dashboard.get_telemetry_data()
                    uptime = processor.get_session_runtime()

                    with self._lock:
                        app_state.uptime = uptime
                        app_state.telemetry = telemetry
                        self.renderer.render()
            except Exception:
                pass
            time.sleep(0.1)
        return None

    def run_keyboard_loop(self) -> None:
        """Main thread keyboard prompt capture loop."""
        from modules import processor
        ch = ""
        cmd = ""

        while self.running:
            try:
                if msvcrt.kbhit():
                    ch = msvcrt.getwch()
                    # Skip Windows arrow key scan code pairs
                    if ch in ['\x00', '\xe0']:
                        msvcrt.getwch()
                        continue

                    if ord(ch) == 27:
                        # ESC clears the input buffer
                        with self._lock:
                            app_state.input_buffer = ""
                            self.renderer.render()
                        continue

                    if ch in ['\x08', '\x7f']:
                        # Backspace removes last character
                        with self._lock:
                            app_state.input_buffer = app_state.input_buffer[:-1]
                            self.renderer.render()
                        continue

                    if ch in ['\r', '\n']:
                        # Enter submits the command
                        cmd = app_state.input_buffer.strip()
                        with self._lock:
                            app_state.input_buffer = ""
                            self.renderer.render()

                        if not cmd:
                            continue

                        if cmd.lower() in ["clear", "cls"]:
                            with self._lock:
                                app_state.console_buffer.clear()
                                self.renderer.render()
                            try:
                                processor.process_command(cmd)
                            except Exception:
                                pass
                            continue

                        # Echo user input to console
                        app_state.console_buffer.append(
                            f"[bold white]USER     [/][#1F51FF]│[/] [bright_white]{cmd}[/]"
                        )
                        with self._lock:
                            self.renderer.render()

                        if cmd.lower() in ["exit", "quit", "shutdown"]:
                            self.stop()
                            break

                        try:
                            processor.process_command(cmd)
                        except Exception as ex:
                            app_state.console_buffer.append(
                                f"[bold red]FAULT    [/][#1F51FF]│[/] [bright_white]Command execution failed: {ex}[/]"
                            )
                            with self._lock:
                                self.renderer.render()
                        continue

                    # Pressing 'v' on an empty prompt triggers voice mode
                    if ch.lower() == 'v' and not app_state.input_buffer:
                        self.trigger_voice()
                        continue

                    with self._lock:
                        app_state.input_buffer += ch
                        self.renderer.render()
            except Exception:
                pass
            time.sleep(0.01)
        return None

    # ── Voice integration ──────────────────────────────────────────────────────

    def trigger_voice(self) -> None:
        """Triggers voice command flow inside a non-blocking thread."""
        try:
            self.set_prompt_state("listening")
            threading.Thread(target=self._run_voice_command_thread, daemon=True).start()
        except Exception:
            pass
        return None

    def _run_voice_command_thread(self) -> None:
        """Thread worker executing voice listening, thinking, and recognition pipeline."""
        try:
            from modules import voice
            manager = voice.get_manager()
            if manager is not None:
                manager.trigger_voice_command()
        except Exception as ex:
            app_state.console_buffer.append(
                f"[bold red]FAULT    [/][#1F51FF]│[/] [bright_white]Voice engine error: {ex}[/]"
            )
            try:
                self.renderer.render()
            except Exception:
                pass
        finally:
            self.set_prompt_state("default", "")
        return None
