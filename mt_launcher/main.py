#!/usr/bin/env python3
"""
MT4/MT5 Multi-Account Launcher Application

A professional desktop application for managing and launching multiple
MetaTrader 4 and MetaTrader 5 trading terminals with automatic login.

Author: MT Launcher
Version: 1.0.0
"""

import sys
import os

# Add app directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Application entry point"""
    try:
        from app.gui.main_window import MainWindow

        # Create and run the application
        app = MainWindow()
        app.run()

    except ImportError as e:
        print(f"Error: Missing dependency - {e}")
        print("\nPlease install required packages:")
        print("  pip install -r requirements.txt")
        sys.exit(1)

    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
