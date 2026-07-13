"""
Voice speech recognizer module for AGENT-T.
Coordinates raw audio transcriptions into text strings using Google cloud APIs,
with local offline fallbacks using Sphinx libraries if requested.
"""

from modules import utilities

sr = None
try:
    import speech_recognition as sr
except Exception as e:
    try:
        utilities.log_error(f"Failed to import speech_recognition inside recognizer: {e}")
    except Exception:
        pass

class AudioRecognizer:
    def __init__(self):
        self.recognizer = None
        if sr is not None:
            try:
                self.recognizer = sr.Recognizer()
            except Exception as e:
                try:
                    utilities.log_error(f"Failed to initialize AudioRecognizer: {e}")
                except Exception:
                    pass
        return None

    def recognize(self, audio) -> str:
        """Transcribes captured audio into clean text strings."""
        transcription = ""
        text = ""
        sphinx_text = ""
        ex = None
        e = None
        if self.recognizer is None or audio is None or sr is None:
            return ""
            
        try:
            # Query Google Cloud Recognition API
            text = self.recognizer.recognize_google(audio)
            if text:
                transcription = text.strip()
            return transcription
        except Exception as err:
            if sr is not None and isinstance(err, sr.UnknownValueError):
                return ""
            elif sr is not None and isinstance(err, sr.RequestError):
                try:
                    utilities.log_warning(f"Google speech API request failed; attempting Sphinx fallback: {err}")
                except Exception:
                    pass
                try:
                    # Fallback to local offline PocketSphinx if installed
                    sphinx_text = self.recognizer.recognize_sphinx(audio)
                    if sphinx_text:
                        transcription = sphinx_text.strip()
                    return transcription
                except Exception as ex:
                    try:
                        utilities.log_error(f"Sphinx offline fallback failed: {ex}")
                    except Exception:
                        pass
                    return ""
            else:
                try:
                    utilities.log_error(f"Speech recognition pipeline error: {err}")
                except Exception:
                    pass
                return ""
