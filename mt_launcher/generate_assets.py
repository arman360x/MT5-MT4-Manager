#!/usr/bin/env python3
"""
Asset generator for MT Launcher
Creates icon.ico and logo.png files
"""

import os
import sys

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Generate application assets"""
    from app.gui.system_tray import create_app_icon, create_header_logo

    # Create assets directory
    assets_dir = os.path.join(os.path.dirname(__file__), 'app', 'assets')
    os.makedirs(assets_dir, exist_ok=True)

    # Generate icon
    icon_path = os.path.join(assets_dir, 'icon.ico')
    if create_app_icon(icon_path, size=256):
        print(f"Created: {icon_path}")
    else:
        print(f"Failed to create icon")

    # Generate PNG icon
    icon_png_path = os.path.join(assets_dir, 'icon.png')
    if create_app_icon(icon_png_path, size=64):
        print(f"Created: {icon_png_path}")
    else:
        print(f"Failed to create PNG icon")

    # Generate logo
    logo_path = os.path.join(assets_dir, 'logo.png')
    if create_header_logo(logo_path, width=200, height=60):
        print(f"Created: {logo_path}")
    else:
        print(f"Failed to create logo")

    print("\nAsset generation complete!")


if __name__ == "__main__":
    main()
