"""Configuration management for MT Launcher"""

import json
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field, asdict
from ..utils.helpers import get_config_path
from ..utils.encryption import encrypt_password, decrypt_password


@dataclass
class AccountConfig:
    """Configuration for a single MT account"""
    nickname: str = ""
    login: str = ""
    password_encrypted: str = ""
    server: str = ""
    terminal_path: str = ""
    enabled: bool = True
    servers_history: list[str] = field(default_factory=list)

    def set_password(self, password: str):
        """Set and encrypt the password"""
        self.password_encrypted = encrypt_password(password)

    def get_password(self) -> str:
        """Decrypt and return the password"""
        return decrypt_password(self.password_encrypted)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'AccountConfig':
        """Create from dictionary"""
        return cls(
            nickname=data.get('nickname', ''),
            login=data.get('login', ''),
            password_encrypted=data.get('password_encrypted', ''),
            server=data.get('server', ''),
            terminal_path=data.get('terminal_path', ''),
            enabled=data.get('enabled', True),
            servers_history=data.get('servers_history', [])
        )


@dataclass
class AppSettings:
    """Application settings"""
    auto_save: bool = True
    launch_delay: int = 3
    minimize_to_tray: bool = True
    start_with_windows: bool = False
    default_mt4_path: str = ""
    default_mt5_path: str = ""
    window_x: int = 100
    window_y: int = 100
    window_width: int = 900
    window_height: int = 700
    theme: str = "dark"

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'AppSettings':
        """Create from dictionary"""
        return cls(
            auto_save=data.get('auto_save', True),
            launch_delay=data.get('launch_delay', 3),
            minimize_to_tray=data.get('minimize_to_tray', True),
            start_with_windows=data.get('start_with_windows', False),
            default_mt4_path=data.get('default_mt4_path', ''),
            default_mt5_path=data.get('default_mt5_path', ''),
            window_x=data.get('window_x', 100),
            window_y=data.get('window_y', 100),
            window_width=data.get('window_width', 900),
            window_height=data.get('window_height', 700),
            theme=data.get('theme', 'dark')
        )


class ConfigManager:
    """Manages application configuration"""

    def __init__(self, config_path: Path = None):
        self.config_path = config_path or get_config_path()
        self.mt4_accounts: list[AccountConfig] = [AccountConfig(), AccountConfig()]
        self.mt5_accounts: list[AccountConfig] = [AccountConfig(), AccountConfig()]
        self.settings = AppSettings()
        self._load()

    def _load(self):
        """Load configuration from file"""
        if not self.config_path.exists():
            self._set_default_nicknames()
            return

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Load MT4 accounts
            mt4_data = data.get('mt4_accounts', [])
            for i, acc_data in enumerate(mt4_data[:2]):
                self.mt4_accounts[i] = AccountConfig.from_dict(acc_data)

            # Load MT5 accounts
            mt5_data = data.get('mt5_accounts', [])
            for i, acc_data in enumerate(mt5_data[:2]):
                self.mt5_accounts[i] = AccountConfig.from_dict(acc_data)

            # Load settings
            settings_data = data.get('settings', {})
            self.settings = AppSettings.from_dict(settings_data)

            self._set_default_nicknames()

        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading config: {e}")
            self._set_default_nicknames()

    def _set_default_nicknames(self):
        """Set default nicknames if not set"""
        for i, acc in enumerate(self.mt4_accounts):
            if not acc.nickname:
                acc.nickname = f"MT4 Account {i + 1}"

        for i, acc in enumerate(self.mt5_accounts):
            if not acc.nickname:
                acc.nickname = f"MT5 Account {i + 1}"

    def save(self):
        """Save configuration to file"""
        data = {
            'mt4_accounts': [acc.to_dict() for acc in self.mt4_accounts],
            'mt5_accounts': [acc.to_dict() for acc in self.mt5_accounts],
            'settings': self.settings.to_dict()
        }

        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_account(self, terminal_type: str, index: int) -> AccountConfig:
        """Get account configuration by type and index"""
        if terminal_type.upper() == "MT4":
            return self.mt4_accounts[index]
        else:
            return self.mt5_accounts[index]

    def set_account(self, terminal_type: str, index: int, config: AccountConfig):
        """Set account configuration by type and index"""
        if terminal_type.upper() == "MT4":
            self.mt4_accounts[index] = config
        else:
            self.mt5_accounts[index] = config

    def add_server_to_history(self, terminal_type: str, index: int, server: str):
        """Add a server to the account's server history"""
        account = self.get_account(terminal_type, index)
        if server and server not in account.servers_history:
            account.servers_history.insert(0, server)
            # Keep only last 10 servers
            account.servers_history = account.servers_history[:10]

    def get_all_enabled_accounts(self) -> list[tuple[str, int, AccountConfig]]:
        """Get all enabled accounts as (type, index, config) tuples"""
        accounts = []
        for i, acc in enumerate(self.mt4_accounts):
            if acc.enabled:
                accounts.append(("MT4", i, acc))
        for i, acc in enumerate(self.mt5_accounts):
            if acc.enabled:
                accounts.append(("MT5", i, acc))
        return accounts


# Global config manager instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get or create the global config manager"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager
