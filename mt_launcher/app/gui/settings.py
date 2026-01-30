"""Settings dialog for MT Launcher"""

import customtkinter as ctk
from typing import Callable, Optional
from .components import COLORS, PathSelector, ActionButton
from ..core.config import AppSettings
from ..utils.helpers import add_to_startup, is_in_startup


class SettingsDialog(ctk.CTkToplevel):
    """Settings dialog window"""

    def __init__(
            self,
            master,
            settings: AppSettings,
            on_save: Optional[Callable[[AppSettings], None]] = None,
            **kwargs
    ):
        super().__init__(master, **kwargs)

        self._settings = settings
        self._on_save = on_save

        self.title("Settings")
        self.geometry("500x550")
        self.resizable(False, False)

        # Set colors
        self.configure(fg_color=COLORS['bg_dark'])

        # Make modal
        self.transient(master)
        self.grab_set()

        self._build_ui()
        self._load_settings()

        # Center on parent
        self.update_idletasks()
        x = master.winfo_x() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_y() + (master.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _build_ui(self):
        """Build the settings UI"""
        # Main container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title = ctk.CTkLabel(
            container,
            text="Settings",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(anchor="w", pady=(0, 20))

        # General Settings Section
        self._create_section(container, "General")

        # Auto-save toggle
        self._auto_save_var = ctk.BooleanVar()
        auto_save_frame = self._create_option_row(
            container,
            "Auto-save credentials",
            "Automatically save account credentials when changed"
        )
        self._auto_save_switch = ctk.CTkSwitch(
            auto_save_frame,
            text="",
            variable=self._auto_save_var,
            width=40
        )
        self._auto_save_switch.pack(side="right")

        # Minimize to tray toggle
        self._minimize_tray_var = ctk.BooleanVar()
        tray_frame = self._create_option_row(
            container,
            "Minimize to system tray",
            "Hide to system tray when minimized"
        )
        self._tray_switch = ctk.CTkSwitch(
            tray_frame,
            text="",
            variable=self._minimize_tray_var,
            width=40
        )
        self._tray_switch.pack(side="right")

        # Start with Windows toggle
        self._startup_var = ctk.BooleanVar()
        startup_frame = self._create_option_row(
            container,
            "Start with Windows",
            "Launch application when Windows starts"
        )
        self._startup_switch = ctk.CTkSwitch(
            startup_frame,
            text="",
            variable=self._startup_var,
            width=40
        )
        self._startup_switch.pack(side="right")

        # Launch Settings Section
        self._create_section(container, "Launch Settings")

        # Launch delay slider
        delay_frame = self._create_option_row(
            container,
            "Launch delay (seconds)",
            "Time to wait between launching each terminal"
        )

        delay_control_frame = ctk.CTkFrame(delay_frame, fg_color="transparent")
        delay_control_frame.pack(side="right")

        self._delay_label = ctk.CTkLabel(
            delay_control_frame,
            text="3s",
            width=30
        )
        self._delay_label.pack(side="right")

        self._delay_slider = ctk.CTkSlider(
            delay_control_frame,
            from_=1,
            to=10,
            number_of_steps=9,
            width=120,
            command=self._on_delay_change
        )
        self._delay_slider.pack(side="right", padx=(0, 10))

        # Default Paths Section
        self._create_section(container, "Default Terminal Paths")

        # Default MT4 path
        mt4_label = ctk.CTkLabel(
            container,
            text="Default MT4 Terminal:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        mt4_label.pack(anchor="w", pady=(5, 2))

        self._mt4_path = PathSelector(
            container,
            placeholder="Path to MT4 terminal.exe",
            width=440
        )
        self._mt4_path.pack(fill="x", pady=(0, 10))

        # Default MT5 path
        mt5_label = ctk.CTkLabel(
            container,
            text="Default MT5 Terminal:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        mt5_label.pack(anchor="w", pady=(5, 2))

        self._mt5_path = PathSelector(
            container,
            placeholder="Path to MT5 terminal64.exe",
            width=440
        )
        self._mt5_path.pack(fill="x", pady=(0, 10))

        # Auto-detect button
        detect_btn = ctk.CTkButton(
            container,
            text="Auto-detect Terminals",
            fg_color=COLORS['bg_card'],
            hover_color=COLORS['bg_input'],
            command=self._auto_detect_terminals
        )
        detect_btn.pack(anchor="w", pady=(5, 20))

        # Button frame
        button_frame = ctk.CTkFrame(container, fg_color="transparent")
        button_frame.pack(fill="x", side="bottom")

        cancel_btn = ActionButton(
            button_frame,
            text="Cancel",
            color="gray",
            command=self.destroy
        )
        cancel_btn.pack(side="right")

        save_btn = ActionButton(
            button_frame,
            text="Save",
            color="blue",
            command=self._save_settings
        )
        save_btn.pack(side="right", padx=(0, 10))

    def _create_section(self, parent, title: str):
        """Create a section header"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(15, 5))

        label = ctk.CTkLabel(
            frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS['accent_blue']
        )
        label.pack(anchor="w")

        separator = ctk.CTkFrame(frame, height=1, fg_color=COLORS['border'])
        separator.pack(fill="x", pady=(5, 0))

    def _create_option_row(self, parent, title: str, description: str) -> ctk.CTkFrame:
        """Create an option row with title and description"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)

        text_frame = ctk.CTkFrame(frame, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)

        title_label = ctk.CTkLabel(
            text_frame,
            text=title,
            font=ctk.CTkFont(size=13),
            anchor="w"
        )
        title_label.pack(anchor="w")

        desc_label = ctk.CTkLabel(
            text_frame,
            text=description,
            font=ctk.CTkFont(size=11),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        desc_label.pack(anchor="w")

        return frame

    def _on_delay_change(self, value):
        """Handle delay slider change"""
        self._delay_label.configure(text=f"{int(value)}s")

    def _load_settings(self):
        """Load current settings into UI"""
        self._auto_save_var.set(self._settings.auto_save)
        self._minimize_tray_var.set(self._settings.minimize_to_tray)
        self._startup_var.set(is_in_startup())
        self._delay_slider.set(self._settings.launch_delay)
        self._delay_label.configure(text=f"{self._settings.launch_delay}s")
        self._mt4_path.set(self._settings.default_mt4_path)
        self._mt5_path.set(self._settings.default_mt5_path)

    def _auto_detect_terminals(self):
        """Auto-detect MT4/MT5 installations"""
        from ..utils.helpers import find_mt4_installations, find_mt5_installations

        mt4_paths = find_mt4_installations()
        mt5_paths = find_mt5_installations()

        if mt4_paths and not self._mt4_path.get():
            self._mt4_path.set(str(mt4_paths[0]))

        if mt5_paths and not self._mt5_path.get():
            self._mt5_path.set(str(mt5_paths[0]))

        # Show result message
        msg = f"Found {len(mt4_paths)} MT4 and {len(mt5_paths)} MT5 installations"
        print(msg)  # Could show a toast notification instead

    def _save_settings(self):
        """Save settings and close dialog"""
        # Update settings object
        self._settings.auto_save = self._auto_save_var.get()
        self._settings.minimize_to_tray = self._minimize_tray_var.get()
        self._settings.start_with_windows = self._startup_var.get()
        self._settings.launch_delay = int(self._delay_slider.get())
        self._settings.default_mt4_path = self._mt4_path.get()
        self._settings.default_mt5_path = self._mt5_path.get()

        # Update Windows startup
        add_to_startup(self._settings.start_with_windows)

        # Call save callback
        if self._on_save:
            self._on_save(self._settings)

        self.destroy()
