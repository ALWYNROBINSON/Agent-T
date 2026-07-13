"""
Voice speaker module for AGENT-T.
Coordinates Text-to-Speech playback using pyttsx3,
applying speed rate, volume, and female voice selection filters.
"""

import os
import json
from modules import utilities

pyttsx3 = None
try:
    import pyttsx3
except Exception as e:
    try:
        utilities.log_error(f"Failed to import pyttsx3: {e}")
    except Exception:
        pass

_global_engine = None
_global_engine_lock = None
try:
    import threading
    _global_engine_lock = threading.Lock()
except Exception:
    pass

class Speaker:
    def __init__(self):
        self.engine = None
        self.enabled = False
        self.rate = 170
        self.volume = 1.0
        self.voice_name = ""
        ex = None
        
        try:
            self.load_config()
        except Exception as err:
            try:
                utilities.log_error(f"Failed to load speaker configuration: {err}")
            except Exception:
                pass
                
        try:
            self.init_engine()
        except Exception as err:
            try:
                utilities.log_error(f"Failed to initialize pyttsx3 engine structure: {err}")
            except Exception:
                pass
        return None

    def load_config(self) -> None:
        """Loads speech configuration parameters from root config.json."""
        config_path = "config.json"
        default_config = {}
        f = None
        config = {}
        e = None
        
        try:
            # Default fallback config structure
            default_config = {
                "voice_enabled": True,
                "voice_name": "",
                "speech_rate": 170,
                "volume": 1.0,
                "wake_words": ["hey agent", "agent t", "agent"]
            }
            
            if not os.path.exists(config_path):
                try:
                    with open(config_path, "w", encoding="utf-8") as f:
                        json.dump(default_config, f, indent=4)
                except Exception as ex:
                    try:
                        utilities.log_error(f"Failed to write default configuration: {ex}")
                    except Exception:
                        pass
                    
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                if isinstance(config, dict):
                    self.enabled = bool(config.get("voice_enabled", True))
                    self.voice_name = str(config.get("voice_name", ""))
                    self.rate = int(config.get("speech_rate", 170))
                    self.volume = float(config.get("volume", 1.0))
        except Exception as ex:
            try:
                utilities.log_error(f"Failed to parse configuration: {ex}")
            except Exception:
                pass
            self.enabled = True
            self.rate = 170
            self.volume = 1.0
            self.voice_name = ""
        return None

    def init_engine(self) -> None:
        """Configures pyttsx3 driver attributes."""
        voices = []
        selected_voice_id = None
        v = None
        name = ""
        token = ""
        e = None
        
        if not self.enabled or pyttsx3 is None:
            return None
            
        global _global_engine
        
        try:
            if _global_engine_lock is not None:
                try:
                    _global_engine_lock.acquire()
                except Exception:
                    pass
                
            if _global_engine is None:
                try:
                    _global_engine = pyttsx3.init()
                except Exception as ex:
                    try:
                        utilities.log_error(f"pyttsx3.init() call failed: {ex}")
                    except Exception:
                        pass
                    _global_engine = None
                    
            self.engine = _global_engine
            
            if self.engine is not None:
                try:
                    self.engine.setProperty('rate', self.rate)
                    self.engine.setProperty('volume', self.volume)
                    
                    # Select appropriate voice
                    voices = self.engine.getProperty('voices')
                    
                    if self.voice_name and voices:
                        for v in voices:
                            if self.voice_name.lower() in getattr(v, 'name', '').lower():
                                selected_voice_id = getattr(v, 'id', None)
                                break
                                
                    if not selected_voice_id and voices:
                        # Seek a clear female voice
                        for v in voices:
                            name = getattr(v, 'name', '').lower()
                            if any(token in name for token in ["female", "zira", "hazel", "eva", "haruka", "en-us"]):
                                selected_voice_id = getattr(v, 'id', None)
                                break
                                
                    # If no voices match or are installed, fallback to the default system voice.
                    if not selected_voice_id and voices:
                        selected_voice_id = getattr(voices[0], 'id', None)
                        
                    if selected_voice_id:
                        self.engine.setProperty('voice', selected_voice_id)
                except Exception as ex:
                    try:
                        utilities.log_error(f"Failed to configure pyttsx3 engine properties: {ex}")
                    except Exception:
                        pass
        finally:
            if _global_engine_lock is not None:
                try:
                    _global_engine_lock.release()
                except Exception:
                    pass
        return None

    def speak(self, text: str) -> None:
        """Vocalizes text out loud via pyttsx3 engine. Continues silently if no speaker is available."""
        e = None
        try:
            utilities.log_info(f"Speaking: '{text}'")
        except Exception:
            pass
            
        if self.enabled and self.engine is not None:
            try:
                if _global_engine_lock is not None:
                    try:
                        _global_engine_lock.acquire()
                    except Exception:
                        pass
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                finally:
                    if _global_engine_lock is not None:
                        try:
                            _global_engine_lock.release()
                        except Exception:
                            pass
            except Exception as ex:
                try:
                    utilities.log_error(f"Failed to play back vocalized text: {ex}")
                except Exception:
                    pass
        return None
