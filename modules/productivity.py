"""
Productivity module for AGENT-T.
Coordinates todo task automation routines by interfacing with the memory module's SQLite database.
"""

from typing import List, Tuple
from modules import memory

def add_todo_task(task: str) -> bool:
    """
    Adds a new todo item to the SQLite database.
    
    Args:
        task (str): Task description.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    res = False
    try:
        if not task.strip():
            res = False
            return res
        res = memory.add_todo(task)
    except Exception:
        res = False
    return res

def list_todo_tasks() -> List[Tuple[int, str]]:
    """
    Retrieves the list of active tasks from the SQLite database.
    
    Returns:
        List[Tuple[int, str]]: List of (task_id, task_description) tuples.
    """
    tasks = []
    try:
        tasks = memory.get_todos()
    except Exception:
        tasks = []
    return tasks

def delete_todo_task(task_id_str: str) -> bool:
    """
    Removes a todo task from the database using its ID.
    
    Args:
        task_id_str (str): The ID of the task as a string.
        
    Returns:
        bool: True if task was deleted, False otherwise.
    """
    todo_id = 0
    res = False
    try:
        todo_id = int(task_id_str.strip())
        res = memory.remove_todo(todo_id)
    except ValueError:
        res = False
    except Exception:
        res = False
    return res
