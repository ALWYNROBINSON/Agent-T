"""
AGENT-T OS UI Dashboard.
Formats live system telemetry indicators (CPU, RAM, Battery, Network status).
"""

import platform
from typing import Dict, Any
from rich.panel import Panel
from rich.table import Table
from rich.box import ROUNDED

# Styling constants matching the core design system
COLOR_PRIMARY = "#00F5FF"
COLOR_ACCENT = "#1F51FF"
COLOR_SECONDARY = "#FFFFFF"
COLOR_SUCCESS = "#39FF14"
COLOR_WARNING = "#FFBF00"
COLOR_DANGER = "#FF3131"
COLOR_INFO = "#BD00FF"

def make_neon_bar(percentage_str: str, width: int = 10) -> str:
    """Generates a sci-fi progress bar with color thresholds matching allowed palette."""
    pct = 0
    filled_len = 0
    empty_len = 0
    color = "green"
    
    try:
        pct = int(float(percentage_str.replace("%", "").strip()))
    except Exception:
        pct = 0
        
    if pct > 85:
        color = "red"
    elif pct > 60:
        color = "yellow"
    else:
        color = "green"
        
    try:
        filled_len = int((pct / 100) * width)
        empty_len = width - filled_len
        bar = f"[{color}]" + "█" * filled_len + f"[/][dim gray]" + "░" * empty_len + "[/]"
        return f"{bar} [bright_white]{pct:>3}%[/]"
    except Exception:
        return "[dim gray]░░░░░░░░░░[/] [bright_white]  0%[/]"

class TelemetryPanel(Panel):
    """Assembles the dynamic telemetry status dashboard inside a rounded Panel."""
    def __init__(self, telemetry_data: Dict[str, Any] = None) -> None:
        table = Table(box=None, show_header=False, expand=True)
        table.add_column("Metric", style="bold white", width=14)
        table.add_column("Indicator", style="bold white")
        super().__init__(
            table,
            title="[bold cyan] SYSTEM TELEMETRY [/]",
            border_style=COLOR_PRIMARY,
            box=ROUNDED,
            expand=True,
            padding=(0, 2)
        )
        if telemetry_data:
            self.update_values(telemetry_data)
            
    def update_values(self, telemetry: Dict[str, Any]) -> None:
        try:
            status_table = Table(box=None, show_header=False, expand=True)
            status_table.add_column("Metric", style="bold white", width=14)
            status_table.add_column("Indicator", style="bold white")
            
            # CPU & RAM neon bars
            cpu_str = telemetry.get("cpu_usage", "0%")
            ram_str = telemetry.get("ram_usage", "0%")
            status_table.add_row("CPU LOAD", make_neon_bar(cpu_str))
            status_table.add_row("RAM MEM", make_neon_bar(ram_str))
            
            # Connection
            internet_status = telemetry.get("internet_status", "DISCONNECTED")
            internet_text = f"[bold green]ONLINE[/]" if internet_status == "CONNECTED" else f"[bold red]OFFLINE[/]"
            status_table.add_row("INTERNET", internet_text)
            
            # Battery status
            battery_str = telemetry.get("battery", "100%")
            battery_desc = telemetry.get("battery_desc", "AC Power")
            status_table.add_row("POWER", f"[bright_white]{battery_str}[/] [dim gray]({battery_desc})[/]")
            
            # Subsystems Status
            status_table.add_row("AI CORE", f"[bold green]ONLINE[/]")
            status_table.add_row("MEMORY", f"[bold green]ACTIVE[/]")
            status_table.add_row("VOICE", f"[bold green]READY[/]")
            status_table.add_row("SECURITY", f"[bold green]ENABLED[/]")
            status_table.add_row("DATABASE", f"[bold green]CONNECTED[/]")
            
            # Basic OS Specs details
            py_version = platform.python_version()
            os_name = f"{platform.system()} {platform.release()}"
            status_table.add_row("SYSTEM", f"[bright_white]{os_name[:18]}[/]")
            status_table.add_row("ENGINE", f"[bright_white]Python {py_version}[/]")
            
            self.renderable = status_table
        except Exception:
            pass

get_dashboard_panel = TelemetryPanel
