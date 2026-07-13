"""
AGENT-T OS UI Panels.
Formats static Welcome pages, logo banners, categorized command grids,
interactive prompts, and operator console viewport logs.
"""

from typing import List, Any
from datetime import datetime
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.box import ROUNDED
import pyfiglet

# Styling constants matching the core design system
COLOR_PRIMARY = "#00F5FF"
COLOR_ACCENT = "#1F51FF"
COLOR_SECONDARY = "#FFFFFF"
COLOR_SUCCESS = "#39FF14"
COLOR_WARNING = "#FFBF00"
COLOR_DANGER = "#FF3131"
COLOR_INFO = "#BD00FF"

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
            "/_/  |_\\____/_____/_/ |_/ /_/     /_/     "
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

def format_console_line(line: str) -> str:
    """Formats raw print messages into a clean `LABEL    │ MESSAGE` console layout, supporting multiline strings."""
    try:
        if not line:
            return ""
            
        # If it's a multiline string, process each line individually
        if "\n" in line:
            formatted_lines = [format_console_line(l) for l in line.split("\n")]
            return "\n".join(formatted_lines)
            
        clean = line.strip()
        if not clean:
            return ""
            
        # If it already contains the vertical separator '│', leave it alone
        if "│" in clean:
            return clean
            
        # Parse standard system patterns from core prints and rewrite them
        # Info: [bold #00F5FF]⚙ SYSTEM[/] [dim white]»[/] [white]message[/]
        if "⚙ SYSTEM" in clean or "[SYSTEM]" in clean:
            content = clean
            for separator in ["»", "[SYSTEM]", "⚙ SYSTEM"]:
                if separator in content:
                    parts = content.split(separator, 1)
                    content = parts[1].strip()
            return f"[bold white]SYSTEM   [/][#1F51FF]│[/] [bright_white]{content}[/]"
            
        # Success: [bold #39FF14]✔ STATUS[/] [dim white]»[/] [white]message[/]
        if "✔ STATUS" in clean or "[STATUS]" in clean:
            content = clean
            for separator in ["»", "[STATUS]", "✔ STATUS"]:
                if separator in content:
                    parts = content.split(separator, 1)
                    content = parts[1].strip()
            return f"[bold green]STATUS   [/][#1F51FF]│[/] [bright_white]{content}[/]"
            
        # Warning: [bold #FFBF00]⚠ WARNING[/] [dim white]»[/] [#FFBF00]message[/]
        if "⚠ WARNING" in clean or "[WARNING]" in clean:
            content = clean
            for separator in ["»", "[WARNING]", "⚠ WARNING"]:
                if separator in content:
                    parts = content.split(separator, 1)
                    content = parts[1].strip()
            return f"[bold yellow]WARNING  [/][#1F51FF]│[/] [bright_white]{content}[/]"
            
        # Fault: [bold #FF3131]✖ FAULT  [/] [dim white]»[/] [#FF3131]message[/]
        if "✖ FAULT" in clean or "[FAULT]" in clean:
            content = clean
            for separator in ["»", "[FAULT]", "✖ FAULT", "✖ FAULT  "]:
                if separator in content:
                    parts = content.split(separator, 1)
                    content = parts[1].strip()
            return f"[bold red]FAULT    [/][#1F51FF]│[/] [bright_white]{content}[/]"
            
        # Fallback body: Align without explicit label
        return f"         [#1F51FF]│[/] [bright_white]{clean}[/]"
    except Exception:
        return f"         [#1F51FF]│[/] [bright_white]{line}[/]"

class HeaderPanel(Panel):
    """Renders the fixed top status header panel with a 9-column layout."""
    def __init__(self, uptime: str = "00:00:00", username: str = "Operator"):
        super().__init__(
            Text(""),
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            expand=True,
            padding=(0, 2)
        )
        self.update_values(uptime, username)
        
    def update_values(self, uptime: str, username: str) -> None:
        try:
            time_str = datetime.now().strftime("%B %d, %Y %I:%M:%S %p")
            
            table = Table(box=None, show_header=False, expand=True, padding=(0, 0))
            table.add_column("logo", justify="center", ratio=4)
            table.add_column("sep1", justify="center", ratio=1)
            table.add_column("operator", justify="center", ratio=4)
            table.add_column("sep2", justify="center", ratio=1)
            table.add_column("uptime", justify="center", ratio=4)
            table.add_column("sep3", justify="center", ratio=1)
            table.add_column("clock", justify="center", ratio=5)
            table.add_column("sep4", justify="center", ratio=1)
            table.add_column("status", justify="center", ratio=4)
            
            table.add_row(
                f"[bold cyan]AGENT-T INTELLIGENCE OS[/]",
                f"[#1F51FF]│[/]",
                f"[bold white]OPERATOR:[/] [bright_white]{username.upper()}[/]",
                f"[#1F51FF]│[/]",
                f"[bold white]UPTIME:[/] [bright_white]{uptime}[/]",
                f"[#1F51FF]│[/]",
                f"[bright_white]{time_str.upper()}[/]",
                f"[#1F51FF]│[/]",
                f"[bold green]◉ CORE ONLINE[/]"
            )
            self.renderable = table
        except Exception:
            self.renderable = Text("AGENT-T INTELLIGENCE OS | CORE ONLINE")

get_header_panel = HeaderPanel


class DirectoryPanel(Panel):
    """Assembles the compact command lookup directory inside a clean table."""
    def __init__(self) -> None:
        table = Table(
            box=None,
            show_header=True,
            expand=True,
            header_style="bold white",
            padding=(0, 1)
        )
        table.add_column("Command", style="bold cyan", width=12, no_wrap=True)
        table.add_column("Description", style="bright_white")
        
        try:
            table.add_row("status", "System diagnostics")
            table.add_row("battery", "Power status")
            table.add_row("scan ports", "Local TCP scan")
            table.add_row("weather", "Weather report")
            table.add_row("time/date", "Clock / Calendar")
            table.add_row("system info", "Specs and OS specs")
            table.add_row("open chrome", "Launch browser")
            table.add_row("create note", "Write text note")
            table.add_row("todo list", "Tasks database")
            table.add_row("network info", "IP diagnostics")
            table.add_row("voice", "Enable voice mode")
            table.add_row("clear", "Reset viewport")
            table.add_row("exit", "Shutdown OS")
        except Exception:
            pass
            
        super().__init__(
            table,
            title="[bold cyan] COMMAND DIRECTORY [/]",
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            expand=True,
            padding=(0, 2)
        )

get_capabilities_panel = DirectoryPanel


class ConsolePanel(Panel):
    """Formats the scrollable command history and execution output log viewport."""
    def __init__(self, messages: List[Any]) -> None:
        super().__init__(
            Group(),
            title="[bold cyan] OPERATOR CONSOLE LOG [/]",
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            expand=True,
            padding=(0, 2)
        )
        self.update_values(messages)
        
    def update_values(self, messages: List[Any]) -> None:
        renderables = []
        line = None
        
        try:
            # Take last 12 entries to prevent vertical viewport overflow
            display_lines = messages[-12:]
            for line in display_lines:
                if isinstance(line, str):
                    try:
                        formatted = format_console_line(line)
                        renderables.append(Text.from_markup(formatted))
                    except Exception:
                        renderables.append(Text(line))
                else:
                    renderables.append(line)
        except Exception:
            pass
            
        self.renderable = Group(*renderables)

get_console_panel = ConsolePanel


class InputPanel(Panel):
    """Formats the interactive prompt bottom panel based on state."""
    def __init__(self, input_buffer: str = "", prompt_state: str = "default") -> None:
        super().__init__(
            Text(""),
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            expand=True,
            padding=(0, 2)
        )
        self.update_values(input_buffer, prompt_state)
        
    def update_values(self, input_buffer: str, prompt_state: str) -> None:
        prompt_text = None
        
        try:
            if prompt_state == "listening":
                prompt_text = Text.from_markup(
                    f"[bold white]LISTENING [/][bold {COLOR_PRIMARY}]►[/] [bold green]Speak your directive...[/] [dim gray](Press ESC to cancel / fallback to text)[/]"
                )
            elif prompt_state == "thinking":
                prompt_text = Text.from_markup(
                    f"[bold white]THINKING  [/][bold {COLOR_PRIMARY}]►[/] [dim gray]Analyzing audio waveforms and routing intents...[/]"
                )
            elif prompt_state == "speaking":
                prompt_text = Text.from_markup(
                    f"[bold white]SPEAKING  [/][bold {COLOR_PRIMARY}]►[/] [bright_white]{input_buffer}[/]"
                )
            else:
                # Default keyboard input state
                prompt_text = Text.from_markup(
                    f"[bold white]AGENT-T   [/][bold {COLOR_PRIMARY}]►[/] [bright_white]{input_buffer}[/]█"
                )
        except Exception:
            prompt_text = Text("AGENT-T   ► ")
            
        self.renderable = prompt_text

get_footer_panel = InputPanel
