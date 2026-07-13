"""
Files module for AGENT-T.
Handles local directory lookups, file creation, file reading, and OS file launch operations.
Includes robust path traversal security mitigations.
"""

import os
import platform
import subprocess
from typing import List, Tuple, Union

from modules import response, utilities

def is_safe_path(path: str) -> bool:
    """
    Validates that a path is safe and prevents path traversal out of the workspace directory.
    """
    workspace_abs = ""
    target_abs = ""
    common = ""
    try:
        workspace_abs = os.path.normcase(os.path.abspath("."))
        target_abs = os.path.normcase(os.path.abspath(path))
        
        # Check if target resides within workspace folder
        common = os.path.commonpath([workspace_abs, target_abs])
        return os.path.normcase(common) == workspace_abs
    except Exception:
        return False

def list_files(directory_path: str = ".") -> List[Tuple[str, str, int]]:
    """
    Lists directories and files inside the specified target path.
    
    Args:
        directory_path (str): The folder path to inspect.
        
    Returns:
        List[Tuple[str, str, int]]: List of tuples containing (filename, type [File/Directory], size_bytes).
    """
    items = []
    is_dir = ""
    size = 0
    
    if not is_safe_path(directory_path):
        try:
            utilities.log_warning(f"Path traversal blocked on list directory command: '{directory_path}'")
        except Exception:
            pass
        try:
            response.print_system_warning(
                reason=f"Path Traversal Attempt: '{directory_path}'",
                recommendation="Access is restricted to current workspace files and folders.",
                status="Blocked"
            )
        except Exception:
            pass
        return []
        
    try:
        if not os.path.exists(directory_path):
            return []
    except Exception:
        return []
        
    try:
        for entry in os.scandir(directory_path):
            try:
                is_dir = "Directory" if entry.is_dir() else "File"
                size = 0 if entry.is_dir() else entry.stat().st_size
                items.append((entry.name, is_dir, size))
            except Exception:
                # Skip files with locked permissions
                pass
    except Exception as e:
        try:
            utilities.log_error(f"Failed to list directory contents: {e}")
        except Exception:
            pass
        
    # Sort: Directories first, then alphabetically
    try:
        items.sort(key=lambda x: (x[1] != "Directory", x[0].lower()))
    except Exception:
        pass
    return items

def create_file(file_path: str, content: str) -> bool:
    """
    Creates or overwrites a text file with the specified content.
    
    Args:
        file_path (str): Target file name or path.
        content (str): Text content to write.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    directory = ""
    if not is_safe_path(file_path):
        try:
            utilities.log_warning(f"Path traversal blocked on write file command: '{file_path}'")
        except Exception:
            pass
        try:
            response.print_system_warning(
                reason=f"Path Traversal Attempt: '{file_path}'",
                recommendation="Access is restricted to current workspace files and folders.",
                status="Blocked"
            )
        except Exception:
            pass
        return False
        
    try:
        # Resolve any directory path
        directory = os.path.dirname(file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
            
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        try:
            utilities.log_info(f"File created successfully: '{file_path}'")
        except Exception:
            pass
        return True
    except Exception as e:
        try:
            utilities.log_error(f"Failed to create file '{file_path}': {e}")
        except Exception:
            pass
        return False

def read_file(file_path: str, max_chars: int = 10000) -> Union[str, bool]:
    """
    Reads the content of a text file safely up to a maximum number of characters.
    
    Args:
        file_path (str): Target file path.
        max_chars (int): Maximum characters to read.
        
    Returns:
        Union[str, bool]: The text contents, or False if error.
    """
    content = ""
    if not is_safe_path(file_path):
        try:
            utilities.log_warning(f"Path traversal blocked on read file command: '{file_path}'")
        except Exception:
            pass
        try:
            response.print_system_warning(
                reason=f"Path Traversal Attempt: '{file_path}'",
                recommendation="Access is restricted to current workspace files and folders.",
                status="Blocked"
            )
        except Exception:
            pass
        return False
        
    try:
        if not os.path.exists(file_path):
            return False
        if os.path.isdir(file_path):
            return False
    except Exception:
        return False
        
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(max_chars + 1)
            
        if len(content) > max_chars:
            return content[:max_chars] + "\n\n... [TRUNCATED BY AGENT-T FILE SYSTEM SECURITY LIMIT] ..."
        return content
    except Exception as e:
        try:
            utilities.log_error(f"Failed to read file '{file_path}': {e}")
        except Exception:
            pass
        return False

def open_file(file_path: str) -> bool:
    """
    Launches a file or application using the operating system's default handler.
    On Windows, this uses os.startfile.
    
    Args:
        file_path (str): The path to the file to open.
        
    Returns:
        bool: True if launched successfully, False otherwise.
    """
    if not is_safe_path(file_path):
        try:
            utilities.log_warning(f"Path traversal blocked on open file handler command: '{file_path}'")
        except Exception:
            pass
        try:
            response.print_system_warning(
                reason=f"Path Traversal Attempt: '{file_path}'",
                recommendation="Access is restricted to current workspace files and folders.",
                status="Blocked"
            )
        except Exception:
            pass
        return False
        
    try:
        if not os.path.exists(file_path):
            return False
    except Exception:
        return False
        
    try:
        if platform.system().lower() == "windows":
            os.startfile(file_path)
        elif platform.system().lower() == "darwin":
            subprocess.Popen(["open", file_path])
        else:
            subprocess.Popen(["xdg-open", file_path])
        try:
            utilities.log_info(f"Spawned OS default opener for file: '{file_path}'")
        except Exception:
            pass
        return True
    except Exception as e:
        try:
            utilities.log_error(f"Failed to launch OS file handler for '{file_path}': {e}")
        except Exception:
            pass
        return False
