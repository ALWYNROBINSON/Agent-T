"""
AGENT-T OS Main Entry Point.
Autonomous General Executive Neural Technology - "Think. Learn. Execute."
"""

import sys
from modules import memory
from modules import processor
from modules import response
from modules import voice
from modules.utilities import clear_screen, log_info

def custom_exception_handler(exctype, value, traceback) -> None:
    """
    Intercepts unhandled runtime exceptions to write details to the log
    and render a themed system warning card instead of raw tracebacks.
    """
    tb_str = ""
    reason = ""
    rec = ""
    try:
        import traceback as tb
        from modules import utilities
        
        tb_str = "".join(tb.format_exception(exctype, value, traceback))
        utilities.log_error(f"UNHANDLED CORE SYSTEM EXCEPTION:\n{tb_str}")
        
        reason = f"{exctype.__name__}: {value}"
        rec = "Review logs/agent.log, verify command parameters, or reboot the OS console."
        try:
            response.print_system_warning(reason, rec, status="Intercepted")
        except Exception:
            print(f"\n[CRITICAL ERROR] Failed to display custom warning: {reason}")
    except Exception:
        pass
    return None

def main() -> None:
    """
    Core system bootloader. Initializes file logs, mounts SQLite schemas,
    synchronizes profile parameters, runs diagnostics, and runs the interaction console loop.
    """
    profile = None
    username = ""
    telemetry = {}
    prompt_str = ""
    user_input = ""
    manager = None
    should_continue = True
    e = None
    
    try:
        import os
        # Self-healing: assure directories exist
        os.makedirs("data", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
    except Exception:
        pass
        
    try:
        # Register exception interceptor hook
        sys.excepthook = custom_exception_handler
    except Exception:
        pass

    try:
        # Force standard output streams to use UTF-8 for advanced terminal characters
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    # 1. Prepare Terminal Screen
    try:
        clear_screen()
    except Exception:
        pass
    
    # 2. Setup Activity Logging
    try:
        log_info("--- AGENT-T Operating System Boot Sequence Started ---")
    except Exception:
        pass
    
    # 3. Mount Memory Schemas & Database
    try:
        memory.initialize_memory()
    except Exception as ex:
        try:
            log_info(f"Failed to mount SQLite data cells: {ex}")
        except Exception:
            pass
        
    # 4. Load History logs
    try:
        processor.load_history()
    except Exception:
        pass
    
    # 5. Render Boot HUD & Loading Progress Bars
    try:
        response.print_welcome_message()
    except Exception:
        pass
    
    # Check voice synthesis status for telemetry log
    try:
        if voice.check_voice_availability():
            log_info("Voice Synthesizer initialized successfully.")
        else:
            log_info("Voice systems offline (no speech hardware or packages detected).")
    except Exception as ex:
        try:
            log_info(f"Failed to check voice availability: {ex}")
        except Exception:
            pass
        
    # 6. Run Core Interaction Prompt
    try:
        from ui import LiveManager
        manager = LiveManager()
        manager.start()
        manager.run_keyboard_loop()
                
    except Exception as ex:
        try:
            log_info(f"CRITICAL OS ENGINE CRASH: {ex}")
            response.print_error(f"OS engine encountered a critical crash: {ex}")
        except Exception:
            pass
        sys.exit(1)
    finally:
        # Save history log cache on exit
        try:
            processor.save_history()
        except Exception:
            pass
            
        try:
            log_info("--- AGENT-T Operating System Shutdown Complete ---")
        except Exception:
            pass
            
        try:
            from rich.panel import Panel
            from rich.align import Align
            from rich import box
            from ui.panels import COLOR_DANGER
            response.console.print()
            response.console.print(Panel(
                Align.center(f"[bold {COLOR_DANGER}]CONNECTION TERMINATED\nAGENT-T CORE IS OFFLINE[/]"),
                border_style=COLOR_DANGER,
                box=box.ROUNDED,
                width=50
            ))
            response.console.print()
        except Exception:
            try:
                print("\nCONNECTION TERMINATED\nAGENT-T CORE IS OFFLINE\n")
            except Exception:
                pass
    return None

if __name__ == "__main__":
    main()
