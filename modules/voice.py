"""
Bridge module routing voice commands to the modules/voice package.
Exposes standard interfaces for backwards-compatibility.
"""

from modules.voice import (
    speak,
    listen,
    check_voice_availability,
    get_manager
)
