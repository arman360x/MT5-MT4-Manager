"""Custom UI components for MT Launcher"""

import customtkinter as ctk
from typing import Callable, Optional


# Color scheme
COLORS = {
    'bg_dark': '#1a1a2e',
    'bg_card': '#1f1f3a',
    'bg_input': '#2a2a4a',
    'accent_blue': '#0078d4',
    'accent_green': '#00d26a',
    'text_primary': '#ffffff',
    'text_secondary': '#a0a0a0',
    'error': '#ff4757',
    'success': '#2ed573',
    'warning': '#ffa502',
    'border': '#3a3a5a'
}


class StatusIndicator(ctk.CTkFrame):
    """A status indicator widget with colored dot and text"""

    def __init__(
            self,
            master,
            text: str = "Disconnected",
            status: str = "disconnected",
            **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self._dot = ctk.CTkLabel(
            self,
            text="●",
            font=ctk.CTkFont(size=14),
            width=20
        )
        self._dot.pack(side="left", padx=(0, 5))

        self._label = ctk.CTkLabel(
            self,
            text=text,
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        self._label.pack(side="left")

        self.set_status(status)

    def set_status(self, status: str, text: str = None):
        """Update the status indicator"""
        status_colors = {
            'disconnected': COLORS['text_secondary'],
            'launching': COLORS['warning'],
            'running': COLORS['success'],
            'connected': COLORS['success'],
            'stopped': COLORS['text_secondary'],
            'error': COLORS['error']
        }

        color = status_colors.get(status.lower(), COLORS['text_secondary'])
        self._dot.configure(text_color=color)

        if text:
            self._label.configure(text=text)
        else:
            self._label.configure(text=status.capitalize())


class PasswordEntry(ctk.CTkFrame):
    """Password entry with show/hide toggle"""

    def __init__(
            self,
            master,
            placeholder: str = "Password",
            width: int = 200,
            **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self._show_password = False

        self._entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            show="●",
            width=width - 40,
            fg_color=COLORS['bg_input'],
            border_color=COLORS['border']
        )
        self._entry.pack(side="left", fill="x", expand=True)

        self._toggle_btn = ctk.CTkButton(
            self,
            text="👁",
            width=35,
            height=28,
            fg_color=COLORS['bg_input'],
            hover_color=COLORS['bg_card'],
            command=self._toggle_visibility
        )
        self._toggle_btn.pack(side="right", padx=(5, 0))

    def _toggle_visibility(self):
        """Toggle password visibility"""
        self._show_password = not self._show_password
        self._entry.configure(show="" if self._show_password else "●")
        self._toggle_btn.configure(text="🔒" if self._show_password else "👁")

    def get(self) -> str:
        """Get the password value"""
        return self._entry.get()

    def set(self, value: str):
        """Set the password value"""
        self._entry.delete(0, "end")
        self._entry.insert(0, value)

    def configure(self, **kwargs):
        """Configure the entry widget"""
        if 'state' in kwargs:
            self._entry.configure(state=kwargs.pop('state'))
            self._toggle_btn.configure(state=kwargs.pop('state', 'normal'))
        super().configure(**kwargs)


class PathSelector(ctk.CTkFrame):
    """Path selector with browse button"""

    def __init__(
            self,
            master,
            placeholder: str = "Select file...",
            filetypes: list = None,
            width: int = 300,
            **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self._filetypes = filetypes or [("Executable", "*.exe"), ("All files", "*.*")]

        self._entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            width=width - 80,
            fg_color=COLORS['bg_input'],
            border_color=COLORS['border']
        )
        self._entry.pack(side="left", fill="x", expand=True)

        self._browse_btn = ctk.CTkButton(
            self,
            text="Browse",
            width=70,
            fg_color=COLORS['accent_blue'],
            hover_color='#005a9e',
            command=self._browse
        )
        self._browse_btn.pack(side="right", padx=(5, 0))

    def _browse(self):
        """Open file browser dialog"""
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="Select Terminal Executable",
            filetypes=self._filetypes
        )
        if path:
            self._entry.delete(0, "end")
            self._entry.insert(0, path)

    def get(self) -> str:
        """Get the path value"""
        return self._entry.get()

    def set(self, value: str):
        """Set the path value"""
        self._entry.delete(0, "end")
        self._entry.insert(0, value)


class ServerCombobox(ctk.CTkFrame):
    """Server input with dropdown for history"""

    def __init__(
            self,
            master,
            placeholder: str = "Server name",
            values: list = None,
            width: int = 200,
            **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self._values = values or []

        if self._values:
            self._combo = ctk.CTkComboBox(
                self,
                values=self._values,
                width=width,
                fg_color=COLORS['bg_input'],
                border_color=COLORS['border'],
                button_color=COLORS['accent_blue'],
                dropdown_fg_color=COLORS['bg_card']
            )
        else:
            self._combo = ctk.CTkEntry(
                self,
                placeholder_text=placeholder,
                width=width,
                fg_color=COLORS['bg_input'],
                border_color=COLORS['border']
            )
        self._combo.pack(fill="x", expand=True)

    def get(self) -> str:
        """Get the server value"""
        return self._combo.get()

    def set(self, value: str):
        """Set the server value"""
        if isinstance(self._combo, ctk.CTkComboBox):
            self._combo.set(value)
        else:
            self._combo.delete(0, "end")
            self._combo.insert(0, value)

    def update_values(self, values: list):
        """Update the dropdown values"""
        self._values = values
        if isinstance(self._combo, ctk.CTkComboBox):
            self._combo.configure(values=values)


class ActionButton(ctk.CTkButton):
    """Styled action button"""

    def __init__(
            self,
            master,
            text: str,
            color: str = "blue",
            width: int = 120,
            **kwargs
    ):
        colors = {
            'blue': (COLORS['accent_blue'], '#005a9e'),
            'green': (COLORS['accent_green'], '#00a854'),
            'red': (COLORS['error'], '#cc3a47'),
            'gray': (COLORS['bg_card'], COLORS['bg_input'])
        }

        fg, hover = colors.get(color, colors['blue'])

        super().__init__(
            master,
            text=text,
            width=width,
            height=36,
            fg_color=fg,
            hover_color=hover,
            font=ctk.CTkFont(size=13, weight="bold"),
            **kwargs
        )


class TooltipLabel(ctk.CTkLabel):
    """Label with tooltip on hover"""

    def __init__(self, master, tooltip_text: str = "", **kwargs):
        super().__init__(master, **kwargs)

        self._tooltip_text = tooltip_text
        self._tooltip_window = None

        if tooltip_text:
            self.bind("<Enter>", self._show_tooltip)
            self.bind("<Leave>", self._hide_tooltip)

    def _show_tooltip(self, event=None):
        """Show tooltip window"""
        if not self._tooltip_text:
            return

        x = self.winfo_rootx() + 20
        y = self.winfo_rooty() + self.winfo_height() + 5

        self._tooltip_window = ctk.CTkToplevel(self)
        self._tooltip_window.wm_overrideredirect(True)
        self._tooltip_window.wm_geometry(f"+{x}+{y}")

        label = ctk.CTkLabel(
            self._tooltip_window,
            text=self._tooltip_text,
            fg_color=COLORS['bg_card'],
            corner_radius=5,
            padx=10,
            pady=5
        )
        label.pack()

    def _hide_tooltip(self, event=None):
        """Hide tooltip window"""
        if self._tooltip_window:
            self._tooltip_window.destroy()
            self._tooltip_window = None


class SectionHeader(ctk.CTkFrame):
    """Section header with icon and title"""

    def __init__(
            self,
            master,
            title: str,
            icon: str = "",
            **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        if icon:
            icon_label = ctk.CTkLabel(
                self,
                text=icon,
                font=ctk.CTkFont(size=18)
            )
            icon_label.pack(side="left", padx=(0, 10))

        title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title_label.pack(side="left")


class StatusBar(ctk.CTkFrame):
    """Status bar at the bottom of the window"""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            height=30,
            fg_color=COLORS['bg_card'],
            **kwargs
        )

        self._status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=ctk.CTkFont(size=11),
            text_color=COLORS['text_secondary']
        )
        self._status_label.pack(side="left", padx=10)

        self._terminals_label = ctk.CTkLabel(
            self,
            text="Active: 0",
            font=ctk.CTkFont(size=11),
            text_color=COLORS['text_secondary']
        )
        self._terminals_label.pack(side="right", padx=10)

        self._timestamp_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=COLORS['text_secondary']
        )
        self._timestamp_label.pack(side="right", padx=10)

    def set_status(self, message: str):
        """Set the status message"""
        self._status_label.configure(text=message)

    def set_active_count(self, count: int):
        """Set the active terminals count"""
        self._terminals_label.configure(text=f"Active: {count}")

    def set_timestamp(self, timestamp: str):
        """Set the last action timestamp"""
        self._timestamp_label.configure(text=f"Last: {timestamp}")
