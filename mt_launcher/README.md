# MT4/MT5 Multi-Account Launcher

A professional Python desktop application for managing and launching multiple MetaTrader 4 and MetaTrader 5 trading terminals with automatic login.

## Features

- **Multi-Account Support**: Manage up to 2 MT4 and 2 MT5 accounts (4 total)
- **One-Click Launch**: Launch terminals with automatic login using stored credentials
- **Secure Storage**: Passwords are encrypted using Fernet symmetric encryption
- **Modern UI**: Dark-themed interface built with CustomTkinter
- **Batch Operations**: Launch all MT4, all MT5, or all accounts at once
- **Process Management**: Track running terminals, prevent duplicates
- **Configurable Delay**: Set delay between launching multiple terminals
- **Keyboard Shortcuts**: Quick access via Ctrl+1/2/3/4
- **Auto-Save**: Automatically save credentials when changed
- **Window Memory**: Remembers window position and size

## Requirements

- Python 3.10 or higher
- Windows operating system
- MetaTrader 4 and/or MetaTrader 5 terminal(s) installed

## Installation

1. Clone or download this repository

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   ```

## Dependencies

- `customtkinter>=5.2.0` - Modern UI framework
- `Pillow>=10.0.0` - Image handling
- `cryptography>=41.0.0` - Password encryption
- `psutil>=5.9.0` - Process management
- `pystray>=0.19.0` - System tray support
- `pywin32>=306` - Windows integration

## Usage

### First-Time Setup

1. Launch the application
2. Click "Settings" to configure default terminal paths (optional)
3. For each account you want to use:
   - Enter a nickname (optional)
   - Enter your login ID (account number)
   - Enter your password
   - Enter the server name
   - Browse to select the terminal executable path
4. Click "Save" on each account card

### Launching Terminals

**Single Account:**
- Click the "Launch" button on an account card

**Multiple Accounts:**
- "Launch All MT4" - Launches both MT4 accounts
- "Launch All MT5" - Launches both MT5 accounts
- "Launch All" - Launches all 4 accounts

**Keyboard Shortcuts:**
- `Ctrl+1` - Launch MT4 Account 1
- `Ctrl+2` - Launch MT4 Account 2
- `Ctrl+3` - Launch MT5 Account 1
- `Ctrl+4` - Launch MT5 Account 2
- `Ctrl+A` - Launch All
- `Ctrl+S` - Save All Configurations
- `Escape` - Stop All Terminals

### Stopping Terminals

- Click "Stop" on an individual account card
- Click "Stop All" to terminate all running terminals

### Settings

Access settings via the gear icon in the top-right corner:

- **Auto-save credentials**: Automatically save when fields change
- **Minimize to system tray**: Hide to tray when minimized
- **Start with Windows**: Launch on Windows startup
- **Launch delay**: Time between launching each terminal (1-10 seconds)
- **Default terminal paths**: Pre-fill paths for new accounts

## File Structure

```
mt_launcher/
├── main.py                 # Entry point
├── app/
│   ├── __init__.py
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── main_window.py  # Main application window
│   │   ├── account_card.py # Account card widget
│   │   ├── settings.py     # Settings dialog
│   │   └── components.py   # Custom UI components
│   ├── core/
│   │   ├── __init__.py
│   │   ├── launcher.py     # Terminal launch logic
│   │   ├── process_manager.py  # Process tracking
│   │   └── config.py       # Configuration management
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── encryption.py   # Password encryption
│   │   ├── validators.py   # Input validation
│   │   └── helpers.py      # Utility functions
│   └── assets/
│       └── icons/
├── config/
│   └── default_config.json
├── requirements.txt
└── README.md
```

## Configuration

Configuration is stored in:
```
%APPDATA%\MTLauncher\config.json
```

The encryption key is stored in:
```
%APPDATA%\MTLauncher\.key
```

## Security Notes

- Passwords are encrypted using Fernet (AES-128-CBC)
- The encryption key is stored locally on your machine
- Never share your config.json or .key files
- For maximum security, don't save passwords and enter them each time

## Troubleshooting

**Terminal won't launch:**
- Verify the terminal path is correct
- Ensure the terminal executable exists
- Check that credentials are entered correctly

**"Already running" message:**
- The application detects if a terminal with the same login is running
- Close the existing terminal or use the Stop button

**Passwords not saving:**
- Check that "Auto-save credentials" is enabled in Settings
- Manually click "Save" on the account card

## Building Executable

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=app/assets/icon.ico main.py
```

## License

This project is provided as-is for personal and commercial use.

## Support

For issues and feature requests, please create an issue on the project repository.
