"""
UI Component module for AGENT-T.
Handles design systems, colors, animations, borders, progress loading,
Welcome screens, and structural layouts for a cinematic sci-fi experience.
Includes compatibility routing to the new split-layout rendering engine.

Architecture contract:
  - render_command_card() and render_exception_panel() write to app_state.console_buffer.
  - Pre-boot rendering functions (boot sequence, welcome screen) still use direct
    console.print() — they run before LiveManager starts.
  - No direct console.print() calls are made when the Live dashboard is active.
"""

import time
import platform
from datetime import datetime
from typing import Dict, Any

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.align import Align
    from rich.box import ROUNDED
    from rich.live import Live
    from rich.columns import Columns
except Exception:
    pass

try:
    import pyfiglet
except Exception:
    pass

# Styling Constants
COLOR_PRIMARY = "#00F5FF"
COLOR_ACCENT = "#1F51FF"
COLOR_SECONDARY = "#FFFFFF"
COLOR_SUCCESS = "#39FF14"
COLOR_WARNING = "#FFBF00"
COLOR_DANGER = "#FF3131"
COLOR_INFO = "#BD00FF"
COLOR_BG = "#000000"

STYLE_PRIMARY = f"bold {COLOR_PRIMARY}"
STYLE_ACCENT = f"bold {COLOR_ACCENT}"
STYLE_SECONDARY = f"white"
STYLE_SUCCESS = f"bold {COLOR_SUCCESS}"
STYLE_WARNING = f"bold {COLOR_WARNING}"
STYLE_DANGER = f"bold {COLOR_DANGER}"
STYLE_INFO = f"bold {COLOR_INFO}"

console = None
try:
    console = Console()
except Exception:
    pass

def get_logo_text() -> str:
    """Generates the AGENT-T logo in slant font."""
    logo = ""
    try:
        logo = pyfiglet.figlet_format("AGENT - T", font="slant")
    except Exception:
        logo = (
            "    ___   _____________   ________  ______\n"
            "   /   | / ____/ ____/ | / /_  __/ /_  __/\n"
            "  / /| |/ / __/ __/ /  |/ / / /_____/ /   \n"
            " / ___ / /_/ / /___/ /|  / / /_____/ /    \n"
            "/_/  |_/____/_____/_/ |_/ /_/     /_/     "
        )
    return logo

def get_colored_logo() -> str:
    """Applies a beautiful Cyan/Purple vertical gradient to the pyfiglet logo lines."""
    logo = ""
    lines = []
    colored_lines = []
    colors = []
    idx = 0
    line = ""
    color = ""
    
    try:
        logo = get_logo_text()
        lines = logo.split("\n")
        colors = [COLOR_PRIMARY, COLOR_ACCENT, COLOR_INFO]
        for idx, line in enumerate(lines):
            if line.strip():
                color = colors[idx % len(colors)]
                colored_lines.append(f"[{color}]{line}[/]")
            else:
                colored_lines.append(line)
    except Exception:
        colored_lines = [logo]
        
    return "\n".join(colored_lines)

def render_boot_sequence() -> None:
    """Renders the cinematic AGENT-T boot animation (run sequentially at startup)."""
    logo_markup = ""
    boot_phases = []
    header = ""
    steps = 0
    delay = 0.0
    i = 0
    pct = 0
    phase_idx = 0
    phase_text = ""
    filled_len = 0
    empty_len = 0
    bar = ""
    content = None
    aligned_content = None
    
    try:
        from ui import get_live_manager
        if get_live_manager() is not None:
            return None
            
        logo_markup = get_colored_logo()
        boot_phases = [
            "Loading Neural Intelligence...",
            "Establishing Cognitive Pathways...",
            "Calibrating Quantum Registers...",
            "Synchronizing Database Schemas...",
            "Initializing Security Firewalls...",
            "Activating Speech Synthesis Matrices...",
            "System Verification Complete."
        ]
        header = (
            f"[bold {COLOR_PRIMARY}]"
            "══════════════════════════════════════════════════════════════\n"
            f"{logo_markup}\n\n"
            "                   AGENT-T OPERATING SYSTEM\n"
            "         Autonomous General Executive Neural Technology\n"
            "══════════════════════════════════════════════════════════════\n\n"
            f"                     [bold {COLOR_SUCCESS}]◉ AI CORE ONLINE[/]\n"
            f"                  [dim white]Think • Learn • Execute[/]\n"
            f"[/]"
        )
        steps = 40
        delay = 0.05
        
        with Live(auto_refresh=False) as live:
            for i in range(steps + 1):
                pct = int((i / steps) * 100)
                phase_idx = min(i // (steps // len(boot_phases) + 1), len(boot_phases) - 1)
                phase_text = boot_phases[phase_idx]
                filled_len = int((pct / 100) * 38)
                empty_len = 38 - filled_len
                bar = f"[bold {COLOR_PRIMARY}]" + "█" * filled_len + f"[/][#1a1a1a]" + "░" * empty_len + "[/]"
                content = Text.from_markup(
                    f"{header}\n"
                    f"[bold {COLOR_PRIMARY}]──────────────────────────────────────────────────────────────[/]\n\n"
                    f" [white]{phase_text}[/]\n\n"
                    f"  {bar} [bold {COLOR_PRIMARY}]{pct}%[/]\n\n"
                    f"[bold {COLOR_PRIMARY}]──────────────────────────────────────────────────────────────[/]"
                )
                aligned_content = Align.center(content)
                live.update(aligned_content, refresh=True)
                time.sleep(delay)
    except Exception:
        # Fallback to simple prints if Live console fails
        try:
            print("AGENT-T OS Boot Sequence Completed.")
        except Exception:
            pass
    return None

def render_module_initialization() -> None:
    """Elegantly checkmarks each modules with a typing feel (sequential startup fallback)."""
    modules = []
    m = ""
    try:
        from ui import get_live_manager
        if get_live_manager() is not None:
            return None
            
        modules = [
            "Neural Engine Core",
            "Memory Matrix Cells",
            "AI Generative Core",
            "Security Firewall Matrix",
            "Voice Synthesizer Mode",
            "SQLite Database Interface",
            "Network Adapters Layer"
        ]
        if console is not None:
            console.print()
            for m in modules:
                time.sleep(0.18)
                console.print(f"   [bold {COLOR_SUCCESS}]✓[/] [bold white]{m}[/]")
            console.print()
        else:
            print()
            for m in modules:
                time.sleep(0.18)
                print(f"   ✓ {m}")
            print()
    except Exception:
        pass
    return None

def render_welcome_screen(username: str, quote: str) -> None:
    """Renders welcome operator profile (sequential startup fallback)."""
    time_str = ""
    date_str = ""
    welcome_content = ""
    panel = None
    try:
        from ui import get_live_manager
        if get_live_manager() is not None:
            return None
            
        time_str = datetime.now().strftime("%I:%M:%S %p")
        date_str = datetime.now().strftime("%A, %B %d, %Y")
        
        welcome_content = (
            f"\n"
            f"   [bold {COLOR_PRIMARY}]Welcome back,[/]\n"
            f"   [bold white]{username}[/]\n\n"
            f"   [dim white]AGENT-T Intelligence Framework Online[/]\n\n"
            f"   [bold {COLOR_ACCENT}]CURRENT TIME:[/] [white]{time_str}[/]\n"
            f"   [bold {COLOR_ACCENT}]TODAY'S DATE:[/] [white]{date_str}[/]\n\n"
            f"   [bold {COLOR_INFO}]DIRECTIVE Quote:[/] [italic white]\"{quote}\"[/]\n"
        )
        
        panel = Panel(
            welcome_content,
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            width=58,
            title=f"[bold {COLOR_PRIMARY}] USER SESSION VERIFIED [/]"
        )
        
        if console is not None:
            console.print(Align.center(panel))
            console.print()
        else:
            print(f"Welcome back, {username}!")
            print(f"Today is {date_str}, {time_str}")
            print(f"Directive Quote: \"{quote}\"")
    except Exception:
        # Fallback to standard prints
        try:
            print(f"Welcome back, {username}!")
            print(f"Directive: \"{quote}\"")
        except Exception:
            pass
    return None

def render_dashboard_layout(
    telemetry: Dict[str, Any], 
    session_uptime: str, 
    user_name: str
) -> None:
    """Sequential dashboard printing (degraded command output log mode)."""
    status_table = None
    internet_status = ""
    internet_text = ""
    agent_panel = None
    mission_table = None
    mission_panel = None
    
    try:
        # If live manager is active, dashboard metrics update inside the left panel layout instead of printing raw layouts
        from ui import get_live_manager
        if get_live_manager() is not None:
            return None
            
        status_table = Table(box=None, show_header=False, expand=True)
        status_table.add_column("Metric", style=f"bold {COLOR_PRIMARY}", width=16)
        status_table.add_column("Indicator", style="bold white")
        
        internet_status = telemetry.get("internet_status", "CONNECTED")
        internet_text = f"[bold {COLOR_SUCCESS}]● ONLINE[/]" if internet_status == "CONNECTED" else f"[bold {COLOR_DANGER}]● OFFLINE[/]"
        
        status_table.add_row("AI CORE", f"[bold {COLOR_SUCCESS}]● ONLINE[/]")
        status_table.add_row("MEMORY", f"[bold {COLOR_SUCCESS}]● ACTIVE[/]")
        status_table.add_row("VOICE", f"[bold {COLOR_SUCCESS}]● READY[/]")
        status_table.add_row("SECURITY", f"[bold {COLOR_SUCCESS}]● ENABLED[/]")
        status_table.add_row("DATABASE", f"[bold {COLOR_SUCCESS}]● CONNECTED[/]")
        status_table.add_row("INTERNET", internet_text)
        status_table.add_row("VERSION", f"[bold white]4.0[/]")
        status_table.add_row("USER", f"[bold white]{user_name}[/]")
        status_table.add_row("SESSION", f"[bold {COLOR_INFO}]{session_uptime}[/]")
        
        agent_panel = Panel(
            status_table,
            title=f"[bold {COLOR_PRIMARY}] AGENT STATUS [/]",
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            width=38
        )
        
        mission_table = Table(box=None, show_header=False, expand=True)
        mission_table.add_column("Objective", style=f"bold {COLOR_ACCENT}", width=16)
        mission_table.add_column("Detail", style="bold white")
        
        mission_table.add_row("Focus Level", f"[bold {COLOR_SUCCESS}]HIGH[/]")
        mission_table.add_row("System Health", f"[bold {COLOR_SUCCESS}]OPTIMAL[/]")
        mission_table.add_row("Threat Level", f"[bold {COLOR_PRIMARY}]LOW[/]")
        mission_table.add_row("Next Objective", f"[bold {COLOR_PRIMARY}]Awaiting User Command[/]")
        
        mission_panel = Panel(
            mission_table,
            title=f"[bold {COLOR_ACCENT}] MISSION STATUS [/]",
            border_style=COLOR_ACCENT,
            box=ROUNDED,
            width=38
        )
        
        if console is not None:
            console.print(Align.center(Columns([agent_panel, mission_panel], equal=True)))
            console.print()
        else:
            print("=== AGENT STATUS ===")
            print(f"User: {user_name} | Session: {session_uptime}")
    except Exception:
        # Fallback to simple print status
        try:
            print("=== AGENT STATUS ===")
            print(f"User: {user_name} | Session: {session_uptime}")
        except Exception:
            pass
    return None

def render_bottom_status_bar(telemetry: Dict[str, Any]) -> None:
    """Renders bottom status bar (bypassed when Live dashboard layout updates in-place)."""
    cpu = ""
    ram = ""
    battery = ""
    battery_desc = ""
    internet_status = ""
    net_text = ""
    py_version = ""
    bar_str = ""
    divider = ""
    
    try:
        # Skip printing status bar if LiveManager handles header status updates
        from ui import get_live_manager
        if get_live_manager() is not None:
            return None
            
        cpu = telemetry.get("cpu_usage", "0.0%")
        ram = telemetry.get("ram_usage", "0.0%")
        battery = telemetry.get("battery", "100%")
        battery_desc = telemetry.get("battery_desc", "AC Power")
        internet_status = telemetry.get("internet_status", "CONNECTED")
        
        net_text = "Connected" if internet_status == "CONNECTED" else "Disconnected"
        py_version = platform.python_version()
        
        bar_str = (
            f"[bold {COLOR_ACCENT}]CPU[/] {cpu}  [bold {COLOR_ACCENT}]│[/] "
            f"[bold {COLOR_ACCENT}]RAM[/] {ram}  [bold {COLOR_ACCENT}]│[/] "
            f"[bold {COLOR_ACCENT}]Battery[/] {battery} ({battery_desc})  [bold {COLOR_ACCENT}]│[/] "
            f"[bold {COLOR_ACCENT}]Internet[/] [bold {COLOR_SUCCESS}]{net_text}[/]  [bold {COLOR_ACCENT}]│[/] "
            f"[bold {COLOR_ACCENT}]Python[/] {py_version}"
        )
        divider = f"[bold {COLOR_ACCENT}]" + "─" * 76 + "[/]"
        
        if console is not None:
            console.print(divider)
            console.print(f" {bar_str}")
            console.print(divider)
        else:
            print("-" * 76)
            print(f" CPU {cpu} | RAM {ram} | Battery {battery} | Internet {net_text} | Python {py_version}")
            print("-" * 76)
    except Exception:
        pass
    return None

def get_prompt_string(username: str) -> str:
    """Returns sequential layout fallback command prompt string."""
    prompt_str = ""
    try:
        prompt_str = (
            f"[bold {COLOR_PRIMARY}]╭───────────────────────────────╮[/]\n"
            f"[bold {COLOR_PRIMARY}]│[/] [bold {COLOR_SECONDARY}]AGENT-T AI[/]\n"
            f"[bold {COLOR_PRIMARY}]╰─► [/]"
        )
    except Exception:
        prompt_str = "AGENT-T AI > "
    return prompt_str

def render_command_card(title: str, content: Any, border_style: str = COLOR_PRIMARY) -> None:
    """
    Routes command output to the correct destination.

    If the LiveManager is active:
        - Stores the Panel object directly into app_state.console_buffer.
        - ConsolePanel.update_values() handles Rich renderables via its else-branch.
        - Triggers an immediate renderer refresh.
    Otherwise (pre-boot / fallback):
        - Prints directly to the Rich Console.
    """
    panel = None
    try:
        panel = Panel(
            content,
            title=f"[bold white] {title.upper()} [/]",
            border_style=border_style,
            box=ROUNDED,
            expand=False,
            width=78
        )
    except Exception:
        panel = None

    try:
        from ui import get_live_manager
        manager = get_live_manager()

        if manager is not None and manager.running:
            # Store the Panel object directly — do NOT render to ANSI string.
            # ConsolePanel.update_values() appends non-strings directly to its Group.
            target = panel if panel is not None else f"=== {title.upper()} ===\n{content}"
            try:
                from ui.state import app_state as _state
                if _state is not None:
                    _state.console_buffer.append(target)
                    try:
                        manager.renderer.render()
                    except Exception:
                        pass
                    return None
            except Exception:
                pass
            # Fallback: use legacy append path
            manager.append_markup_line(target)
            return None
    except Exception:
        pass

    # Pre-boot / no live manager — direct console output
    if console is not None and panel is not None:
        try:
            console.print(panel)
            console.print()
        except Exception:
            try:
                print(f"=== {title.upper()} ===\n{content}")
            except Exception:
                pass
    else:
        try:
            print(f"=== {title.upper()} ===")
            print(content)
            print("=======================")
        except Exception:
            pass
    return None

def render_help_screen() -> None:
    """Renders categorized command panels — routed to ConsoleBuffer when LiveManager is active."""
    col_panels = []
    t_sys = None
    t_prod = None
    t_ai = None
    t_sec = None

    try:
        t_sys = Table(show_header=True, header_style=f"bold {COLOR_PRIMARY}", box=None, expand=True)
        t_sys.add_column("Command", style=f"bold {COLOR_SUCCESS}")
        t_sys.add_column("Desc", style="white")
        t_sys.add_row("time", "Clock reading")
        t_sys.add_row("date", "Calendar date")
        t_sys.add_row("status", "Core diagnostics")
        t_sys.add_row("battery", "Power levels")
        t_sys.add_row("system info", "Specs / OS")
        t_sys.add_row("clear", "Reset terminal")
        t_sys.add_row("exit", "Logoff system")
        col_panels.append(Panel(t_sys, title=f"[bold {COLOR_INFO}]SYSTEM[/]", border_style=COLOR_PRIMARY, width=38))

        t_prod = Table(show_header=True, header_style=f"bold {COLOR_PRIMARY}", box=None, expand=True)
        t_prod.add_column("Command", style=f"bold {COLOR_SUCCESS}")
        t_prod.add_column("Desc", style="white")
        t_prod.add_row("open chrome", "Launch Chrome")
        t_prod.add_row("open notepad", "Launch Notepad")
        t_prod.add_row("open calculator", "Launch Calc")
        t_prod.add_row("create note", "Write a note")
        t_prod.add_row("read note", "Read notes log")
        t_prod.add_row("history", "Command log")
        t_prod.add_row("todo list", "Tasks database")
        col_panels.append(Panel(t_prod, title=f"[bold {COLOR_INFO}]APPLICATIONS[/]", border_style=COLOR_PRIMARY, width=38))

        t_ai = Table(show_header=True, header_style=f"bold {COLOR_PRIMARY}", box=None, expand=True)
        t_ai.add_column("Command", style=f"bold {COLOR_SUCCESS}")
        t_ai.add_column("Desc", style="white")
        t_ai.add_row("who are you", "OS specs")
        t_ai.add_row("who am i", "User credentials")
        t_ai.add_row("motivate me", "AI motivation")
        t_ai.add_row("quote", "Inspirational quote")
        t_ai.add_row("remember <fact>", "Log fact in DB")
        t_ai.add_row("recall", "Query facts list")
        t_ai.add_row("search <query>", "Google search query")
        col_panels.append(Panel(t_ai, title=f"[bold {COLOR_INFO}]AI & WEB[/]", border_style=COLOR_PRIMARY, width=38))

        t_sec = Table(show_header=True, header_style=f"bold {COLOR_PRIMARY}", box=None, expand=True)
        t_sec.add_column("Command", style=f"bold {COLOR_SUCCESS}")
        t_sec.add_column("Desc", style="white")
        t_sec.add_row("scan ports", "Scan local ports")
        t_sec.add_row("network info", "IP diagnostics")
        t_sec.add_row("security check", "Security audit")
        t_sec.add_row("list files", "Explore directory")
        t_sec.add_row("read file <path>", "Open file contents")
        t_sec.add_row("create file <p> <c>", "Save file to disk")
        col_panels.append(Panel(t_sec, title=f"[bold {COLOR_INFO}]SECURITY & FILES[/]", border_style=COLOR_PRIMARY, width=38))

        # ── Route to the correct output destination ────────────────────────────
        try:
            from ui import get_live_manager
            manager = get_live_manager()

            if manager is not None and manager.running:
                # Store the two Columns renderables directly into app_state.console_buffer.
                # They will be rendered by ConsolePanel.update_values() via its
                # else-branch (non-string renderables are appended to Group as-is).
                # This ensures the help content survives every telemetry refresh.
                from ui.state import app_state as _state
                if _state is not None:
                    _state.console_buffer.append(Columns(col_panels[:2], equal=True))
                    _state.console_buffer.append(Columns(col_panels[2:], equal=True))
                    try:
                        manager.renderer.render()
                    except Exception:
                        pass
                    return None
        except Exception:
            pass

        # Pre-boot / no live manager — direct console output
        if console is not None:
            console.print(Align.center(Columns(col_panels[:2], equal=True)))
            console.print(Align.center(Columns(col_panels[2:], equal=True)))
            console.print()
        else:
            print("System Commands: time, date, status, battery, system info, clear, exit")
            print("Applications: open chrome, open notepad, open calculator, create note, read note, history, todo list")
            print("AI & Web: who are you, who am i, motivate me, quote, remember <fact>, recall, search <query>")
            print("Security & Files: scan ports, network info, security check, list files, read file <path>, create file <path> <content>")
    except Exception:
        try:
            print("System Commands: time, date, status, battery, system info, clear, exit")
            print("Applications: open chrome, open notepad, open calculator, create note, read note, history, todo list")
            print("AI & Web: who are you, who am i, motivate me, quote, remember <fact>, recall, search <query>")
            print("Security & Files: scan ports, network info, security check, list files, read file <path>, create file <path> <content>")
        except Exception:
            pass
    return None

def render_exception_panel(reason: str, recommendation: str, status: str = "Recovered") -> None:
    """Routes system warnings to app_state.console_buffer or printed fallback."""
    warning_markup = ""
    try:
        from ui import get_live_manager
        manager = get_live_manager()

        if manager is not None and manager.running:
            warning_markup = (
                f"[bold {COLOR_DANGER}]WARNING  [/][#1F51FF]│[/] "
                f"[bold white]{reason}[/] "
                f"[dim white]— {recommendation} ({status})[/]"
            )
            try:
                from ui.state import app_state as _state
                if _state is not None:
                    _state.console_buffer.append(warning_markup)
                    try:
                        manager.renderer.render()
                    except Exception:
                        pass
                    return None
            except Exception:
                pass
            manager.append_markup_line(warning_markup)
            return None

        # Pre-boot / no live manager — direct console output
        warning_markup = (
            f"\n"
            f"   [bold {COLOR_DANGER}]⚠ AGENT-T SYSTEM WARNING[/]\n\n"
            f"   [bold {COLOR_PRIMARY}]Reason:[/] [white]{reason}[/]\n"
            f"   [bold {COLOR_PRIMARY}]Recommendation:[/] [white]{recommendation}[/]\n"
            f"   [bold {COLOR_PRIMARY}]Status:[/] [bold {COLOR_SUCCESS}]{status}[/]\n"
        )
        panel = Panel(
            warning_markup,
            border_style=COLOR_DANGER,
            box=ROUNDED,
            width=78,
            title=f"[bold {COLOR_DANGER}] SYSTEM INTEGRITY WARNING [/]"
        )
        if console is not None:
            console.print(Align.center(panel))
            console.print()
        else:
            print(f"[WARNING] {reason} | Rec: {recommendation} | Status: {status}")
    except Exception:
        try:
            print(f"[WARNING] {reason} | Rec: {recommendation} | Status: {status}")
        except Exception:
            pass
    return None
