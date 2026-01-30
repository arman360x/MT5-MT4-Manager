# MT4/MT5 Multi-Account Manager

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A professional desktop application for managing and launching multiple MetaTrader 4/5 trading terminals with automatic login.**

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [Configuration](#configuration) • [Building](#building)

</div>

---

## Overview

MT4/MT5 Multi-Account Manager is a powerful Windows desktop application designed for traders who manage multiple MetaTrader accounts. Launch all your trading terminals with a single click, complete with automatic credential entry.

## Features

| Feature | Description |
|---------|-------------|
| **Multi-Account Support** | Manage up to 4 accounts (2 MT4 + 2 MT5) simultaneously |
| **One-Click Launch** | Launch terminals with automatic login using stored credentials |
| **Secure Storage** | Passwords encrypted using Fernet (AES-128-CBC) encryption |
| **Modern Dark UI** | Sleek interface built with CustomTkinter |
| **Batch Operations** | Launch all MT4, all MT5, or all accounts at once |
| **Process Management** | Track running terminals and prevent duplicates |
| **System Tray** | Minimize to system tray for quick access |
| **Keyboard Shortcuts** | Quick launch via Ctrl+1/2/3/4 |
| **Auto-Start** | Option to launch with Windows startup |

## Screenshots

<div align="center">
<i>Main interface with account cards and quick-launch buttons</i>
</div>

## Installation

### Option 1: Run from Source

```bash
# Clone the repository
git clone https://github.com/arman360x/MT5-MT4-Manager.git
cd MT5-MT4-Manager/mt_launcher

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Option 2: Download Installer

Download the latest `MTLauncher_Setup_1.0.0.exe` from the [Releases](https://github.com/arman360x/MT5-MT4-Manager/releases) page.

## Requirements

- **OS**: Windows 10/11
- **Python**: 3.10 or higher (if running from source)
- **MetaTrader**: MT4 and/or MT5 terminal(s) installed

### Dependencies

```
customtkinter>=5.2.0    # Modern UI framework
Pillow>=10.0.0          # Image handling
cryptography>=41.0.0    # Password encryption
psutil>=5.9.0           # Process management
pystray>=0.19.0         # System tray support
pywin32>=306            # Windows integration
```

## Usage

### Quick Start

1. **Launch** the application
2. **Configure** each account:
   - Enter login ID (account number)
   - Enter password
   - Enter server name
   - Browse to select terminal executable (.exe)
3. **Click Save** on each account card
4. **Launch** terminals individually or use batch buttons

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+1` | Launch MT4 Account 1 |
| `Ctrl+2` | Launch MT4 Account 2 |
| `Ctrl+3` | Launch MT5 Account 1 |
| `Ctrl+4` | Launch MT5 Account 2 |
| `Ctrl+A` | Launch All Accounts |
| `Ctrl+S` | Save All Configurations |
| `Escape` | Stop All Terminals |

### Batch Launch

- **Launch All MT4** - Start both MT4 accounts
- **Launch All MT5** - Start both MT5 accounts
- **Launch All** - Start all 4 accounts with configurable delay

## Configuration

### Settings Options

| Setting | Description |
|---------|-------------|
| Auto-save credentials | Automatically save when fields change |
| Minimize to tray | Hide to system tray when minimized |
| Start with Windows | Launch on Windows startup |
| Launch delay | Time between launching terminals (1-10 sec) |
| Default paths | Pre-fill terminal paths for new accounts |

### File Locations

```
%APPDATA%\MTLauncher\
├── config.json     # Encrypted account configurations
└── .key            # Encryption key (keep secure!)
```

## Project Structure

```
mt_launcher/
├── main.py                     # Entry point
├── requirements.txt            # Python dependencies
├── app/
│   ├── gui/
│   │   ├── main_window.py      # Main application window
│   │   ├── account_card.py     # Account card widget
│   │   ├── settings.py         # Settings dialog
│   │   └── components.py       # Custom UI components
│   ├── core/
│   │   ├── launcher.py         # Terminal launch logic
│   │   ├── process_manager.py  # Process tracking
│   │   └── config.py           # Configuration management
│   ├── utils/
│   │   ├── encryption.py       # Password encryption
│   │   ├── validators.py       # Input validation
│   │   └── helpers.py          # Utility functions
│   └── assets/                 # Icons and images
├── config/
│   └── default_config.json     # Default settings
├── dist/
│   └── MTLauncher.exe          # Standalone executable
└── installer_output/
    └── MTLauncher_Setup_1.0.0.exe  # Windows installer
```

## Building

### Build Standalone Executable

```bash
pip install pyinstaller
cd mt_launcher
python build.py
```

Or manually:

```bash
pyinstaller --onefile --windowed --icon=app/assets/icon.ico --name=MTLauncher main.py
```

### Build Windows Installer

Requires [Inno Setup](https://jrsoftware.org/isinfo.php):

```bash
iscc installer.iss
```

## Security

- Passwords are encrypted using **Fernet symmetric encryption** (AES-128-CBC)
- Encryption key is stored locally in `%APPDATA%\MTLauncher\.key`
- Never share your `config.json` or `.key` files
- For maximum security, don't save passwords (enter them each time)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Terminal won't launch | Verify terminal path exists and credentials are correct |
| "Already running" message | Close existing terminal or click Stop button |
| Passwords not saving | Enable "Auto-save credentials" in Settings |
| App won't start | Install missing dependencies: `pip install -r requirements.txt` |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is provided as-is for personal and commercial use.

## Support

For issues and feature requests, please [create an issue](https://github.com/arman360x/MT5-MT4-Manager/issues) on GitHub.

---

<div align="center">

**Made for Traders, by Traders**

</div>
