"""
Memory module for AGENT-T.
Coordinates SQLite database operations for productivity and factual records,
as well as JSON-based user configuration profiles.
"""

import datetime
import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Tuple

from modules import utilities

PROFILE_PATH = Path("data/user_profile.json")
DB_PATH = Path("data/agent_t.db")

# ====================================================
# USER CONFIG / PROFILE PERSISTENCE (JSON)
# ====================================================

def initialize_memory() -> Dict[str, Any]:
    """
    Ensures that the profile JSON file exists and has valid values.
    Increments the system activation count.
    
    Returns:
        Dict[str, Any]: The loaded or newly created user profile.
    """
    profile = {}
    loaded = {}
    default_profile = {
        "user_name": "Agent",
        "codename": "Operator",
        "activation_count": 0,
        "first_boot": "",
        "preferences": {
            "console_theme": "cyan_hologram",
            "typewriter_speed": "default"
        }
    }
    
    try:
        os.makedirs("data", exist_ok=True)
    except Exception:
        pass
        
    try:
        default_profile["first_boot"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        default_profile["first_boot"] = "Unknown Timestamp"
        
    profile = default_profile.copy()
    
    try:
        if PROFILE_PATH.exists():
            with open(PROFILE_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    for k, v in loaded.items():
                        if isinstance(v, dict) and k in profile and isinstance(profile[k], dict):
                            profile[k].update(v)
                        else:
                            profile[k] = v
    except Exception:
        pass

    try:
        profile["activation_count"] = int(profile.get("activation_count", 0)) + 1
    except Exception:
        profile["activation_count"] = 1
        
    save_profile(profile)
    
    # Initialize SQLite schema
    try:
        initialize_sqlite_db()
    except Exception:
        pass
        
    return profile

def get_profile() -> Dict[str, Any]:
    """
    Loads and returns the user profile dictionary.
    """
    profile_data = {}
    try:
        if not PROFILE_PATH.exists():
            return initialize_memory()
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            profile_data = json.load(f)
            if isinstance(profile_data, dict):
                return profile_data
    except Exception:
        pass
    return initialize_memory()

def save_profile(profile: Dict[str, Any]) -> bool:
    """
    Writes the given profile dataset back to data/user_profile.json.
    """
    try:
        os.makedirs("data", exist_ok=True)
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=4)
        return True
    except Exception:
        return False


# ====================================================
# SQLITE DATABASE MANAGER
# ====================================================

def get_db_connection():
    """
    Returns an open connection to the SQLite database at data/agent_t.db.
    """
    conn = None
    try:
        os.makedirs("data", exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        try:
            utilities.log_error(f"Failed to connect to SQLite: {e}")
        except Exception:
            pass
        return None

def initialize_sqlite_db() -> None:
    """
    Initializes the SQLite tables for storing todos and user memory facts.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            
            # Create Todos table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            
            # Create Memories table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fact TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            
            conn.commit()
    except Exception as e:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
        try:
            utilities.log_error(f"Failed to initialize SQLite database: {e}")
        except Exception:
            pass
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

def add_memory_fact(fact: str) -> bool:
    """
    Stores a new fact in the memories table.
    """
    conn = None
    cursor = None
    timestamp = ""
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                "INSERT INTO memories (fact, created_at) VALUES (?, ?)",
                (fact.strip(), timestamp)
            )
            conn.commit()
            return True
    except Exception as e:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
        try:
            utilities.log_error(f"Failed to insert memory fact: {e}")
        except Exception:
            pass
        return False
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return False

def get_memory_facts() -> List[str]:
    """
    Retrieves all facts stored in the database.
    """
    conn = None
    cursor = None
    rows = []
    facts = []
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            cursor.execute("SELECT fact FROM memories ORDER BY id DESC")
            rows = cursor.fetchall()
            if rows:
                facts = [row["fact"] for row in rows]
            return facts
    except Exception as e:
        try:
            utilities.log_error(f"Failed to fetch memories: {e}")
        except Exception:
            pass
        return []
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return []

def add_todo(task: str) -> bool:
    """
    Appends a new task to the todo table.
    """
    conn = None
    cursor = None
    timestamp = ""
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                "INSERT INTO todos (task, created_at) VALUES (?, ?)",
                (task.strip(), timestamp)
            )
            conn.commit()
            return True
    except Exception as e:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
        try:
            utilities.log_error(f"Failed to insert todo: {e}")
        except Exception:
            pass
        return False
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return False

def get_todos() -> List[Tuple[int, str]]:
    """
    Retrieves all active todo tasks from the database.
    """
    conn = None
    cursor = None
    rows = []
    todos = []
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            cursor.execute("SELECT id, task FROM todos ORDER BY id ASC")
            rows = cursor.fetchall()
            if rows:
                todos = [(row["id"], row["task"]) for row in rows]
            return todos
    except Exception as e:
        try:
            utilities.log_error(f"Failed to fetch todos: {e}")
        except Exception:
            pass
        return []
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return []

def remove_todo(todo_id: int) -> bool:
    """
    Removes a todo task from the database by ID.
    """
    conn = None
    cursor = None
    rows_affected = 0
    try:
        conn = get_db_connection()
        if conn is not None:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
            rows_affected = cursor.rowcount
            conn.commit()
            return rows_affected > 0
    except Exception as e:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
        try:
            utilities.log_error(f"Failed to delete todo {todo_id}: {e}")
        except Exception:
            pass
        return False
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return False
