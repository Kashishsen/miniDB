"""
MiniDB - Executable Build Script
Uses PyInstaller to bundle the application into a standalone Windows executable.
"""

import os
import sys
import subprocess


def build():
    print("=" * 60)
    print("MiniDB — Building Standalone Windows Executable (.exe)")
    print("=" * 60)

    project_dir = os.path.dirname(os.path.abspath(__file__))
    main_file = os.path.join(project_dir, "main.py")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onedir",  # onedir is faster and more reliable with tkinter assets
        "--windowed",
        "--name",
        "MiniDB",
        "--collect-all",
        "customtkinter",
        "--add-data",
        f"{os.path.join(project_dir, 'app')};app",
        "--add-data",
        f"{os.path.join(project_dir, 'core')};core",
        "--add-data",
        f"{os.path.join(project_dir, 'dsa')};dsa",
        "--add-data",
        f"{os.path.join(project_dir, 'engine')};engine",
        "--add-data",
        f"{os.path.join(project_dir, 'storage')};storage",
        "--add-data",
        f"{os.path.join(project_dir, 'indexing')};indexing",
        "--add-data",
        f"{os.path.join(project_dir, 'gui')};gui",
        "--add-data",
        f"{os.path.join(project_dir, 'utils')};utils",
        main_file,
    ]

    print("Running PyInstaller command:")
    print(" ".join(cmd))
    result = subprocess.run(cmd, cwd=project_dir)

    if result.returncode == 0:
        exe_path = os.path.join(project_dir, "dist", "MiniDB", "MiniDB.exe")
        print("\n" + "=" * 60)
        print("[SUCCESS]: Executable created successfully!")
        print(f"Path: {exe_path}")
        print("=" * 60)
    else:
        print("\n[ERROR]: Build failed with return code:", result.returncode)


if __name__ == "__main__":
    build()
