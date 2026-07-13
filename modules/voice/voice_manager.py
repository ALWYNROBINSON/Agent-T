"""
Voice Manager orchestration module for AGENT-T.
Coordinates threads, speaker modules, audio listeners,
wake word scanners, console print states, and keyboard trigger hooks.
"""

import time
import threading

from modules import response, utilities

sr = None
try:
    import speech_recognition as sr
except Exception as e:
    try:
        utilities.log_error(f"Failed to import speech_recognition: {e}")
    except Exception:
        pass

KEYBOARD_AVAILABLE = False
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except Exception:
    pass

class VoiceManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(VoiceManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, disabled: bool = False):
        if getattr(self, "_initialized", False):
            return None
        self._initialized = True
        
        self.disabled = disabled
        self.listener = None
        self.speaker = None
        self.recognizer = None
        self.wakeword = None
        self.microphone = None
        self.mic_detected = False
        
        # Background wake word listener threads state
        self.wake_word_active = False
        self.wake_word_triggered = False
        self.pending_command = ""
        self.thread = None
        
        if not self.disabled:
            try:
                from modules.voice.listener import Listener
                from modules.voice.speaker import Speaker
                from modules.voice.recognizer import AudioRecognizer
                from modules.voice.wakeword import WakeWordDetector
                
                self.listener = Listener()
                self.speaker = Speaker()
                self.recognizer = AudioRecognizer()
                self.wakeword = WakeWordDetector()
                
                self.init_microphone()
                
                if self.is_voice_ready():
                    self.start_background_listening()
            except Exception as e:
                try:
                    utilities.log_error(f"Error initializing VoiceManager subsystems: {e}")
                except Exception:
                    pass
                self.disabled = True
        return None

    def init_microphone(self) -> None:
        """Attempts to access the default microphone capture port."""
        source = None
        e = None
        if self.disabled or sr is None:
            self.mic_detected = False
            return None
            
        try:
            self.microphone = sr.Microphone()
            # Perform a fast noise calibration at initialization
            with self.microphone as source:
                if self.listener is not None:
                    self.listener.calibrate(source)
            self.mic_detected = True
        except Exception as ex:
            try:
                utilities.log_warning(f"Microphone initialization failed: {ex}")
            except Exception:
                pass
            self.mic_detected = False
        return None

    def is_voice_ready(self) -> bool:
        """Determines if both speaker and microphone systems are online."""
        if self.disabled or not self.mic_detected or self.speaker is None:
            return False
        return bool(self.mic_detected and getattr(self.speaker, 'enabled', False))

    def start_background_listening(self) -> None:
        """Spawns the daemon wake word detector thread."""
        e = None
        if self.disabled or not self.is_voice_ready():
            return None
        self.wake_word_active = True
        try:
            self.thread = threading.Thread(target=self._wake_word_loop, daemon=True)
            self.thread.start()
        except Exception as ex:
            try:
                utilities.log_error(f"Failed to spawn background wake word thread: {ex}")
            except Exception:
                pass
        return None

    def pause_background_listening(self) -> None:
        """Pauses background audio capture during command processing or keyboard input."""
        self.wake_word_active = False
        return None

    def resume_background_listening(self) -> None:
        """Resumes background audio capture loops."""
        self.wake_word_triggered = False
        if not self.disabled and self.is_voice_ready():
            self.wake_word_active = True
        return None

    def trigger_voice_command(self, preloaded_cmd: str = "") -> None:
        """Executes a complete single-shot voice command sequence with terminal telemetry states."""
        cmd = ""
        audio = None
        audio_captured = None
        stop_bg = None
        start_time = 0.0
        has_esc = False
        e = None
        
        try:
            # Check for microphone availability
            if self.disabled or not self.mic_detected or self.microphone is None:
                try:
                    response.print_system_warning(
                        reason="Microphone unavailable.",
                        recommendation="Please connect a microphone device to use voice commands.",
                        status="Offline"
                    )
                except Exception:
                    print("\n[SYSTEM INTEGRITY WARNING] Microphone unavailable.\n")
                return None

            from modules import response, processor
            
            if preloaded_cmd:
                cmd = preloaded_cmd.strip()
                
            if not cmd:
                # 1. Listening Status Indicator
                try:
                    response.console.print("Listening... (Press ESC to cancel)")
                except Exception:
                    print("Listening... (Press ESC to cancel)")
                
                audio_captured = None
                stop_bg = None
                
                def audio_callback(rec, captured_audio):
                    nonlocal audio_captured
                    audio_captured = captured_audio

                try:
                    # Calibrate first
                    with self.microphone as source:
                        if self.listener is not None:
                            self.listener.calibrate(source)
                    
                    # Start non-blocking listener thread
                    if self.listener is not None and self.listener.recognizer is not None:
                        try:
                            stop_bg = self.listener.recognizer.listen_in_background(self.microphone, audio_callback)
                        except Exception:
                            # Fallback if listen_in_background is not supported or fails
                            pass
                    
                    # Await input or escape key cancel
                    start_time = time.time()
                    global KEYBOARD_AVAILABLE
                    while audio_captured is None:
                        # Timeout after 6 seconds of silence
                        if time.time() - start_time > 6.0:
                            break
                        # Intercept ESC keyboard trigger
                        has_esc = False
                        if KEYBOARD_AVAILABLE:
                            try:
                                has_esc = keyboard.is_pressed('esc')
                            except Exception:
                                KEYBOARD_AVAILABLE = False
                        if has_esc:
                            try:
                                utilities.log_info("Voice listening cancelled by operator keyboard ESC hotkey.")
                            except Exception:
                                pass
                            break
                        time.sleep(0.05)
                        
                    if stop_bg is not None:
                        try:
                            stop_bg(wait_for_stop=False)
                        except Exception:
                            pass
                    audio = audio_captured
                except Exception as ex:
                    try:
                        utilities.log_error(f"Error during voice listener step: {ex}")
                    except Exception:
                        pass
                    audio = None
                    if stop_bg is not None:
                        try:
                            stop_bg(wait_for_stop=False)
                        except Exception:
                            pass

                if not audio:
                    if self.speaker is not None:
                        self.speaker.speak("I didn't catch that.")
                    try:
                        response.console.print("Completed")
                    except Exception:
                        print("Completed")
                    return None

                # 2. Thinking Status Indicator
                try:
                    response.console.print("Thinking...")
                except Exception:
                    print("Thinking...")
                
                if self.recognizer is not None:
                    cmd = self.recognizer.recognize(audio)
                
                if not cmd:
                    if self.speaker is not None:
                        self.speaker.speak("I didn't catch that.")
                    try:
                        response.console.print("Completed")
                    except Exception:
                        print("Completed")
                    return None

            try:
                response.console.print(f"Voice Directive: '{cmd}'")
            except Exception:
                print(f"Voice Directive: '{cmd}'")
            
            # 3. Speaking Status Indicator
            try:
                response.console.print("Speaking...")
            except Exception:
                print("Speaking...")
            
            try:
                # Route directly into the existing processor logic
                processor.process_command(cmd)
            except Exception as ex:
                try:
                    utilities.log_error(f"Error executing routed voice command: {ex}")
                except Exception:
                    pass
                if self.speaker is not None:
                    self.speaker.speak("An anomaly occurred executing the directive.")

            # Play completion voice feedback
            if self.speaker is not None:
                self.speaker.speak("Done.")
            
            # 4. Completed Status Indicator
            try:
                response.console.print("Completed")
            except Exception:
                print("Completed")

        except Exception as ex:
            try:
                utilities.log_error(f"Voice engine critical failure inside trigger_voice_command: {ex}")
            except Exception:
                pass
            try:
                response.print_system_warning(
                    reason="SYSTEM INTEGRITY WARNING",
                    recommendation="Voice subsystem unavailable.\nFalling back to text mode.",
                    status="Failure"
                )
            except Exception:
                print("\n" + "=" * 55)
                print(" ⚠  SYSTEM INTEGRITY WARNING")
                print("    Voice subsystem unavailable.")
                print("    Falling back to text mode.")
                print("=" * 55 + "\n")
        return None

    def _wake_word_loop(self) -> None:
        """Continuous background wake word loop."""
        audio = None
        text = ""
        detected = False
        cmd = ""
        e = None
        
        if sr is None or self.microphone is None or self.listener is None or self.recognizer is None or self.wakeword is None:
            return None
            
        while True:
            if self.disabled or not self.wake_word_active:
                time.sleep(0.5)
                continue
                
            try:
                with self.microphone as source:
                    # Captures audio in a short time frame
                    audio = self.listener.listen_audio(source, timeout=1.5)
                    if audio and self.wake_word_active and not self.disabled:
                        text = self.recognizer.recognize(audio)
                        if text:
                            detected, cmd = self.wakeword.detect(text)
                            if detected:
                                try:
                                    utilities.log_info(f"Background Wake Word Triggered: '{text}'")
                                except Exception:
                                    pass
                                # Feedback: Yes?
                                if self.speaker is not None:
                                    self.speaker.speak("Yes?")
                                self.pending_command = cmd
                                self.wake_word_triggered = True
                                # Pause ourselves until main thread picks up the command
                                self.wake_word_active = False
            except Exception as ex:
                try:
                    utilities.log_error(f"Background wake word loop error: {ex}")
                except Exception:
                    pass
                time.sleep(1.0)
        return None
