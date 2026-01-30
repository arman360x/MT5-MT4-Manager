"""Terminal launch functionality"""

import subprocess
import time
import threading
from pathlib import Path
from typing import Optional, Callable
from dataclasses import dataclass
from enum import Enum

from .process_manager import get_process_manager, TerminalStatus
from .config import AccountConfig, get_config
from ..utils.validators import validate_account_config, sanitize_input


class LaunchResult(Enum):
    """Result of a launch attempt"""
    SUCCESS = "success"
    ALREADY_RUNNING = "already_running"
    INVALID_CONFIG = "invalid_config"
    TERMINAL_NOT_FOUND = "terminal_not_found"
    LAUNCH_FAILED = "launch_failed"


@dataclass
class LaunchResponse:
    """Response from a launch attempt"""
    result: LaunchResult
    message: str
    pid: Optional[int] = None


class TerminalLauncher:
    """Handles launching MT4/MT5 terminals"""

    def __init__(self):
        self.process_manager = get_process_manager()
        self._launch_callbacks: list[Callable] = []

    def launch_terminal(
            self,
            terminal_type: str,
            account_index: int,
            config: AccountConfig
    ) -> LaunchResponse:
        """Launch a single terminal with the given configuration"""

        # Validate configuration
        valid, errors = validate_account_config({
            'login': config.login,
            'password': config.get_password(),
            'server': config.server,
            'terminal_path': config.terminal_path
        }, terminal_type)

        if not valid:
            return LaunchResponse(
                result=LaunchResult.INVALID_CONFIG,
                message=f"Invalid configuration: {', '.join(errors)}"
            )

        terminal_path = Path(config.terminal_path)
        if not terminal_path.exists():
            return LaunchResponse(
                result=LaunchResult.TERMINAL_NOT_FOUND,
                message=f"Terminal not found at: {terminal_path}"
            )

        # Check if already running
        if self.process_manager.is_terminal_already_running(
                config.terminal_path, config.login
        ):
            return LaunchResponse(
                result=LaunchResult.ALREADY_RUNNING,
                message=f"Terminal already running for login {config.login}"
            )

        # Set status to launching
        self.process_manager.set_launching(terminal_type, account_index)
        self._notify_launch_event(terminal_type, account_index, "launching")

        try:
            # Sanitize inputs
            login = sanitize_input(config.login)
            password = config.get_password()
            server = sanitize_input(config.server)

            # Build command line arguments
            args = [
                str(terminal_path),
                f"/login:{login}",
                f"/password:{password}",
                f"/server:{server}"
            ]

            # Launch the terminal
            process = subprocess.Popen(
                args,
                cwd=terminal_path.parent,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
            )

            # Give it a moment to start
            time.sleep(0.5)

            # Check if process started successfully
            if process.poll() is None:
                self.process_manager.register_process(
                    terminal_type,
                    account_index,
                    process.pid,
                    str(terminal_path)
                )
                self._notify_launch_event(terminal_type, account_index, "success")

                return LaunchResponse(
                    result=LaunchResult.SUCCESS,
                    message=f"Terminal launched successfully",
                    pid=process.pid
                )
            else:
                self.process_manager.set_error(terminal_type, account_index)
                self._notify_launch_event(terminal_type, account_index, "failed")
                return LaunchResponse(
                    result=LaunchResult.LAUNCH_FAILED,
                    message="Terminal process exited immediately"
                )

        except Exception as e:
            self.process_manager.set_error(terminal_type, account_index)
            self._notify_launch_event(terminal_type, account_index, "failed")
            return LaunchResponse(
                result=LaunchResult.LAUNCH_FAILED,
                message=f"Launch failed: {str(e)}"
            )

    def launch_multiple(
            self,
            accounts: list[tuple[str, int, AccountConfig]],
            delay: int = 3,
            progress_callback: Optional[Callable[[str, int, str], None]] = None
    ) -> list[tuple[str, int, LaunchResponse]]:
        """Launch multiple terminals with a delay between each"""
        results = []

        for i, (terminal_type, index, config) in enumerate(accounts):
            if progress_callback:
                progress_callback(terminal_type, index, "launching")

            response = self.launch_terminal(terminal_type, index, config)
            results.append((terminal_type, index, response))

            if progress_callback:
                status = "success" if response.result == LaunchResult.SUCCESS else "failed"
                progress_callback(terminal_type, index, status)

            # Add delay between launches (except for the last one)
            if i < len(accounts) - 1 and delay > 0:
                time.sleep(delay)

        return results

    def launch_multiple_async(
            self,
            accounts: list[tuple[str, int, AccountConfig]],
            delay: int = 3,
            progress_callback: Optional[Callable[[str, int, str], None]] = None,
            completion_callback: Optional[Callable[[list], None]] = None
    ):
        """Launch multiple terminals asynchronously"""

        def _launch_thread():
            results = self.launch_multiple(accounts, delay, progress_callback)
            if completion_callback:
                completion_callback(results)

        thread = threading.Thread(target=_launch_thread, daemon=True)
        thread.start()
        return thread

    def stop_terminal(self, terminal_type: str, account_index: int) -> bool:
        """Stop a specific terminal"""
        return self.process_manager.stop_process(terminal_type, account_index)

    def stop_all_terminals(self) -> int:
        """Stop all terminals"""
        return self.process_manager.stop_all()

    def get_terminal_status(self, terminal_type: str, account_index: int) -> TerminalStatus:
        """Get the status of a terminal"""
        return self.process_manager.get_status(terminal_type, account_index)

    def add_launch_callback(self, callback: Callable[[str, int, str], None]):
        """Add a callback for launch events"""
        self._launch_callbacks.append(callback)

    def remove_launch_callback(self, callback: Callable):
        """Remove a launch callback"""
        if callback in self._launch_callbacks:
            self._launch_callbacks.remove(callback)

    def _notify_launch_event(self, terminal_type: str, account_index: int, event: str):
        """Notify all callbacks of a launch event"""
        for callback in self._launch_callbacks:
            try:
                callback(terminal_type, account_index, event)
            except Exception as e:
                print(f"Error in launch callback: {e}")


# Global launcher instance
_launcher: Optional[TerminalLauncher] = None


def get_launcher() -> TerminalLauncher:
    """Get or create the global launcher"""
    global _launcher
    if _launcher is None:
        _launcher = TerminalLauncher()
    return _launcher


def quick_launch_all(delay: int = 3) -> list[tuple[str, int, LaunchResponse]]:
    """Quick launch all enabled accounts"""
    config = get_config()
    launcher = get_launcher()
    accounts = config.get_all_enabled_accounts()
    return launcher.launch_multiple(accounts, delay)


def quick_launch_mt4(delay: int = 3) -> list[tuple[str, int, LaunchResponse]]:
    """Quick launch all enabled MT4 accounts"""
    config = get_config()
    launcher = get_launcher()
    accounts = [
        ("MT4", i, acc)
        for i, acc in enumerate(config.mt4_accounts)
        if acc.enabled
    ]
    return launcher.launch_multiple(accounts, delay)


def quick_launch_mt5(delay: int = 3) -> list[tuple[str, int, LaunchResponse]]:
    """Quick launch all enabled MT5 accounts"""
    config = get_config()
    launcher = get_launcher()
    accounts = [
        ("MT5", i, acc)
        for i, acc in enumerate(config.mt5_accounts)
        if acc.enabled
    ]
    return launcher.launch_multiple(accounts, delay)
