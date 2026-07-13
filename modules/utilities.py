"""
Utilities module for AGENT-T.
Provides common console helper functions such as terminal clearing, ASCII banners,
typewriter animations, file logging, and animated progress loaders.
"""

import logging
import os
import sys
import time

try:
    # Ensure directories exist for logging and storage
    os.makedirs("data", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
except Exception:
    pass

try:
    from rich.console import Console
except Exception:
    pass

# Setup Logger for AGENT-T
logger = logging.getLogger("AGENT-T")
logger.setLevel(logging.INFO)

# Setup file handler if not already initialized
if not logger.handlers:
    try:
        # Use utf-8 logging for safety on Windows
        file_handler = logging.FileHandler("logs/agent.log", encoding="utf-8")
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(message)s", 
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception:
        pass

def log_info(message: str) -> None:
    """
    Writes an informational log entry to data/agent_t.log.
    """
    try:
        logger.info(message)
    except Exception:
        pass
    return None

def log_warning(message: str) -> None:
    """
    Writes a warning log entry to data/agent_t.log.
    """
    try:
        logger.warning(message)
    except Exception:
        pass
    return None

def log_error(message: str) -> None:
    """
    Writes an error log entry to data/agent_t.log.
    """
    try:
        logger.error(message)
    except Exception:
        pass
    return None

def clear_screen() -> None:
    """
    Clears the terminal screen depending on the operating system.
    """
    try:
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")
    except Exception:
        pass
    return None

def get_ascii_banner() -> str:
    """
    Returns the AGENT-T stylized ASCII banner.
    """
    banner = ""
    try:
        banner = r"""
      _    ____ _____ _   _ _____     _____ 
     / \  / ___| ____| \ | |_   _|   |_   _|
    / _ \| |  _|  _| |  \| | | |  _____ | |  
   / ___ \ |_| | |___| |\  | | | |_____|| |  
  /_/   \_\____|_____|_| \_| |_|        |_|  
        """
    except Exception:
        banner = "--- AGENT-T OS ---"
    return banner

def type_writer_effect(text: str, delay: float = 0.005) -> None:
    """
    Prints text with a typewriter effect to simulate an AI terminal response.
    """
    console = None
    char = ""
    try:
        console = Console()
        for char in text:
            console.print(char, end="", highlight=False)
            sys.stdout.flush()
            time.sleep(delay)
        console.print()
    except Exception:
        # Fallback to standard print
        try:
            for char in text:
                print(char, end="")
                sys.stdout.flush()
                time.sleep(delay)
            print()
        except Exception:
            pass
    return None

def progress_bar(duration: float, task_name: str) -> None:
    """
    Renders an animated sci-fi style loading bar.
    """
    console = None
    steps = 0
    delay = 0.0
    i = 0
    pct = 0
    filled = ""
    unfilled = ""
    
    try:
        console = Console()
        console.print(f"[bold #00f0ff]» {task_name}...[/]")
        steps = 25
        delay = duration / steps
        for i in range(steps + 1):
            pct = int((i / steps) * 100)
            filled = "█" * i
            unfilled = "░" * (steps - i)
            console.print(f"\r  [#39ff14]{filled}[/][#0f0f15]{unfilled}[/] [bold white]{pct}%[/]", end="")
            sys.stdout.flush()
            time.sleep(delay)
        console.print("\n")
    except Exception:
        # Fallback print
        try:
            print(f">> {task_name}...")
            steps = 25
            delay = duration / steps
            for i in range(steps + 1):
                pct = int((i / steps) * 100)
                filled = "#" * i
                unfilled = "-" * (steps - i)
                print(f"\r  [{filled}{unfilled}] {pct}%", end="")
                sys.stdout.flush()
                time.sleep(delay)
            print("\n")
        except Exception:
            pass
    return None
