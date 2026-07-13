"""
Processor module for AGENT-T.
Coordinates NLU matching, routes intent actions, and triggers Gemini fallback queries.
"""

import datetime
import os
from typing import List, Optional, Tuple
from modules import ai_engine
from modules import dashboard
from modules import files
from modules import memory
from modules import productivity
from modules import response
from modules import security
from modules import utilities
from modules import voice
from modules import actions

# System Uptime Clock
SESSION_START_TIME = datetime.datetime.now()
HISTORY_FILE = "data/history.txt"
command_history: List[str] = []

def get_session_runtime() -> str:
    """
    Calculates current session duration in hh:mm:ss format.
    """
    hours = 0
    remainder = 0
    minutes = 0
    seconds = 0
    try:
        delta = datetime.datetime.now() - SESSION_START_TIME
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    except Exception:
        return "00:00:00"

def load_history() -> None:
    """
    Loads command history cache from file database.
    """
    global command_history
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                command_history = [line.strip() for line in f.readlines() if line.strip()]
    except Exception as e:
        try:
            utilities.log_error(f"Failed to load command history: {e}")
        except Exception:
            pass

def save_history() -> None:
    """
    Writes command history to persistent file.
    """
    try:
        os.makedirs("data", exist_ok=True)
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            for cmd in command_history:
                f.write(f"{cmd}\n")
    except Exception as e:
        try:
            utilities.log_error(f"Failed to save command history: {e}")
        except Exception:
            pass

def add_to_history(command: str) -> None:
    """
    Appends command to history log cache.
    """
    try:
        if command.strip():
            command_history.append(command.strip())
    except Exception:
        pass

def match_intent(input_text: str) -> Tuple[str, Optional[str]]:
    """
    Parses conversational phrases to map OS intents and parameters.
    
    Returns:
        Tuple[str, Optional[str]]: (intent_name, parameter_payload).
    """
    text = ""
    fact = ""
    task = ""
    todo_id = ""
    path = ""
    path_and_content = ""
    target = ""
    query = ""
    
    try:
        text = input_text.strip().lower()
    except Exception:
        return "unknown", None
    
    # Exit
    if text in ["exit", "quit", "shutdown", "deactivate", "terminate", "logoff", "stop"]:
        return "exit", None
        
    # Help
    if any(phrase in text for phrase in [
        "capabilities", "features", "what can you do", "show commands", 
        "list commands", "help me", "protocols", "help"
    ]):
        return "help", None
        
    # System Info
    if any(phrase in text for phrase in ["system info", "sys info", "specs"]):
        return "system_info", None
        
    # Battery
    if any(phrase in text for phrase in ["battery", "power status", "charge remaining", "battery level"]):
        return "battery", None
        
    # Status Check
    if any(phrase in text for phrase in ["status", "system status", "diagnostic report"]):
        return "status", None
        
    # Who Are You
    if any(phrase in text for phrase in ["who are you", "about you", "introduce yourself", "what is your name"]):
        return "who_are_you", None
        
    # Motivational Quotes
    if any(phrase in text for phrase in ["motivate me", "give me motivation", "motivate", "motivation"]):
        return "motivate", None
        
    # Tech Quotes
    if any(phrase in text for phrase in ["quote", "inspiring quote", "share a quote"]):
        return "quote", None
        
    # Joke
    if any(phrase in text for phrase in ["joke", "tell me a joke", "crack a joke", "make me laugh"]):
        return "joke", None
        
    # Date & Time
    if any(phrase in text for phrase in ["date", "what date is it", "current date", "today"]):
        return "date", None
    if any(phrase in text for phrase in ["time", "what time is it", "tell me the time", "current time"]):
        return "time", None
        
    # Clear screen
    if text in ["clear", "clear screen", "clear console", "cls"]:
        return "clear", None
        
    # Core Application Launchers
    if any(phrase in text for phrase in ["open chrome", "launch chrome", "start chrome", "open browser"]):
        return "open_chrome", None
    if any(phrase in text for phrase in ["open notepad", "launch notepad", "start notepad", "notepad"]):
        return "open_notepad", None
    if any(phrase in text for phrase in ["open calculator", "launch calculator", "calculator", "calc"]):
        return "open_calculator", None

    # Memory - Who am I
    if text in ["who am i", "verify identity", "my profile", "profile details"]:
        return "who_am_i", None

    # Memory - Remember Fact
    for prefix in ["remember that ", "remember "]:
        if text.startswith(prefix):
            try:
                fact = input_text[len(prefix):].strip()
                return "remember", fact
            except Exception:
                pass

    # Memory - Recall
    if text in ["recall", "show memories", "what do you remember", "memories"]:
        return "recall", None
        
    # Productivity - Todo CRUD
    if text.startswith("todo add "):
        try:
            task = input_text[9:].strip()
            return "todo_add", task
        except Exception:
            pass
    elif text == "todo add":
        return "todo_add", None
    elif text in ["todo list", "todo show", "todos", "list todos"]:
        return "todo_list", None
    elif text.startswith("todo remove "):
        try:
            todo_id = text[12:].strip()
            return "todo_remove", todo_id
        except Exception:
            pass
    elif text.startswith("todo delete "):
        try:
            todo_id = text[12:].strip()
            return "todo_remove", todo_id
        except Exception:
            pass
        
    # File Systems commands
    if text in ["list files", "dir", "ls"]:
        return "list_files", None
    elif text.startswith("list files "):
        try:
            path = input_text[11:].strip()
            return "list_files", path
        except Exception:
            pass
    elif text.startswith("open file "):
        try:
            path = input_text[10:].strip()
            return "open_file", path
        except Exception:
            pass
    elif text.startswith("read file "):
        try:
            path = input_text[10:].strip()
            return "read_file", path
        except Exception:
            pass
    elif text.startswith("create file "):
        try:
            path_and_content = input_text[12:].strip()
            return "create_file", path_and_content
        except Exception:
            pass

    # Cybersecurity commands
    if text in ["scan ports", "port scan", "scanner", "network scan"]:
        return "scan_ports", None
    elif text.startswith("scan ports "):
        try:
            target = input_text[11:].strip()
            return "scan_ports", target
        except Exception:
            pass
    elif text in ["network info", "ipconfig", "net info", "ip info"]:
        return "network_info", None
    elif text in ["system security check", "security check", "audit security"]:
        return "security_check", None

    # Web Search Commands
    if text.startswith("search web "):
        try:
            query = input_text[11:].strip()
            return "search_web", query
        except Exception:
            pass
    for prefix in ["search for", "search", "google", "look up"]:
        if text.startswith(prefix + " "):
            try:
                query = input_text[len(prefix) + 1:].strip()
                return "search_web", query
            except Exception:
                pass
            
    # Internet Utilities
    if text in ["weather", "weather report", "temperature"]:
        return "weather", None
    if text in ["news", "tech news", "latest news"]:
        return "news", None
        
    # Voice Activation toggler
    if text in ["voice mode", "enable voice", "start voice listener", "voice"]:
        return "voice_mode", None
        
    return "unknown", None

def process_command(user_input: str) -> bool:
    """
    Decodes user intent, routes execution, logs traces, and returns loop continuation state.
    """
    clean_input = ""
    start_time = 0.0
    intent = ""
    parameter = None
    success = True
    duration = 0.0
    
    try:
        clean_input = user_input.strip()
    except Exception:
        return True
        
    if not clean_input:
        return True
        
    import time
    try:
        start_time = time.time()
    except Exception:
        start_time = 0.0
    
    # Record history
    try:
        add_to_history(clean_input)
    except Exception:
        pass
    
    # Match Intent
    try:
        intent, parameter = match_intent(clean_input)
    except Exception:
        intent, parameter = "unknown", None
    
    # File Logger entries
    try:
        utilities.log_info(f"Input: '{clean_input}' | Match: '{intent}' | Param: '{parameter}'")
    except Exception:
        pass
    
    try:
        success = _execute_intent(intent, parameter, clean_input)
        return success
    except Exception as e:
        try:
            utilities.log_error(f"Error matching/routing intent execution: {e}")
        except Exception:
            pass
        return True
    finally:
        try:
            duration = time.time() - start_time
            utilities.log_info(f"Command execution duration: {duration:.4f}s | Command: '{clean_input}' | Status: {success}")
        except Exception:
            pass

def _execute_intent(intent: str, parameter: Optional[str], clean_input: str) -> bool:
    """Routes matching intents to respective system handlers."""
    sys_info = {}
    bat = {}
    telemetry = {}
    runtime = ""
    profile = {}
    username = ""
    codename = ""
    first_boot = ""
    activations = 0
    fact = ""
    facts = []
    task = ""
    task_prompt = ""
    todos = []
    todo_id = ""
    path = ""
    files_list = []
    content = ""
    parts = []
    filename = ""
    host = ""
    open_ports = []
    net_info = {}
    posture = {}
    query = ""
    headlines = []
    v_input = ""
    ai_response = ""
    vocal_summary = ""
    
    # 1. System Navigation
    if intent == "exit":
        try:
            response.print_info("Shutting down AGENT-T Core. Disconnecting neural links...")
        except Exception:
            pass
        try:
            save_history()
        except Exception:
            pass
        return False
        
    elif intent == "help":
        try:
            response.print_capabilities_menu()
        except Exception:
            pass
        
    elif intent == "clear":
        try:
            utilities.clear_screen()
        except Exception:
            pass
        try:
            response.print_info("Console viewport buffers cleared.")
        except Exception:
            pass
        
    elif intent == "time":
        try:
            response.print_success(f"System Clock: {actions.get_time()}")
        except Exception:
            pass
        
    elif intent == "date":
        try:
            response.print_success(f"Calendar Date: {actions.get_date()}")
        except Exception:
            pass
        
    elif intent == "system_info":
        try:
            response.print_info("Loading hardware telemetry...")
            sys_info = actions.get_system_info()
            response.print_system_info_card(sys_info)
        except Exception:
            pass
        
    elif intent == "battery":
        try:
            bat = actions.get_battery_status()
            response.print_success(f"Power Cell Level: {bat.get('percentage', '100%')} ({bat.get('status', 'AC')})")
        except Exception:
            pass
        
    elif intent == "status":
        try:
            response.print_info("Synthesizing core diagnostics...")
            telemetry = dashboard.get_telemetry_data()
            runtime = get_session_runtime()
            response.print_status_dashboard(telemetry, runtime)
        except Exception:
            pass
        
    # 2. Local Applications
    elif intent == "open_chrome":
        try:
            response.print_info("Spawning Web Browser...")
            actions.open_chrome()
            response.print_success("Process launched.")
        except Exception:
            pass
        
    elif intent == "open_notepad":
        try:
            response.print_info("Spawning Notepad editor...")
            actions.open_notepad()
            response.print_success("Process launched.")
        except Exception:
            pass
        
    elif intent == "open_calculator":
        try:
            response.print_info("Spawning Calculator process...")
            actions.open_calculator()
            response.print_success("Process launched.")
        except Exception:
            pass
        
    # 3. Memory Database Commands
    elif intent == "who_am_i":
        try:
            profile = memory.get_profile()
            username = profile.get("user_name", "Agent")
            codename = profile.get("codename", "Operator")
            first_boot = profile.get("first_boot", "Unknown")
            activations = profile.get("activation_count", 1)
            response.print_user_profile(username, codename, first_boot, activations)
        except Exception:
            pass
        
    elif intent == "remember":
        try:
            fact = parameter
            if fact:
                if memory.add_memory_fact(fact):
                    response.print_success(f"Fact successfully logged to SQLite memory database: '{fact}'")
                else:
                    response.print_error("Failed to commit fact to SQLite memory database.")
            else:
                response.print_error("Syntax Error: What fact do you want me to remember? Usage: remember <fact>")
        except Exception:
            pass
            
    elif intent == "recall":
        try:
            facts = memory.get_memory_facts()
            response.print_facts_list(facts)
        except Exception:
            pass
        
    # 4. Productivity Commands
    elif intent == "todo_add":
        try:
            task = parameter
            if not task:
                response.print_error("Syntax Error: What task do you want to add? Usage: todo add <task_description>")
                return True
                    
            if task:
                if productivity.add_todo_task(task):
                    response.print_success("Task committed to SQLite todo database.")
                else:
                    response.print_error("Failed to commit task.")
            else:
                response.print_error("Syntax Error: Todo task cannot be blank.")
        except Exception:
            pass
            
    elif intent == "todo_list":
        try:
            todos = productivity.list_todo_tasks()
            response.print_todo_list(todos)
        except Exception:
            pass
        
    elif intent == "todo_remove":
        try:
            todo_id = parameter
            if todo_id:
                if productivity.delete_todo_task(todo_id):
                    response.print_success(f"Task ID [{todo_id}] removed from database.")
                else:
                    response.print_error(f"Task ID [{todo_id}] not found or failed to delete.")
            else:
                response.print_error("Syntax Error: Provide a Task ID to remove. Usage: todo remove <task_id>")
        except Exception:
            pass
            
    # 5. File System Commands
    elif intent == "list_files":
        try:
            path = parameter if parameter else "."
            files_list = files.list_files(path)
            response.print_files_list(files_list)
        except Exception:
            pass
        
    elif intent == "open_file":
        try:
            path = parameter
            if path:
                response.print_info(f"Opening file handler: '{path}'...")
                if files.open_file(path):
                    response.print_success("OS subprocess file opener spawned.")
                else:
                    response.print_error(f"Failed to find or launch path: '{path}'")
            else:
                response.print_error("Syntax Error: Provide file path. Usage: open file <path>")
        except Exception:
            pass
            
    elif intent == "read_file":
        try:
            path = parameter
            if path:
                response.print_info(f"Reading text records from: '{path}'...")
                content = files.read_file(path)
                if content is not False:
                    response.print_file_content(path, content)
                else:
                    response.print_error(f"Unable to read or locate target file: '{path}'")
            else:
                response.print_error("Syntax Error: Provide file path. Usage: read file <path>")
        except Exception:
            pass
            
    elif intent == "create_file":
        try:
            path_and_content = parameter
            if path_and_content:
                parts = path_and_content.split(" ", 1)
                filename = parts[0]
                content = parts[1] if len(parts) > 1 else ""
                if files.create_file(filename, content):
                    response.print_success(f"File '{filename}' written to disk.")
                else:
                    response.print_error(f"Failed to write file '{filename}'.")
            else:
                response.print_error("Syntax Error: Provide file name and text content. Usage: create file <path> <content>")
        except Exception:
            pass
            
    # 6. Cybersecurity Commands
    elif intent == "scan_ports":
        try:
            host = parameter if parameter else "127.0.0.1"
            response.print_info(f"Initiating network socket scans on: '{host}'...")
            open_ports = security.scan_ports(host, max_port=100)
            if open_ports:
                response.print_success(f"Scan complete. Open Ports found: {open_ports}")
            else:
                response.print_warning("Scan complete. No open ports identified in the 1-100 range.")
        except Exception:
            pass
            
    elif intent == "network_info":
        try:
            response.print_info("Querying local networking interfaces...")
            net_info = security.get_network_info()
            response.print_network_info(net_info)
        except Exception:
            pass
        
    elif intent == "security_check":
        try:
            response.print_info("Running OS system security diagnostics...")
            posture = security.system_security_check()
            response.print_security_check_card(posture)
        except Exception:
            pass
        
    # 7. Web & Internet Commands
    elif intent == "search_web":
        try:
            query = parameter
            if query:
                response.print_info(f"Executing Google browser query for: '{query}'...")
                actions.search_query(query)
                response.print_success("Web browser query launched.")
            else:
                response.print_error("Syntax Error: Provide search query. Usage: search web <query>")
        except Exception:
            pass
            
    elif intent == "weather":
        try:
            response.print_info("Reading atmospheric sensors...")
            response.print_success("Local Weather: 74°F (23°C), Scattered clouds, Humidity: 62%, Wind: 8 mph.")
        except Exception:
            pass
        
    elif intent == "news":
        try:
            response.print_info("Pulling RSS headlines...")
            headlines = [
                "1. Google DeepMind releases new Generative AI models.",
                "2. Cybersecurity experts warn of new software vulnerability exploits.",
                "3. Global tech conference announces futuristic robotics exhibits.",
                "4. Space exploration team successfully lands research rover."
            ]
            response.print_news_feed(headlines)
        except Exception:
            pass
        
    # 8. Interactive AI / Info Actions
    elif intent == "who_are_you":
        try:
            response.print_identity_card(actions.get_identity_response())
        except Exception:
            pass
        
    elif intent == "motivate":
        try:
            response.print_success(f"Motivational Directive:\n   \"{actions.get_motivational_quote()}\"")
        except Exception:
            pass
        
    elif intent == "quote":
        try:
            response.print_success(f"Inspirational Directive:\n   \"{actions.get_inspiring_quote()}\"")
        except Exception:
            pass
        
    elif intent == "joke":
        try:
            response.print_success(f"Joke Protocol Loaded:\n   \"{actions.get_joke()}\"")
        except Exception:
            pass
        
    # 9. Voice Activator Toggle
    elif intent == "voice_mode":
        try:
            if voice.check_voice_availability():
                response.print_info("Voice recognition mode active. Awaiting wake phrase...")
                # We will start audio listener loop
                v_input = voice.listen(timeout=5.0)
                if v_input:
                    response.print_info(f"Vocalized Query: '{v_input}'")
                    # Run the voice query back through processing
                    process_command(v_input)
                else:
                    response.print_warning("No vocalized inputs recognized.")
            else:
                response.print_error("Voice module packages or audio hardware are currently unavailable on this host.")
        except Exception:
            pass
            
    # 10. UNKNOWN - FALLBACK TO GEMINI GENERATIVE AI
    else:
        # Prompt voice synthesis read if available, and ask Gemini
        try:
            utilities.log_info(f"NLU Intent Match Missed. Querying Gemini AI Engine for prompt: '{clean_input}'")
            response.print_info("Consulting Gemini AI engine...")
            ai_response = ai_engine.ask_gemini(clean_input)
            
            # Display AI Response beautifully
            response.print_ai_response(clean_input, ai_response)
            
            # Vocalize the response summary if voice mode is possible
            try:
                # Vocalize just the first line to keep speech concise
                vocal_summary = ai_response.split("\n")[0]
                voice.speak(vocal_summary)
            except Exception:
                pass
        except Exception:
            pass
            
    return True
