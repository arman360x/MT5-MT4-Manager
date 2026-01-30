"""Main application window for MT Launcher"""

import customtkinter as ctk
from datetime import datetime
from typing import Optional
import threading

from .components import COLORS, ActionButton, StatusBar, SectionHeader
from .account_card import AccountCard
from .settings import SettingsDialog
from ..core.config import get_config, AccountConfig
from ..core.launcher import get_launcher, LaunchResult
from ..core.process_manager import get_process_manager, TerminalStatus
from ..utils.helpers import format_timestamp, resource_path
from .. import __version__


class MainWindow(ctk.CTk):
    """Main application window"""

    def __init__(self):
        super().__init__()

        # Initialize managers
        self._config = get_config()
        self._launcher = get_launcher()
        self._process_manager = get_process_manager()

        # UI state
        self._account_cards: dict[str, AccountCard] = {}
        self._is_launching = False

        # Setup window
        self._setup_window()
        self._setup_theme()
        self._build_ui()
        self._setup_callbacks()
        self._setup_keyboard_shortcuts()
        self._start_status_monitor()

        # Load window position
        self._restore_window_geometry()

    def _setup_window(self):
        """Configure the main window"""
        self.title(f"MT4/MT5 Account Launcher v{__version__}")
        self.geometry("900x700")
        self.minsize(800, 600)

        # Set window icon
        try:
            icon_path = resource_path("icon.ico")
            if icon_path.exists():
                self.iconbitmap(str(icon_path))
        except Exception:
            pass

        # Handle close event
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_theme(self):
        """Configure the application theme"""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Configure root colors
        self.configure(fg_color=COLORS['bg_dark'])

    def _build_ui(self):
        """Build the main UI"""
        # Main container
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Header section
        self._build_header(main_container)

        # Scrollable content area
        self._scroll_frame = ctk.CTkScrollableFrame(
            main_container,
            fg_color="transparent"
        )
        self._scroll_frame.pack(fill="both", expand=True, pady=(15, 0))

        # MT4 Section
        self._build_section(self._scroll_frame, "MT4", "MT4 Accounts", 0)

        # MT5 Section
        self._build_section(self._scroll_frame, "MT5", "MT5 Accounts", 2)

        # Control panel
        self._build_control_panel(main_container)

        # Status bar
        self._status_bar = StatusBar(self)
        self._status_bar.pack(fill="x", side="bottom")

    def _build_header(self, parent):
        """Build the header section"""
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x")

        # Logo and title container
        title_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_container.pack(side="left")

        # App icon/logo
        logo_label = ctk.CTkLabel(
            title_container,
            text="📊",
            font=ctk.CTkFont(size=36)
        )
        logo_label.pack(side="left", padx=(0, 15))

        # Title and subtitle
        text_container = ctk.CTkFrame(title_container, fg_color="transparent")
        text_container.pack(side="left")

        title_label = ctk.CTkLabel(
            text_container,
            text="MT4/MT5 Account Launcher",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            text_container,
            text="Multi-Account Terminal Manager",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        subtitle_label.pack(anchor="w")

        # Settings button
        settings_btn = ctk.CTkButton(
            header_frame,
            text="⚙ Settings",
            width=100,
            fg_color=COLORS['bg_card'],
            hover_color=COLORS['bg_input'],
            command=self._open_settings
        )
        settings_btn.pack(side="right")

    def _build_section(self, parent, terminal_type: str, title: str, start_index: int):
        """Build a section for MT4 or MT5 accounts"""
        # Section header
        section_header = SectionHeader(
            parent,
            title=title,
            icon="📈" if terminal_type == "MT4" else "📉"
        )
        section_header.pack(fill="x", pady=(15, 10))

        # Account cards container
        cards_frame = ctk.CTkFrame(parent, fg_color="transparent")
        cards_frame.pack(fill="x")

        # Create account cards
        accounts = self._config.mt4_accounts if terminal_type == "MT4" else self._config.mt5_accounts

        for i, account in enumerate(accounts):
            card = AccountCard(
                cards_frame,
                terminal_type=terminal_type,
                account_index=i,
                config=account,
                on_launch=self._on_launch_account,
                on_stop=self._on_stop_account,
                on_config_change=self._on_config_change
            )
            card.pack(fill="x", pady=5)

            key = f"{terminal_type}_{i}"
            self._account_cards[key] = card

    def _build_control_panel(self, parent):
        """Build the control panel with batch action buttons"""
        control_frame = ctk.CTkFrame(parent, fg_color=COLORS['bg_card'], corner_radius=10)
        control_frame.pack(fill="x", pady=(15, 0))

        inner_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        inner_frame.pack(fill="x", padx=15, pady=15)

        # Left side - batch launch buttons
        left_frame = ctk.CTkFrame(inner_frame, fg_color="transparent")
        left_frame.pack(side="left")

        self._launch_mt4_btn = ActionButton(
            left_frame,
            text="Launch All MT4",
            color="blue",
            width=130,
            command=lambda: self._launch_batch("MT4")
        )
        self._launch_mt4_btn.pack(side="left", padx=(0, 10))

        self._launch_mt5_btn = ActionButton(
            left_frame,
            text="Launch All MT5",
            color="blue",
            width=130,
            command=lambda: self._launch_batch("MT5")
        )
        self._launch_mt5_btn.pack(side="left", padx=(0, 10))

        self._launch_all_btn = ActionButton(
            left_frame,
            text="Launch All",
            color="green",
            width=120,
            command=lambda: self._launch_batch("ALL")
        )
        self._launch_all_btn.pack(side="left")

        # Right side - stop button
        self._stop_all_btn = ActionButton(
            inner_frame,
            text="Stop All",
            color="red",
            width=100,
            command=self._stop_all
        )
        self._stop_all_btn.pack(side="right")

    def _setup_callbacks(self):
        """Setup status change callbacks"""
        self._process_manager.add_status_callback(self._on_status_change)

    def _setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.bind("<Control-Key-1>", lambda e: self._quick_launch("MT4", 0))
        self.bind("<Control-Key-2>", lambda e: self._quick_launch("MT4", 1))
        self.bind("<Control-Key-3>", lambda e: self._quick_launch("MT5", 0))
        self.bind("<Control-Key-4>", lambda e: self._quick_launch("MT5", 1))
        self.bind("<Control-Key-a>", lambda e: self._launch_batch("ALL"))
        self.bind("<Control-Key-s>", lambda e: self._save_all_configs())
        self.bind("<Escape>", lambda e: self._stop_all())

    def _start_status_monitor(self):
        """Start periodic status monitoring"""
        def monitor():
            self._process_manager.refresh_all_status()
            self._update_status_bar()
            self.after(2000, monitor)

        self.after(2000, monitor)

    def _restore_window_geometry(self):
        """Restore saved window position and size"""
        settings = self._config.settings
        self.geometry(f"{settings.window_width}x{settings.window_height}+{settings.window_x}+{settings.window_y}")

    def _save_window_geometry(self):
        """Save current window position and size"""
        self._config.settings.window_x = self.winfo_x()
        self._config.settings.window_y = self.winfo_y()
        self._config.settings.window_width = self.winfo_width()
        self._config.settings.window_height = self.winfo_height()

    def _on_launch_account(self, terminal_type: str, index: int, config: AccountConfig):
        """Handle single account launch"""
        if self._is_launching:
            return

        self._update_config(terminal_type, index, config)
        self._set_status(f"Launching {config.nickname}...")

        def launch():
            response = self._launcher.launch_terminal(terminal_type, index, config)
            self.after(0, lambda: self._handle_launch_response(terminal_type, index, response))

        threading.Thread(target=launch, daemon=True).start()

    def _on_stop_account(self, terminal_type: str, index: int):
        """Handle single account stop"""
        self._launcher.stop_terminal(terminal_type, index)
        self._set_status(f"Stopped {terminal_type} Account {index + 1}")

    def _on_config_change(self, terminal_type: str, index: int, config: AccountConfig):
        """Handle configuration change"""
        self._update_config(terminal_type, index, config)

        if self._config.settings.auto_save:
            self._config.save()

    def _update_config(self, terminal_type: str, index: int, config: AccountConfig):
        """Update configuration for an account"""
        if terminal_type == "MT4":
            self._config.mt4_accounts[index] = config
        else:
            self._config.mt5_accounts[index] = config

    def _on_status_change(self, terminal_type: str, index: int, status: TerminalStatus):
        """Handle status change from process manager"""
        key = f"{terminal_type}_{index}"
        if key in self._account_cards:
            self.after(0, lambda: self._account_cards[key].set_status(status))

        self.after(0, self._update_status_bar)

    def _handle_launch_response(self, terminal_type: str, index: int, response):
        """Handle launch response"""
        if response.result == LaunchResult.SUCCESS:
            self._set_status(f"Successfully launched {terminal_type} Account {index + 1}")
            self._status_bar.set_timestamp(format_timestamp())
        elif response.result == LaunchResult.ALREADY_RUNNING:
            self._set_status(f"{terminal_type} Account {index + 1} is already running")
        else:
            self._set_status(f"Failed to launch: {response.message}")

    def _launch_batch(self, batch_type: str):
        """Launch multiple terminals"""
        if self._is_launching:
            return

        self._is_launching = True
        self._update_batch_buttons(False)

        # Collect accounts to launch
        accounts = []

        if batch_type in ("MT4", "ALL"):
            for i, card in enumerate([self._account_cards["MT4_0"], self._account_cards["MT4_1"]]):
                if card.is_enabled():
                    accounts.append(("MT4", i, card.get_config()))

        if batch_type in ("MT5", "ALL"):
            for i, card in enumerate([self._account_cards["MT5_0"], self._account_cards["MT5_1"]]):
                if card.is_enabled():
                    accounts.append(("MT5", i, card.get_config()))

        if not accounts:
            self._set_status("No enabled accounts to launch")
            self._is_launching = False
            self._update_batch_buttons(True)
            return

        self._set_status(f"Launching {len(accounts)} account(s)...")

        def progress_callback(terminal_type, index, status):
            self.after(0, lambda: self._set_status(
                f"{'Launching' if status == 'launching' else 'Launched'} {terminal_type} Account {index + 1}"
            ))

        def completion_callback(results):
            self._is_launching = False
            self.after(0, lambda: self._update_batch_buttons(True))

            success_count = sum(1 for _, _, r in results if r.result == LaunchResult.SUCCESS)
            self.after(0, lambda: self._set_status(
                f"Launched {success_count}/{len(results)} accounts successfully"
            ))
            self.after(0, lambda: self._status_bar.set_timestamp(format_timestamp()))

        self._launcher.launch_multiple_async(
            accounts,
            delay=self._config.settings.launch_delay,
            progress_callback=progress_callback,
            completion_callback=completion_callback
        )

    def _quick_launch(self, terminal_type: str, index: int):
        """Quick launch a specific account via keyboard shortcut"""
        key = f"{terminal_type}_{index}"
        if key in self._account_cards:
            card = self._account_cards[key]
            if card.is_enabled():
                self._on_launch_account(terminal_type, index, card.get_config())

    def _stop_all(self):
        """Stop all running terminals"""
        stopped = self._launcher.stop_all_terminals()
        self._set_status(f"Stopped {stopped} terminal(s)")

    def _update_batch_buttons(self, enabled: bool):
        """Enable or disable batch launch buttons"""
        state = "normal" if enabled else "disabled"
        self._launch_mt4_btn.configure(state=state)
        self._launch_mt5_btn.configure(state=state)
        self._launch_all_btn.configure(state=state)

    def _update_status_bar(self):
        """Update the status bar with current terminal count"""
        count = self._process_manager.get_running_count()
        self._status_bar.set_active_count(count)

    def _set_status(self, message: str):
        """Set the status bar message"""
        self._status_bar.set_status(message)

    def _open_settings(self):
        """Open the settings dialog"""
        SettingsDialog(
            self,
            settings=self._config.settings,
            on_save=self._on_settings_save
        )

    def _on_settings_save(self, settings):
        """Handle settings save"""
        self._config.settings = settings
        self._config.save()
        self._set_status("Settings saved")

    def _save_all_configs(self):
        """Save all account configurations"""
        for key, card in self._account_cards.items():
            terminal_type, index = key.split("_")
            index = int(index)
            config = card.get_config()
            self._update_config(terminal_type, index, config)

        self._config.save()
        self._set_status("All configurations saved")

    def _on_close(self):
        """Handle window close event"""
        self._save_window_geometry()
        self._config.save()

        if self._config.settings.minimize_to_tray:
            self.withdraw()
            # System tray functionality would go here
        else:
            self.destroy()

    def run(self):
        """Start the application"""
        self.mainloop()
