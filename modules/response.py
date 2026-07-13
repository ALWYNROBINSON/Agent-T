"""
Response module for AGENT-T.
Coordinates colorized layout displays, capabilities logs, HUD systems,
file tables, and security reports by routing through the UI redesign system.

Architecture contract:
  - All print_*() functions write Rich markup strings to app_state.console_buffer.
  - No direct console.print() calls are made when the Live dashboard is active.
  - The renderer reads console_buffer each frame and draws it — never the other way.
  - Fallback to plain print() is used only when app_state is unavailable.
"""

import time
from typing import Dict, List, Tuple

try:
    from colorama import Fore, Style
except Exception:
    pass

try:
    from rich.console import Console
    from rich.table import Table
    from rich.box import ROUNDED
except Exception:
    pass

from modules import ui

# ── Shared application state (single source of truth for console output) ───────
try:
    from ui.state import app_state
except Exception:
    app_state = None  # type: ignore[assignment]

# ── Compatibility formatting constants (Colorama ANSI sequences) ───────────────
THEME_JARVIS = ""
THEME_SUCCESS = ""
THEME_WARNING = ""
THEME_ERROR = ""
THEME_TEXT = ""
THEME_DIM = ""

try:
    THEME_JARVIS = Fore.CYAN + Style.BRIGHT
    THEME_SUCCESS = Fore.GREEN + Style.BRIGHT
    THEME_WARNING = Fore.YELLOW + Style.BRIGHT
    THEME_ERROR = Fore.RED + Style.BRIGHT
    THEME_TEXT = Fore.WHITE
    THEME_DIM = Fore.WHITE + Style.DIM
except Exception:
    pass

# ── Rich Console instance (used only for pre-boot output) ──────────────────────
console = None
try:
    console = Console()
except Exception:
    pass


# ── Internal helpers ───────────────────────────────────────────────────────────

def _emit(markup: str) -> None:
    """
    Route a Rich markup string to the correct output destination.

    If the LiveManager is active (app_state available and dashboard running):
        → append to app_state.console_buffer (rendered on next frame)
    Otherwise (pre-boot / fallback):
        → print directly via rich Console
    """
    try:
        from ui import get_live_manager
        manager = get_live_manager()
        if manager is not None and manager.running:
            if app_state is not None:
                app_state.console_buffer.append(markup)
                # Trigger an immediate render so the line appears without waiting
                # for the next telemetry tick.
                try:
                    manager.renderer.render()
                except Exception:
                    pass
            return
    except Exception:
        pass

    # Fallback: direct console output (pre-boot or no live manager)
    try:
        if console is not None:
            console.print(markup)
        else:
            # Strip Rich markup for plain print
            import re
            plain = re.sub(r"\[.*?\]", "", markup)
            print(plain)
    except Exception:
        try:
            print(markup)
        except Exception:
            pass


# ── Public print API ───────────────────────────────────────────────────────────

def boot_progress_bar(label: str, duration: float) -> None:
    """Deprecated loader — routed to dynamic boot loader sequence."""
    return None


def print_welcome_message() -> None:
    """
    Renders the redesigned cinematic boot sequence, checks, and welcome cards.
    Runs BEFORE the LiveManager starts — uses direct console output.
    """
    profile = None
    user_name = ""
    quote = ""

    try:
        from modules import memory, actions

        try:
            ui.render_boot_sequence()
        except Exception:
            pass

        try:
            ui.render_module_initialization()
        except Exception:
            pass

        try:
            profile = memory.get_profile()
            if profile is not None:
                user_name = profile.get("user_name", "Alwyn Robinson")
            else:
                user_name = "Alwyn Robinson"
        except Exception:
            user_name = "Alwyn Robinson"

        try:
            quote = actions.get_inspiring_quote()
        except Exception:
            quote = "Knowledge is power."

        try:
            ui.render_welcome_screen(user_name, quote)
        except Exception:
            pass
    except Exception:
        pass
    return None


def print_info(message: str) -> None:
    """Prints standard informational messaging from AGENT-T."""
    try:
        _emit(f"[bold white]SYSTEM   [/][#1F51FF]│[/] [bright_white]{message}[/]")
    except Exception:
        try:
            print(f"SYSTEM   │ {message}")
        except Exception:
            pass
    return None


def print_success(message: str) -> None:
    """Prints success reports."""
    try:
        _emit(f"[bold green]STATUS   [/][#1F51FF]│[/] [bright_white]{message}[/]")
    except Exception:
        try:
            print(f"STATUS   │ {message}")
        except Exception:
            pass
    return None


def print_warning(message: str) -> None:
    """Prints warning reports."""
    try:
        _emit(f"[bold yellow]WARNING  [/][#1F51FF]│[/] [bright_white]{message}[/]")
    except Exception:
        try:
            print(f"WARNING  │ {message}")
        except Exception:
            pass
    return None


def print_error(message: str) -> None:
    """Prints error alerts."""
    try:
        _emit(f"[bold red]FAULT    [/][#1F51FF]│[/] [bright_white]{message}[/]")
    except Exception:
        try:
            print(f"FAULT    │ {message}")
        except Exception:
            pass
    return None


def print_capabilities_menu() -> None:
    """Renders a beautifully structured, segmented Capabilities Menu."""
    try:
        ui.render_help_screen()
    except Exception:
        pass
    return None


def print_system_info_card(info: Dict[str, str]) -> None:
    """Displays the gathered host platform specifications inside a themed card."""
    table = None
    key = ""
    val = ""
    try:
        table = Table(box=None, show_header=False, expand=True)
        table.add_column("Key", style=f"bold {ui.COLOR_SUCCESS}", width=22)
        table.add_column("Value", style="bold white")

        for key, val in info.items():
            table.add_row(key, val)

        ui.render_command_card("SYSTEM INFORMATION SPECIFICATION", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        try:
            for key, val in info.items():
                print(f"{key}: {val}")
        except Exception:
            pass
    return None


def print_status_dashboard(telemetry: Dict[str, str], session_uptime: str) -> None:
    """Renders the official AGENT-T OS diagnostics dashboard and mission panels."""
    profile = None
    user_name = ""
    try:
        from modules import memory
        profile = memory.get_profile()
        if profile is not None:
            user_name = profile.get("user_name", "Alwyn Robinson")
        else:
            user_name = "Alwyn Robinson"
        ui.render_dashboard_layout(telemetry, session_uptime, user_name)
    except Exception:
        pass
    return None


def print_notes_list(notes: List[str]) -> None:
    """Prints a list of stored notes."""
    table = None
    i = 0
    note = ""
    try:
        if not notes:
            print_info("No notes found in local archives.")
            return None

        table = Table(box=ROUNDED, show_header=True, border_style=ui.COLOR_PRIMARY, expand=True)
        table.add_column("ID", style=f"bold {ui.COLOR_PRIMARY}", justify="center", width=8)
        table.add_column("Timestamp & Note Entry", style="white")

        for i, note in enumerate(notes, 1):
            table.add_row(f"{i:02d}", note)

        ui.render_command_card("RECORDED NOTES ARCHIVE", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        pass
    return None


def print_history_list(history: List[str]) -> None:
    """Prints the user command history logs."""
    table = None
    display_history = []
    start_idx = 0
    i = 0
    cmd = ""
    try:
        if not history:
            print_info("No command history logs recorded.")
            return None

        table = Table(box=ROUNDED, show_header=True, border_style=ui.COLOR_PRIMARY, expand=True)
        table.add_column("Index", style=f"bold {ui.COLOR_PRIMARY}", justify="center", width=10)
        table.add_column("Command String", style="white")

        display_history = history[-15:]
        start_idx = max(1, len(history) - 14)
        for i, cmd in enumerate(display_history, start_idx):
            table.add_row(f"{i:03d}", cmd)

        ui.render_command_card("COMMAND EXECUTION HISTORY", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        pass
    return None


def print_todo_list(todos: List[Tuple[int, str]]) -> None:
    """Renders active tasks."""
    table = None
    task_id = 0
    task_desc = ""
    try:
        if not todos:
            print_success("No active todo tasks registered. Core operational database clear.")
            return None

        table = Table(box=ROUNDED, show_header=True, border_style=ui.COLOR_PRIMARY, expand=True)
        table.add_column("Task ID", style=f"bold {ui.COLOR_PRIMARY}", justify="center", width=10)
        table.add_column("Description", style="white")

        for task_id, task_desc in todos:
            table.add_row(f"{task_id:02d}", task_desc)

        ui.render_command_card("ACTIVE SYSTEM TODO LIST", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        pass
    return None


def print_facts_list(facts: List[str]) -> None:
    """Renders remembered facts."""
    table = None
    i = 0
    fact = ""
    try:
        if not facts:
            print_info("Zero records found in memory database cells.")
            return None

        table = Table(box=ROUNDED, show_header=True, border_style=ui.COLOR_PRIMARY, expand=True)
        table.add_column("Record", style=f"bold {ui.COLOR_PRIMARY}", justify="center", width=10)
        table.add_column("Fact Description", style="white")

        for i, fact in enumerate(facts, 1):
            table.add_row(f"{i:02d}", fact)

        ui.render_command_card("RETRIEVED INTEL MEMORY FACTS", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        pass
    return None


def print_files_list(files: List[Tuple[str, str, int]]) -> None:
    """Renders listed directory files."""
    table = None
    name = ""
    ftype = ""
    fsize = 0
    size_kb = 0
    size_str = ""
    try:
        if not files:
            print_info("No readable entities found in directory path.")
            return None

        table = Table(box=ROUNDED, show_header=True, border_style=ui.COLOR_PRIMARY, expand=True)
        table.add_column("Name", style=f"bold {ui.COLOR_SUCCESS}")
        table.add_column("Type", style=f"bold {ui.COLOR_PRIMARY}", width=12)
        table.add_column("Size (KB)", style="white", justify="right", width=16)

        for name, ftype, fsize in files:
            size_kb = fsize // 1024 if ftype == "File" else 0
            size_str = f"{size_kb} KB" if ftype == "File" else "-"
            table.add_row(name, ftype, size_str)

        ui.render_command_card("DIRECTORY CONTENT EXPLORER", table, border_style=ui.COLOR_PRIMARY)
    except Exception:
        pass
    return None


def print_security_check_card(posture: Dict[str, str]) -> None:
    """Displays OS system security check status metrics."""
    table = None
    fw_val = ""
    fw_style = ""
    av_val = ""
    av_style = ""
    try:
        table = Table(box=None, show_header=False, expand=True)
        table.add_column("Audit Parameter", style=f"bold {ui.COLOR_PRIMARY}", width=25)
        table.add_column("Value", style="bold white")

        table.add_row("User Privilege Level", posture.get("privilege_level", "Standard"))

        fw_val = posture.get("firewall_state", "Unknown")
        fw_style = (
            f"[bold {ui.COLOR_SUCCESS}]{fw_val}[/]"
            if "Active" in fw_val
            else f"[bold {ui.COLOR_DANGER}]{fw_val}[/]"
        )
        table.add_row("Windows Firewall State", fw_style)

        av_val = posture.get("antivirus_state", "Unknown")
        av_style = (
            f"[bold {ui.COLOR_SUCCESS}]{av_val}[/]"
            if "Active" in av_val
            else f"[bold {ui.COLOR_DANGER}]{av_val}[/]"
        )
        table.add_row("Antivirus Core Engine", av_style)

        ui.render_command_card(
            "AGENT-T SYSTEM SECURITY INTEGRITY POSTURE", table, border_style=ui.COLOR_DANGER
        )
    except Exception:
        pass
    return None


def print_file_content(filepath: str, content: str) -> None:
    """Renders standard file contents inside a beautiful card."""
    try:
        ui.render_command_card(
            f"FILE CELL CONTENTS: {filepath}", content, border_style=ui.COLOR_PRIMARY
        )
    except Exception:
        pass
    return None


def print_network_info(net_info: Dict[str, str]) -> None:
    """Renders hostname, local IP, and diagnostic ipconfig info."""
    details = ""
    content = ""
    try:
        details = "\n".join(net_info.get("raw_details", "").split("\n")[:18])
        content = (
            f"Host Endpoint Name : [bold white]{net_info.get('hostname', 'Unknown')}[/]\n"
            f"Gateway Connection : [bold white]{net_info.get('local_ip', 'Unknown')}[/]\n\n"
            f"[dim white]{details}[/]"
        )
        ui.render_command_card(
            "INTEGRATED NETWORK ADAPTER PORT DIAGNOSTICS", content, border_style=ui.COLOR_PRIMARY
        )
    except Exception:
        pass
    return None


def print_user_profile(username: str, codename: str, first_boot: str, activations: int) -> None:
    """Renders operator credentials in a dashboard console style."""
    table = None
    try:
        table = Table(box=None, show_header=False, expand=True)
        table.add_column("Parameter", style=f"bold {ui.COLOR_PRIMARY}", width=20)
        table.add_column("Value", style="bold white")
        table.add_row("User Identity", username)
        table.add_row("Access Codename", codename)
        table.add_row("First Boot Date", first_boot)
        table.add_row("Activation Count", f"{activations} cycles")

        ui.render_command_card(
            "VERIFIED OPERATOR CREDENTIALS", table, border_style=ui.COLOR_SUCCESS
        )
    except Exception:
        pass
    return None


def print_news_feed(headlines: List[str]) -> None:
    """Renders incoming news feed topics."""
    content = ""
    try:
        content = "\n".join(headlines)
        ui.render_command_card(
            "AGENT-T INTEGRATED RSS NEWS NETWORK", content, border_style=ui.COLOR_PRIMARY
        )
    except Exception:
        pass
    return None


def print_identity_card(identity: str) -> None:
    """Renders AGENT-T OS Identity statement."""
    content = ""
    try:
        content = f"[bold white]{identity}[/]"
        ui.render_command_card(
            "AGENT-T HARDWARE CORE SPECIFICATIONS", content, border_style=ui.COLOR_INFO
        )
    except Exception:
        pass
    return None


def print_ai_response(query: str, ai_response: str) -> None:
    """Renders the dynamic response from Gemini AI."""
    content = ""
    try:
        content = f"[bold white]{ai_response}[/]"
        ui.render_command_card(
            f"GEMINI NEURAL COGNITIVE QUERY: {query}", content, border_style=ui.COLOR_INFO
        )
    except Exception:
        pass
    return None


def print_system_warning(reason: str, recommendation: str, status: str = "Recovered") -> None:
    """Prints a styled system exception or warning card."""
    try:
        ui.render_exception_panel(reason, recommendation, status)
    except Exception:
        pass
    return None


def console_input(prompt_str: str) -> str:
    """
    Custom console input reader that supports text commands, manual voice triggers
    (V key pressed as first character), and background wake word detection interrupts.
    Kept for fallback compatibility — not used when LiveManager is active.
    """
    manager = None
    ch = ""
    user_input = ""

    try:
        if console is not None:
            console.print(prompt_str, end="")
        else:
            print(prompt_str, end="")
    except Exception:
        try:
            print(prompt_str, end="")
        except Exception:
            pass

    try:
        from modules import voice
        manager = voice.get_manager()
    except Exception:
        manager = None

    if manager is not None and not getattr(manager, "disabled", True):
        try:
            manager.wake_word_triggered = False
            manager.resume_background_listening()
        except Exception:
            pass

    try:
        import msvcrt
        while True:
            if manager is not None and not getattr(manager, "disabled", True) and getattr(
                manager, "wake_word_triggered", False
            ):
                try:
                    manager.pause_background_listening()
                except Exception:
                    pass
                return "__voice__"

            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ord(ch) == 27:
                    if manager is not None and not getattr(manager, "disabled", True):
                        try:
                            manager.pause_background_listening()
                        except Exception:
                            pass
                    return "__cancel__"
                elif ch == "v" or ch == "V":
                    if manager is not None and not getattr(manager, "disabled", True):
                        try:
                            manager.pause_background_listening()
                        except Exception:
                            pass
                    return "__voice__"
                else:
                    msvcrt.ungetwch(ch)
                    if manager is not None and not getattr(manager, "disabled", True):
                        try:
                            manager.pause_background_listening()
                        except Exception:
                            pass
                    try:
                        user_input = input()
                    except (KeyboardInterrupt, EOFError):
                        user_input = "__cancel__"
                    return user_input
            time.sleep(0.02)
    except Exception:
        if manager is not None and not getattr(manager, "disabled", True):
            try:
                manager.pause_background_listening()
            except Exception:
                pass
        try:
            user_input = input()
        except (KeyboardInterrupt, EOFError):
            user_input = "__cancel__"
        return user_input
