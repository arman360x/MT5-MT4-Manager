"""Process management for tracking terminal instances"""

import psutil
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Callable
from enum import Enum


class TerminalStatus(Enum):
    """Terminal status enumeration"""
    DISCONNECTED = "Disconnected"
    LAUNCHING = "Launching"
    RUNNING = "Running"
    STOPPED = "Stopped"
    ERROR = "Error"


@dataclass
class TerminalProcess:
    """Represents a tracked terminal process"""
    terminal_type: str  # MT4 or MT5
    account_index: int
    pid: Optional[int] = None
    status: TerminalStatus = TerminalStatus.DISCONNECTED
    launch_time: Optional[datetime] = None
    terminal_path: str = ""

    def is_running(self) -> bool:
        """Check if the process is still running"""
        if self.pid is None:
            return False
        try:
            proc = psutil.Process(self.pid)
            return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False


class ProcessManager:
    """Manages terminal processes"""

    def __init__(self):
        self._processes: dict[str, TerminalProcess] = {}
        self._status_callbacks: list[Callable] = []

    def _get_key(self, terminal_type: str, account_index: int) -> str:
        """Generate a unique key for the terminal"""
        return f"{terminal_type}_{account_index}"

    def register_process(self, terminal_type: str, account_index: int, pid: int, terminal_path: str):
        """Register a new terminal process"""
        key = self._get_key(terminal_type, account_index)
        self._processes[key] = TerminalProcess(
            terminal_type=terminal_type,
            account_index=account_index,
            pid=pid,
            status=TerminalStatus.RUNNING,
            launch_time=datetime.now(),
            terminal_path=terminal_path
        )
        self._notify_status_change(terminal_type, account_index, TerminalStatus.RUNNING)

    def set_launching(self, terminal_type: str, account_index: int):
        """Set terminal status to launching"""
        key = self._get_key(terminal_type, account_index)
        if key not in self._processes:
            self._processes[key] = TerminalProcess(
                terminal_type=terminal_type,
                account_index=account_index
            )
        self._processes[key].status = TerminalStatus.LAUNCHING
        self._notify_status_change(terminal_type, account_index, TerminalStatus.LAUNCHING)

    def set_error(self, terminal_type: str, account_index: int):
        """Set terminal status to error"""
        key = self._get_key(terminal_type, account_index)
        if key not in self._processes:
            self._processes[key] = TerminalProcess(
                terminal_type=terminal_type,
                account_index=account_index
            )
        self._processes[key].status = TerminalStatus.ERROR
        self._processes[key].pid = None
        self._notify_status_change(terminal_type, account_index, TerminalStatus.ERROR)

    def unregister_process(self, terminal_type: str, account_index: int):
        """Unregister a terminal process"""
        key = self._get_key(terminal_type, account_index)
        if key in self._processes:
            self._processes[key].status = TerminalStatus.DISCONNECTED
            self._processes[key].pid = None
        self._notify_status_change(terminal_type, account_index, TerminalStatus.DISCONNECTED)

    def get_process(self, terminal_type: str, account_index: int) -> Optional[TerminalProcess]:
        """Get a terminal process by type and index"""
        key = self._get_key(terminal_type, account_index)
        return self._processes.get(key)

    def get_status(self, terminal_type: str, account_index: int) -> TerminalStatus:
        """Get the status of a terminal"""
        proc = self.get_process(terminal_type, account_index)
        if proc is None:
            return TerminalStatus.DISCONNECTED

        # Verify the process is still running
        if proc.pid and not proc.is_running():
            proc.status = TerminalStatus.STOPPED
            proc.pid = None

        return proc.status

    def get_pid(self, terminal_type: str, account_index: int) -> Optional[int]:
        """Get the PID of a terminal"""
        proc = self.get_process(terminal_type, account_index)
        return proc.pid if proc else None

    def is_running(self, terminal_type: str, account_index: int) -> bool:
        """Check if a terminal is running"""
        proc = self.get_process(terminal_type, account_index)
        return proc is not None and proc.is_running()

    def stop_process(self, terminal_type: str, account_index: int) -> bool:
        """Stop a terminal process"""
        proc = self.get_process(terminal_type, account_index)
        if proc is None or proc.pid is None:
            return False

        try:
            process = psutil.Process(proc.pid)
            process.terminate()
            try:
                process.wait(timeout=5)
            except psutil.TimeoutExpired:
                process.kill()

            self.unregister_process(terminal_type, account_index)
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            print(f"Error stopping process: {e}")
            self.unregister_process(terminal_type, account_index)
            return False

    def stop_all(self) -> int:
        """Stop all terminal processes"""
        stopped = 0
        for key, proc in list(self._processes.items()):
            if proc.pid and self.stop_process(proc.terminal_type, proc.account_index):
                stopped += 1
        return stopped

    def get_running_count(self) -> int:
        """Get the number of running terminals"""
        count = 0
        for proc in self._processes.values():
            if proc.is_running():
                count += 1
        return count

    def refresh_all_status(self):
        """Refresh status of all tracked processes"""
        for key, proc in self._processes.items():
            if proc.pid and not proc.is_running():
                proc.status = TerminalStatus.STOPPED
                proc.pid = None
                self._notify_status_change(proc.terminal_type, proc.account_index, TerminalStatus.STOPPED)

    def add_status_callback(self, callback: Callable[[str, int, TerminalStatus], None]):
        """Add a callback for status changes"""
        self._status_callbacks.append(callback)

    def remove_status_callback(self, callback: Callable):
        """Remove a status callback"""
        if callback in self._status_callbacks:
            self._status_callbacks.remove(callback)

    def _notify_status_change(self, terminal_type: str, account_index: int, status: TerminalStatus):
        """Notify all callbacks of a status change"""
        for callback in self._status_callbacks:
            try:
                callback(terminal_type, account_index, status)
            except Exception as e:
                print(f"Error in status callback: {e}")

    def is_terminal_already_running(self, terminal_path: str, login: str) -> bool:
        """Check if a terminal with the same path and login is already running"""
        terminal_path = Path(terminal_path).resolve()

        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
            try:
                if proc.info['exe']:
                    proc_path = Path(proc.info['exe']).resolve()
                    if proc_path == terminal_path:
                        cmdline = proc.info.get('cmdline', [])
                        if cmdline:
                            cmdline_str = ' '.join(cmdline)
                            if f'/login:{login}' in cmdline_str or f'/login={login}' in cmdline_str:
                                return True
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        return False


# Global process manager instance
_process_manager: Optional[ProcessManager] = None


def get_process_manager() -> ProcessManager:
    """Get or create the global process manager"""
    global _process_manager
    if _process_manager is None:
        _process_manager = ProcessManager()
    return _process_manager
