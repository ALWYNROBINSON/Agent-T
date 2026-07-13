"""
Voice module package init for AGENT-T.
Exposes standard interface methods to ensure backwards compatibility.
"""

from modules import utilities

# Global Voice Manager Singleton
_manager_instance = None

VoiceManager = None
try:
    from modules.voice.voice_manager import VoiceManager
except Exception as e:
    utilities.log_error(f"Failed to import VoiceManager package inside package __init__: {e}")

def get_manager():
    """Retrieves or instantiates the global VoiceManager singleton."""
    global _manager_instance
    try:
        if _manager_instance is None:
            if VoiceManager is None:
                return None
            try:
                _manager_instance = VoiceManager()
            except Exception as ex:
                utilities.log_error(f"Failed to instantiate VoiceManager: {ex}")
                # Attempt to instantiate with disabled mode if supported
                try:
                    _manager_instance = VoiceManager(disabled=True)
                except Exception:
                    _manager_instance = None
    except Exception:
        _manager_instance = None
    return _manager_instance

def speak(text: str) -> None:
    """Vocalizes the given text using the speaker system."""
    manager = None
    e = None
    try:
        manager = get_manager()
        if manager is not None and not getattr(manager, 'disabled', True) and getattr(manager, 'speaker', None) is not None:
            manager.speaker.speak(text)
    except Exception as ex:
        try:
            utilities.log_error(f"Failed to vocalize text in speak wrapper: {ex}")
        except Exception:
            pass
    return None

def listen(timeout: float = 4.0) -> str:
    """Captures microphone audio and returns transcribed text string."""
    manager = None
    source = None
    audio = None
    e = None
    try:
        manager = get_manager()
        if not manager or getattr(manager, 'disabled', True) or not getattr(manager, 'mic_detected', False) or not getattr(manager, 'microphone', None):
            return ""
        with manager.microphone as source:
            if getattr(manager, 'listener', None) is not None:
                manager.listener.calibrate(source)
                audio = manager.listener.listen_audio(source, timeout=timeout)
                if audio is not None and getattr(manager, 'recognizer', None) is not None:
                    return manager.recognizer.recognize(audio)
    except Exception as ex:
        try:
            utilities.log_error(f"Failed to capture and recognize audio in listen wrapper: {ex}")
        except Exception:
            pass
    return ""

def check_voice_availability() -> bool:
    """Diagnostics helper reporting voice engine status."""
    manager = None
    try:
        manager = get_manager()
        if manager is not None and not getattr(manager, 'disabled', True):
            return manager.is_voice_ready()
    except Exception:
        pass
    return False
