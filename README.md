# AGENT-T OS: AI Operating System

> "Think. Learn. Execute."

AGENT-T is a modular, high-quality, voice-enabled, and database-driven AI Operating System. Featuring Natural Language Understanding (NLU), Google Gemini AI model integration, persistent SQLite databases, system hardware telemetry, file system editors, local port scanners, and interactive voice automation, AGENT-T provides a premium, holographic command-center console.

---

## Features

- **Natural Language Understanding (NLU)**: Matches intents from natural language phrases (e.g. `"Launch Chrome"`, `"What time is it?"`) and routes tasks dynamically.
- **Gemini AI Engine**: Connects to the Google Gemini API (`gemini-1.5-flash`) for general knowledge queries. Automatically falls back to AI conversation when local commands are not recognized.
- **SQLite Database Module**: Mounts a persistent database file at `data/agent_t.db` supporting todo list management and fact memory archives.
- **Voice Integration**: Implements Text-to-Speech (TTS) and Speech-to-Text (STT) routines using `pyttsx3` and `SpeechRecognition` libraries (with complete offline terminal fallbacks).
- **HUD Telemetry Dashboard**: Real-time monitoring metrics checking CPU load, RAM utilization, network status, battery level, and uptime.
- **File System Assistant**: Allows listing directory contents, reading documents, writing text logs, and spawning OS default application handlers.
- **Cybersecurity Tools**: Built-in TCP socket port scanner, connection config diagnostics, and Windows Firewall/Defender audits.
- **Futuristic CLI UI**: Stylized boot loaders, interactive loading progress bars, and ASCII-border layouts.

---

## Project Structure

```
AGENT-T/
│
├── main.py                 # Core console loop and profile initialization bootloader
├── requirements.txt         # Package dependencies list
├── README.md               # User manual and development blueprint
│
├── modules/                # Application modules package
│   ├── __init__.py         # Package namespace identifier
│   ├── ai_engine.py        # Gemini API client and conversational query parser
│   ├── voice.py            # Audio recording, transcription, and speech engines
│   ├── memory.py           # SQLite database queries and configurations manager
│   ├── security.py         # Network scanners, ipconfig, and Defender checks
│   ├── productivity.py     # Todo lists database CRUD executor
│   ├── files.py            # Local directory browsers and text editors
│   ├── dashboard.py        # CPU, RAM, and Power hardware monitors
│   ├── processor.py        # NLU intent parser and session runtime tracker
│   └── response.py         # Formatted diagnostic dashboards and styled panels
│
└── data/                   # Data storage partition for memory caches
    ├── .gitkeep            # Directory structure tracker
    ├── agent_t.db          # SQLite Database (Todos & Memories)
    ├── agent_t.log         # Core activity logs (Generated)
    ├── history.txt         # Saved command history logs (Generated)
    └── user_profile.json   # Persistent settings (Generated)
```

---

## Requirements

- **Python**: 3.11 or higher
- **Operating System**: Windows (optimizations implemented for subprocess paths, battery checks, and WMI)
- **Dependencies**: Declared in `requirements.txt` (`colorama`, `psutil`, `google-generativeai`, `pyttsx3`, `SpeechRecognition`).

---

## Installation

1. **Clone or Copy** the repository files to your desired folder location (e.g. `E:\PROJECTS\JARVIS`).
2. **Open your terminal** (Command Prompt or PowerShell) and navigate to the project directory:
   ```cmd
   cd /d E:\PROJECTS\JARVIS
   ```
3. **Install dependencies** using `pip`:
   ```cmd
   pip install -r requirements.txt
   ```

---

## Usage

To start AGENT-T, run the following command in your terminal:
```cmd
python main.py
```

### Capabilities Directory

AGENT-T matches natural queries to the following capabilities:

| Category | Protocol Command / Examples | Action |
| :--- | :--- | :--- |
| **SYSTEM** | `time` / `"what time is it?"` | Current system clock time |
| | `date` / `"what date is it?"` | Full calendar date |
| | `system info` / `"specs"`, `"computer info"` | Host specifications & interpreter info |
| | `battery` / `"battery status"`, `"charge remaining"` | Battery level and charging status |
| | `status` / `"diagnostic report"`, `"system status"` | Telemetry dashboard showing CPU, RAM, and runtime |
| **APPLICATION** | `open chrome` / `"launch chrome"`, `"open browser"` | Launch Google Chrome browser |
| | `open notepad` / `"launch notepad"`, `"start notepad"` | Open standard Notepad text editor |
| | `open calculator` / `"calculator"`, `"calc"` | Open desktop Calculator |
| **WEB** | `search <query>` / `"google <query>"` | Perform Google search in host browser |
| | `weather` / `"weather report"` | Print mock local weather conditions |
| | `news` / `"tech news"` | Pull current local mock news feed |
| **PRODUCTIVITY** | `create note` / `"take note <content>"` | Record and save a note with timestamp |
| | `read note` / `"view notes"` | Display notes file archive |
| | `history` / `"past commands"` | Show entered command history logs |
| | `todo add <task>` / `todo add` | Add task to SQLite database |
| | `todo list` / `todos` | List active tasks in database |
| | `todo remove <id>` / `todo delete <id>` | Delete task from database |
| **FILES** | `list files` / `dir` / `ls` / `list files <path>` | List directories and files |
| | `open file <path>` | Launch a file in the host OS |
| | `create file <path> <content>` | Create a new text file |
| | `read file <path>` | Display the text file contents safely |
| **SECURITY** | `scan ports` / `scan ports <host>` | Scan loopback/target TCP ports 1-100 |
| | `network info` / `ipconfig` | Fetch IP, gateway, and adapters |
| | `system security check` / `security check` | Run audits checking admin mode, AV, and Firewall |
| **AI / INFO** | `who are you` / `"introduce yourself"` | Review AGENT-T specifications |
| | `motivate me` / `"inspiration"` | Retrieve a random motivational directive |
| | `quote` / `"inspiring quote"` | Retrieve a general tech/science quote |
| | `remember <fact>` / `"remember that I like math"` | Commit fact parameter to SQLite database |
| | `recall` / `"what do you remember"` | Retrieve remembered facts list |
| | `who am i` | Retrieve user profile metadata |
| | `voice` / `voice mode` | Enables microphone speech listener |
| | `clear` / `"cls"` | Clear the terminal viewport |
| | `help` | Displays Capabilities Menu |
| | `exit` / `"quit"` | Terminates current session |

---

## Future Roadmap

- **Voice Wake-Word Continuous Listener**: Add background audio streams checking wake words continuously.
- **Local LLM Models (Ollama)**: Enable running fully offline AI models (such as Llama 3 or Phi 3) via local pipelines.
- **Computer Vision (OpenCV)**: Capture camera streams for login locks and user detection.
- **Autonomous Script Agent**: Construct, run, and self-correct scripts to achieve tasks.
