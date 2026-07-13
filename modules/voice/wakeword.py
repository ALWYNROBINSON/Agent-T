"""
Wake word detector module for AGENT-T.
Scans transcribed text queries for configured wake word patterns ("Hey Agent", etc.).
"""

import os
import json
from typing import Tuple

class WakeWordDetector:
    def __init__(self):
        self.wake_words = ["hey agent", "agent t", "agent"]
        self.wake_words.sort(key=len, reverse=True)
        self.load_config()
        return None

    def load_config(self) -> None:
        """Loads wake word configurations from workspace config.json."""
        config_path = ""
        config = {}
        f = None
        w = ""
        try:
            config_path = "config.json"
            if os.path.exists(config_path):
                with open(config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    if isinstance(config, dict):
                        self.wake_words = [str(w).lower() for w in config.get("wake_words", ["hey agent", "agent t", "agent"])]
                        self.wake_words.sort(key=len, reverse=True)
        except Exception:
            pass
        return None

    def detect(self, text: str) -> Tuple[bool, str]:
        """
        Detects if text contains any of the wake words.
        
        Returns:
            Tuple[bool, str]: (is_detected, command_remainder)
        """
        lower_text = ""
        word = ""
        remaining = ""
        try:
            lower_text = text.lower().strip()
            for word in self.wake_words:
                if lower_text.startswith(word):
                    # Retrieve command string following the wake word
                    remaining = text[len(word):].strip()
                    # Clean up punctuation separators
                    if remaining.startswith(",") or remaining.startswith("."):
                        remaining = remaining[1:].strip()
                    return True, remaining
        except Exception:
            pass
        return False, text
