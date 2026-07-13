"""
Actions module for AGENT-T.
Contains execution logic for automation actions, queries, system diagnostics, and content databases.
"""

import datetime
import json
import os
import platform
import random
import socket
import subprocess
import sys
import urllib.parse
import webbrowser
from typing import Dict, List

# List of developer, science, and AI jokes
JOKES: List[str] = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "How many programmers does it take to change a light bulb? None, that's a hardware problem.",
    "There are 10 types of people in the world: those who understand binary, and those who don't.",
    "Why did the programmer quit his job? Because he didn't get arrays.",
    "A SQL query walks into a bar, walks up to two tables and asks, 'Can I join you?'",
    "Why do Java programmers have to wear glasses? Because they don't C#.",
    "What is a programmer's favorite hangout place? Foo Bar.",
    "Why did the database administrator leave his wife? She had too many foreign keys.",
    "How do you tell an introverted computer scientist from an extroverted one? The extroverted one looks at your shoes when talking to you.",
    "What's the best thing about a Boolean? Even if you are wrong, you are only off by a bit.",
    "An optimist says: 'The glass is half full.' A pessimist says: 'The glass is half empty.' A programmer says: 'The glass is twice as large as it needs to be.'",
    "Why was the computer cold? It left its Windows open.",
    "What do you call a programmer from Finland? Nerdic.",
    "Why did the developer go broke? Because he used up all his cache.",
    "To understand what recursion is, you must first understand what recursion is.",
    "Where is the best place to hide a body? Page two of Google search results.",
    "Why did the functions stop calling each other? Because they had too many arguments.",
    "What do you call 8 Hobbits? A Hobyte.",
    "A machine learning model walks into a bar. The bartender asks, 'What'll you have?' The model says, 'I'll have what everyone else is having. I'm training on consensus.'",
    "Why did the AI go to therapy? It had too many hidden layers and deep regression.",
    "What is an AI's favorite classical composer? Bach, because of all the algorithmic patterns.",
    "Why are assembly programmers always wet? Because they work below C-level."
]

# List of motivational quotes
MOTIVATIONAL_QUOTES: List[str] = [
    "The only way to do great work is to love what you do. - Steve Jobs",
    "It always seems impossible until it's done. - Nelson Mandela",
    "Success is not final, failure is not fatal: it is the courage to continue that counts. - Winston Churchill",
    "Believe you can and you're halfway there. - Theodore Roosevelt",
    "Don't watch the clock; do what it does. Keep going. - Sam Levenson",
    "The secret of getting ahead is getting started. - Mark Twain",
    "The future depends on what you do today. - Mahatma Gandhi",
    "Quality is not an act, it is a habit. - Aristotle",
    "You miss 100% of the shots you don't take. - Wayne Gretzky",
    "You are never too old to set another goal or to dream a new dream. - C.S. Lewis",
    "We may encounter many defeats but we must not be defeated. - Maya Angelou",
    "The best way to predict your future is to create it. - Peter Drucker"
]

# List of general quotes (science, technology, philosophy)
INSPIRATIONAL_QUOTES: List[str] = [
    "The best way to predict the future is to invent it. - Alan Kay",
    "Simplicity is the soul of efficiency. - Austin Freeman",
    "Make it work, make it right, make it fast. - Kent Beck",
    "Computers are good at following instructions, but not at reading your mind. - Donald Knuth",
    "Programs must be written for people to read, and only incidentally for machines to execute. - Abelson & Sussman",
    "Talk is cheap. Show me the code. - Linus Torvalds",
    "Technology is a useful servant but a dangerous master. - Christian Lous Lange",
    "It has become appallingly obvious that our technology has exceeded our humanity. - Albert Einstein",
    "Science is what you know, philosophy is what you don't know. - Bertrand Russell",
    "The art of simplicity is a puzzle of complexity. - Douglas Horton",
    "The function of good software is to make the complex appear to be simple. - Grady Booch"
]

def open_chrome() -> bool:
    """
    Attempts to launch Google Chrome browser.
    Falls back to the system default browser if Chrome executable is not found.
    
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # 'start chrome' uses Windows shell to launch Chrome
        subprocess.Popen("start chrome", shell=True)
        return True
    except Exception:
        try:
            return bool(webbrowser.open("https://www.google.com"))
        except Exception:
            return False

def open_notepad() -> bool:
    """
    Launches Notepad editor.
    
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        subprocess.Popen("notepad.exe")
        return True
    except Exception:
        return False

def open_calculator() -> bool:
    """
    Launches the default Windows calculator application.
    
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        subprocess.Popen("calc.exe")
        return True
    except Exception:
        return False

def search_query(query: str) -> bool:
    """
    Launches a Google search for the specified query in the default browser.
    
    Args:
        query (str): The search terms.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    encoded_query = ""
    url = ""
    try:
        if not query.strip():
            return False
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        return bool(webbrowser.open(url))
    except Exception:
        return False

def get_time() -> str:
    """
    Retrieves the current system time in a user-friendly 12-hour format.
    
    Returns:
        str: Formatted time string.
    """
    try:
        return datetime.datetime.now().strftime("%I:%M:%S %p")
    except Exception:
        return "Unknown Time"

def get_date() -> str:
    """
    Retrieves the current date in a full text format.
    
    Returns:
        str: Formatted date string.
    """
    try:
        return datetime.datetime.now().strftime("%B %d, %Y")
    except Exception:
        return "Unknown Date"

def get_system_info() -> Dict[str, str]:
    """
    Gathers key system specifications.
    
    Returns:
        Dict[str, str]: Dictionary containing OS, Machine, Processor, and Python version details.
    """
    system_details = {
        "Operating System": "Unknown OS",
        "Machine Name": "Unknown Node",
        "Processor": "Unknown Processor",
        "Python Version": "Unknown Python"
    }
    try:
        system_details["Operating System"] = f"{platform.system()} {platform.release()}"
        system_details["Machine Name"] = platform.node()
        system_details["Processor"] = platform.processor() or "Unknown"
        system_details["Python Version"] = sys.version.split()[0]
    except Exception:
        pass
    return system_details

def get_joke() -> str:
    """
    Retrieves a random joke from the built-in catalog.
    
    Returns:
        str: A joke string.
    """
    try:
        return random.choice(JOKES)
    except Exception:
        return "No jokes catalog loaded."

def get_battery_status() -> Dict[str, str]:
    """
    Retrieves the system battery information using PowerShell CIM commands on Windows.
    Falls back to a default value for desktop PCs with no battery.
    
    Returns:
        Dict[str, str]: Dictionary with battery details.
    """
    cmd = ""
    result = None
    data = {}
    charge = 100
    status_code = 2
    status_desc = "Unknown"
    
    try:
        if platform.system().lower() == "windows":
            # Run PowerShell command to extract battery charge and status code as JSON
            cmd = 'powershell -Command "Get-CimInstance -ClassName Win32_Battery | Select-Object EstimatedChargeRemaining, BatteryStatus | ConvertTo-Json"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                data = json.loads(result.stdout)
                
                # Check for list array output (in case of multiple batteries)
                if isinstance(data, list):
                    if len(data) > 0:
                        data = data[0]
                    else:
                        raise ValueError("Empty battery list returned")
                        
                charge = data.get("EstimatedChargeRemaining", 100)
                status_code = data.get("BatteryStatus", 2)
                
                # WMI Win32_Battery BatteryStatus descriptions
                status_map = {
                    1: "Discharging",
                    2: "Connected to AC Power",
                    3: "Fully Charged",
                    4: "Low",
                    5: "Critical",
                    6: "Charging",
                    7: "Charging (High)",
                    8: "Charging (Low)",
                    9: "Charging (Critical)",
                    10: "Undefined",
                    11: "Partially Charged"
                }
                status_desc = status_map.get(status_code, "Unknown")
                return {
                    "percentage": f"{charge}%",
                    "status": status_desc,
                    "is_present": "True"
                }
    except Exception as e:
        try:
            from modules import utilities
            utilities.log_error(f"Error checking battery status: {e}")
        except Exception:
            pass
        
    return {
        "percentage": "100%",
        "status": "AC Power (No battery detected)",
        "is_present": "False"
    }

def check_internet_connection() -> bool:
    """
    Checks if there is an active internet connection by opening a socket connection
    to Google's public DNS server (8.8.8.8) on port 53.
    
    Returns:
        bool: True if connection succeeded, False otherwise.
    """
    s = None
    try:
        # Connect to Google DNS (8.8.8.8) with 1.5 seconds timeout
        socket.setdefaulttimeout(1.5)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("8.8.8.8", 53))
        s.close()
        return True
    except Exception:
        if s is not None:
            try:
                s.close()
            except Exception:
                pass
        return False

def get_motivational_quote() -> str:
    """
    Gets a random motivational quote.
    """
    try:
        return random.choice(MOTIVATIONAL_QUOTES)
    except Exception:
        return "Keep learning and building."

def get_inspiring_quote() -> str:
    """
    Gets a random tech, science, or philosophical quote.
    """
    try:
        return random.choice(INSPIRATIONAL_QUOTES)
    except Exception:
        return "Simplicity is key."

def create_note(content: str) -> bool:
    """
    Appends a new text note with a timestamp to data/notes.txt.
    
    Args:
        content (str): The note content.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    timestamp = ""
    try:
        os.makedirs("data", exist_ok=True)
        with open("data/notes.txt", "a", encoding="utf-8") as f:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {content}\n")
        return True
    except Exception:
        return False

def read_notes() -> List[str]:
    """
    Reads and returns all notes recorded in data/notes.txt.
    
    Returns:
        List[str]: List of note string lines.
    """
    notes_path = "data/notes.txt"
    try:
        if not os.path.exists(notes_path):
            return []
        with open(notes_path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except Exception:
        return []

def get_identity_response() -> str:
    """
    Returns the official AGENT-T identity statement.
    """
    return (
        "I am AGENT-T,\n"
        "an Autonomous General Executive Neural Technology platform.\n\n"
        "My purpose is to assist with productivity,\n"
        "automation, research, system management,\n"
        "and future AI-powered operations."
    )
