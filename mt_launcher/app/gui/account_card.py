"""Account card widget for MT Launcher"""

import customtkinter as ctk
from typing import Callable, Optional
from .components import (
    COLORS, StatusIndicator, PasswordEntry, PathSelector,
    ServerCombobox, ActionButton
)
from ..core.config import AccountConfig
from ..core.process_manager import TerminalStatus


class AccountCard(ctk.CTkFrame):
    """Card widget for a single MT account"""

    def __init__(
            self,
            master,
            terminal_type: str,
            account_index: int,
            config: AccountConfig,
            on_launch: Optional[Callable] = None,
            on_stop: Optional[Callable] = None,
            on_config_change: Optional[Callable] = None,
            **kwargs
    ):
        super().__init__(
            master,
            fg_color=COLORS['bg_card'],
            corner_radius=10,
            **kwargs
        )

        self.terminal_type = terminal_type
        self.account_index = account_index
        self._config = config
        self._on_launch = on_launch
        self._on_stop = on_stop
        self._on_config_change = on_config_change

        self._build_ui()
        self._load_config()

    def _build_ui(self):
        """Build the card UI"""
        # Header frame
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=(15, 10))

        # Terminal type badge
        badge_color = COLORS['accent_blue'] if self.terminal_type == "MT4" else COLORS['accent_green']
        badge = ctk.CTkLabel(
            header_frame,
            text=self.terminal_type,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=badge_color,
            corner_radius=5,
            width=40,
            height=22
        )
        badge.pack(side="left")

        # Nickname entry
        self._nickname_entry = ctk.CTkEntry(
            header_frame,
            placeholder_text="Account name",
            width=150,
            height=28,
            fg_color="transparent",
            border_width=0,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self._nickname_entry.pack(side="left", padx=(10, 0))
        self._nickname_entry.bind("<FocusOut>", self._on_nickname_change)

        # Enable checkbox
        self._enabled_var = ctk.BooleanVar(value=True)
        self._enabled_checkbox = ctk.CTkCheckBox(
            header_frame,
            text="Enabled",
            variable=self._enabled_var,
            width=70,
            checkbox_width=18,
            checkbox_height=18,
            command=self._on_enabled_change
        )
        self._enabled_checkbox.pack(side="right")

        # Status indicator
        self._status_indicator = StatusIndicator(header_frame)
        self._status_indicator.pack(side="right", padx=(0, 15))

        # Form frame
        form_frame = ctk.CTkFrame(self, fg_color="transparent")
        form_frame.pack(fill="x", padx=15, pady=5)

        # Configure grid columns
        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(3, weight=1)

        # Row 1: Login and Password
        ctk.CTkLabel(
            form_frame,
            text="Login ID:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).grid(row=0, column=0, sticky="w", pady=5)

        self._login_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Account number",
            width=120,
            fg_color=COLORS['bg_input'],
            border_color=COLORS['border']
        )
        self._login_entry.grid(row=0, column=1, sticky="w", padx=(10, 20), pady=5)
        self._login_entry.bind("<FocusOut>", self._on_field_change)

        ctk.CTkLabel(
            form_frame,
            text="Password:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).grid(row=0, column=2, sticky="w", pady=5)

        self._password_entry = PasswordEntry(form_frame, width=160)
        self._password_entry.grid(row=0, column=3, sticky="w", padx=(10, 0), pady=5)

        # Row 2: Server
        ctk.CTkLabel(
            form_frame,
            text="Server:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).grid(row=1, column=0, sticky="w", pady=5)

        self._server_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Broker server name",
            width=300,
            fg_color=COLORS['bg_input'],
            border_color=COLORS['border']
        )
        self._server_entry.grid(row=1, column=1, columnspan=3, sticky="w", padx=(10, 0), pady=5)
        self._server_entry.bind("<FocusOut>", self._on_field_change)

        # Row 3: Terminal path
        ctk.CTkLabel(
            form_frame,
            text="Terminal:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).grid(row=2, column=0, sticky="w", pady=5)

        self._path_selector = PathSelector(
            form_frame,
            placeholder=f"Path to {self.terminal_type} terminal.exe",
            width=400
        )
        self._path_selector.grid(row=2, column=1, columnspan=3, sticky="ew", padx=(10, 0), pady=5)

        # Button frame
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=(10, 15))

        self._launch_btn = ActionButton(
            button_frame,
            text="Launch",
            color="green",
            width=100,
            command=self._handle_launch
        )
        self._launch_btn.pack(side="left")

        self._stop_btn = ActionButton(
            button_frame,
            text="Stop",
            color="red",
            width=80,
            command=self._handle_stop
        )
        self._stop_btn.pack(side="left", padx=(10, 0))
        self._stop_btn.configure(state="disabled")

        # Save button
        self._save_btn = ActionButton(
            button_frame,
            text="Save",
            color="blue",
            width=80,
            command=self._handle_save
        )
        self._save_btn.pack(side="right")

    def _load_config(self):
        """Load configuration into form fields"""
        self._nickname_entry.delete(0, "end")
        self._nickname_entry.insert(0, self._config.nickname)

        self._login_entry.delete(0, "end")
        self._login_entry.insert(0, self._config.login)

        self._password_entry.set(self._config.get_password())

        self._server_entry.delete(0, "end")
        self._server_entry.insert(0, self._config.server)

        self._path_selector.set(self._config.terminal_path)

        self._enabled_var.set(self._config.enabled)

    def get_config(self) -> AccountConfig:
        """Get the current configuration from form fields"""
        config = AccountConfig(
            nickname=self._nickname_entry.get(),
            login=self._login_entry.get(),
            server=self._server_entry.get(),
            terminal_path=self._path_selector.get(),
            enabled=self._enabled_var.get(),
            servers_history=self._config.servers_history
        )
        config.set_password(self._password_entry.get())
        return config

    def set_status(self, status: TerminalStatus):
        """Update the status indicator"""
        status_map = {
            TerminalStatus.DISCONNECTED: ("disconnected", "Disconnected"),
            TerminalStatus.LAUNCHING: ("launching", "Launching..."),
            TerminalStatus.RUNNING: ("running", "Running"),
            TerminalStatus.STOPPED: ("stopped", "Stopped"),
            TerminalStatus.ERROR: ("error", "Error")
        }

        status_type, text = status_map.get(status, ("disconnected", "Unknown"))
        self._status_indicator.set_status(status_type, text)

        # Update button states
        if status == TerminalStatus.RUNNING:
            self._launch_btn.configure(state="disabled")
            self._stop_btn.configure(state="normal")
        elif status == TerminalStatus.LAUNCHING:
            self._launch_btn.configure(state="disabled")
            self._stop_btn.configure(state="disabled")
        else:
            self._launch_btn.configure(state="normal")
            self._stop_btn.configure(state="disabled")

    def _on_nickname_change(self, event=None):
        """Handle nickname change"""
        self._notify_config_change()

    def _on_enabled_change(self):
        """Handle enabled checkbox change"""
        self._notify_config_change()

    def _on_field_change(self, event=None):
        """Handle field value change"""
        self._notify_config_change()

    def _notify_config_change(self):
        """Notify that configuration has changed"""
        if self._on_config_change:
            self._on_config_change(self.terminal_type, self.account_index, self.get_config())

    def _handle_launch(self):
        """Handle launch button click"""
        if self._on_launch:
            self._on_launch(self.terminal_type, self.account_index, self.get_config())

    def _handle_stop(self):
        """Handle stop button click"""
        if self._on_stop:
            self._on_stop(self.terminal_type, self.account_index)

    def _handle_save(self):
        """Handle save button click"""
        self._notify_config_change()

    def set_enabled(self, enabled: bool):
        """Set the enabled state externally"""
        self._enabled_var.set(enabled)
        self._notify_config_change()

    def is_enabled(self) -> bool:
        """Check if the account is enabled"""
        return self._enabled_var.get()
