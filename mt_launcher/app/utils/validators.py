"""Input validation utilities"""

import os
import re
from pathlib import Path


def validate_login_id(login_id: str) -> tuple[bool, str]:
    """Validate MT4/MT5 login ID (should be a positive integer)"""
    if not login_id:
        return False, "Login ID is required"

    if not login_id.strip().isdigit():
        return False, "Login ID must be a number"

    if int(login_id) <= 0:
        return False, "Login ID must be positive"

    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password (not empty)"""
    if not password:
        return False, "Password is required"

    if len(password) < 1:
        return False, "Password cannot be empty"

    return True, ""


def validate_server(server: str) -> tuple[bool, str]:
    """Validate server name"""
    if not server:
        return False, "Server name is required"

    if not server.strip():
        return False, "Server name cannot be empty"

    return True, ""


def validate_terminal_path(path: str, terminal_type: str = "MT4") -> tuple[bool, str]:
    """Validate terminal executable path"""
    if not path:
        return False, f"{terminal_type} terminal path is required"

    path_obj = Path(path)

    if not path_obj.exists():
        return False, f"Terminal not found at: {path}"

    if not path_obj.is_file():
        return False, "Path must be a file, not a directory"

    expected_name = "terminal.exe" if terminal_type == "MT4" else "terminal64.exe"
    if path_obj.name.lower() not in ["terminal.exe", "terminal64.exe"]:
        return False, f"Expected {expected_name}, got {path_obj.name}"

    return True, ""


def validate_account_config(config: dict, terminal_type: str = "MT4") -> tuple[bool, list[str]]:
    """Validate complete account configuration"""
    errors = []

    valid, msg = validate_login_id(config.get('login', ''))
    if not valid:
        errors.append(msg)

    valid, msg = validate_password(config.get('password', ''))
    if not valid:
        errors.append(msg)

    valid, msg = validate_server(config.get('server', ''))
    if not valid:
        errors.append(msg)

    valid, msg = validate_terminal_path(config.get('terminal_path', ''), terminal_type)
    if not valid:
        errors.append(msg)

    return len(errors) == 0, errors


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent command injection"""
    # Remove potentially dangerous characters for command line
    dangerous_chars = ['&', '|', ';', '`', '$', '(', ')', '{', '}', '[', ']', '<', '>', '\n', '\r']
    result = text
    for char in dangerous_chars:
        result = result.replace(char, '')
    return result.strip()


def is_valid_path_string(path: str) -> bool:
    """Check if a string is a valid path format"""
    if not path:
        return False

    # Check for invalid characters in Windows paths
    invalid_chars = ['<', '>', '|', '"', '?', '*']
    for char in invalid_chars:
        if char in path:
            return False

    return True
