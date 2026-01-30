"""Utility helper functions"""

import os
import sys
import winreg
from pathlib import Path
from datetime import datetime
from typing import Optional


def get_app_data_dir() -> Path:
    """Get the application data directory"""
    app_data = Path(os.environ.get('APPDATA', Path.home()))
    app_dir = app_data / 'MTLauncher'
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_config_path() -> Path:
    """Get the path to the config file"""
    return get_app_data_dir() / 'config.json'


def get_log_path() -> Path:
    """Get the path to the log file"""
    return get_app_data_dir() / 'launcher.log'


def format_timestamp(dt: datetime = None) -> str:
    """Format a datetime for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def find_mt4_installations() -> list[Path]:
    """Auto-detect MT4 terminal installations"""
    installations = []

    # Common installation paths
    common_paths = [
        Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')),
        Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)')),
        Path(os.environ.get('LOCALAPPDATA', '')),
        Path.home() / 'AppData' / 'Roaming',
    ]

    search_patterns = [
        '**/MetaTrader 4*/terminal.exe',
        '**/MT4*/terminal.exe',
        '**/terminal.exe',
    ]

    for base_path in common_paths:
        if not base_path.exists():
            continue
        for pattern in search_patterns:
            try:
                for found in base_path.glob(pattern):
                    if found.is_file() and found not in installations:
                        installations.append(found)
            except (PermissionError, OSError):
                continue

    # Also check registry
    try:
        reg_paths = _find_mt_from_registry("MetaTrader 4")
        installations.extend([p for p in reg_paths if p not in installations])
    except Exception:
        pass

    return installations


def find_mt5_installations() -> list[Path]:
    """Auto-detect MT5 terminal installations"""
    installations = []

    # Common installation paths
    common_paths = [
        Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')),
        Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)')),
        Path(os.environ.get('LOCALAPPDATA', '')),
        Path.home() / 'AppData' / 'Roaming',
    ]

    search_patterns = [
        '**/MetaTrader 5*/terminal64.exe',
        '**/MT5*/terminal64.exe',
        '**/terminal64.exe',
    ]

    for base_path in common_paths:
        if not base_path.exists():
            continue
        for pattern in search_patterns:
            try:
                for found in base_path.glob(pattern):
                    if found.is_file() and found not in installations:
                        installations.append(found)
            except (PermissionError, OSError):
                continue

    # Also check registry
    try:
        reg_paths = _find_mt_from_registry("MetaTrader 5")
        installations.extend([p for p in reg_paths if p not in installations])
    except Exception:
        pass

    return installations


def _find_mt_from_registry(app_name: str) -> list[Path]:
    """Search Windows registry for MT installations"""
    paths = []

    try:
        # Check uninstall registry keys
        reg_paths = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        ]

        for reg_path in reg_paths:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        subkey = winreg.OpenKey(key, subkey_name)
                        try:
                            display_name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                            if app_name.lower() in display_name.lower():
                                install_location = winreg.QueryValueEx(subkey, "InstallLocation")[0]
                                if install_location:
                                    terminal_name = "terminal.exe" if "4" in app_name else "terminal64.exe"
                                    terminal_path = Path(install_location) / terminal_name
                                    if terminal_path.exists():
                                        paths.append(terminal_path)
                        except (FileNotFoundError, OSError):
                            pass
                        finally:
                            winreg.CloseKey(subkey)
                    except (FileNotFoundError, OSError):
                        continue
                winreg.CloseKey(key)
            except (FileNotFoundError, OSError):
                continue
    except Exception:
        pass

    return paths


def resource_path(relative_path: str) -> Path:
    """Get absolute path to resource, works for dev and PyInstaller"""
    if hasattr(sys, '_MEIPASS'):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent.parent / 'assets'

    return base_path / relative_path


def add_to_startup(enable: bool = True):
    """Add or remove application from Windows startup"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE
        )

        app_name = "MTLauncher"

        if enable:
            exe_path = sys.executable
            if hasattr(sys, '_MEIPASS'):
                # Running as compiled exe
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{exe_path}"')
            else:
                # Running as script
                script_path = Path(__file__).parent.parent.parent / 'main.py'
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{exe_path}" "{script_path}"')
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass

        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Failed to modify startup: {e}")
        return False


def is_in_startup() -> bool:
    """Check if application is set to run at startup"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_QUERY_VALUE
        )
        try:
            winreg.QueryValueEx(key, "MTLauncher")
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            winreg.CloseKey(key)
            return False
    except Exception:
        return False
