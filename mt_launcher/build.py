#!/usr/bin/env python3
"""
Build script for MT Launcher
Creates a standalone executable using PyInstaller
"""

import os
import sys
import subprocess
import shutil


def main():
    """Build the application executable"""
    print("MT Launcher Build Script")
    print("=" * 50)

    # Check for PyInstaller
    try:
        import PyInstaller
        print(f"PyInstaller version: {PyInstaller.__version__}")
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # Generate assets first
    print("\nGenerating assets...")
    try:
        subprocess.check_call([sys.executable, "generate_assets.py"])
    except subprocess.CalledProcessError:
        print("Warning: Could not generate assets")

    # Paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(script_dir, "main.py")
    icon_path = os.path.join(script_dir, "app", "assets", "icon.ico")
    dist_dir = os.path.join(script_dir, "dist")

    # Build command
    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "MTLauncher",
        "--clean",
    ]

    # Add icon if exists
    if os.path.exists(icon_path):
        cmd.extend(["--icon", icon_path])

    # Add data files
    assets_dir = os.path.join(script_dir, "app", "assets")
    if os.path.exists(assets_dir):
        cmd.extend(["--add-data", f"{assets_dir};app/assets"])

    # Hidden imports
    cmd.extend([
        "--hidden-import", "pystray._win32",
        "--hidden-import", "PIL._tkinter_finder",
    ])

    # Main script
    cmd.append(main_script)

    print("\nRunning PyInstaller...")
    print(f"Command: {' '.join(cmd)}")
    print()

    try:
        subprocess.check_call(cmd, cwd=script_dir)
        print("\n" + "=" * 50)
        print("Build successful!")
        print(f"Executable location: {os.path.join(dist_dir, 'MTLauncher.exe')}")
    except subprocess.CalledProcessError as e:
        print(f"\nBuild failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
