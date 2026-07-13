"""
Voice listener module for AGENT-T.
Handles direct microphone streams using SpeechRecognition,
configuring ambient noise calibrations, energy thresholds, and silence margins.
"""

from modules import utilities

sr = None
try:
    import speech_recognition as sr
except Exception as e:
    try:
        utilities.log_error(f"Failed to import speech_recognition inside listener: {e}")
    except Exception:
        pass

class Listener:
    def __init__(self):
        self.recognizer = None
        if sr is not None:
            try:
                self.recognizer = sr.Recognizer()
                self.recognizer.pause_threshold = 0.8
                self.recognizer.dynamic_energy_threshold = True
            except Exception as e:
                try:
                    utilities.log_error(f"Failed to initialize Listener recognizer: {e}")
                except Exception:
                    pass
        return None
        
    def calibrate(self, source) -> None:
        """Calibrates microphone stream to filter background ambient noise."""
        if self.recognizer is None or source is None:
            return None
        try:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
        except Exception as e:
            try:
                utilities.log_warning(f"Microphone ambient calibration failed: {e}")
            except Exception:
                pass
        return None

    def listen_audio(self, source, timeout: float = 4.0):
        """Captures raw audio data from speech recognition sources."""
        audio_data = None
        e = None
        if self.recognizer is None or source is None or sr is None:
            return None
        try:
            audio_data = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=6.0)
            return audio_data
        except Exception as ex:
            if sr is not None and isinstance(ex, sr.WaitTimeoutError):
                return None
            try:
                utilities.log_error(f"Failed to capture audio from microphone: {ex}")
            except Exception:
                pass
            return None
