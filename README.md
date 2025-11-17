# Python Package and Library Manager

*A GUI-based tool for managing Python packages with pip*
© 2025 Crypto Tracers LLC

## Overview

The **Python Package and Library Manager** is a graphical tool that makes it easy to manage Python packages, libraries, and environments. It enables users to install, uninstall, upgrade, repair packages and libraries, and to check the status of Python packages using pip. All pip operations run in a background thread, keeping the interface responsive.

Python 3.8+ is recommended

## Security / Warning

WARNING: Installing third-party packages or running requirements.txt files may execute code from external sources. Always review requirements files and package sources before installing. The app now shows a prominent warning in the UI and asks for confirmation before running potentially destructive or wide-impact operations such as uninstalling packages, installing from a requirements file, or upgrading all outdated packages.

## Features

- Packages Tab
  - Install package (with optional --upgrade)
  - Uninstall package (asks for confirmation)
  - Install from requirements.txt (asks for confirmation)
  - Check if installed (pip show)
  - Check version (pip show)
  - Show installed packages (pip list)
- Updates Tab
  - Check for updates (pip list --outdated)
  - Update all outdated packages (asks for confirmation, robust JSON parsing)
- Tools Tab
  - Fix pip environment (upgrade pip, pip check, pip cache purge)
- General
  - Live pip output window (streamed)
  - Status label + progress bar
  - Buttons disabled during tasks to prevent overlaps
  - Uses sys.executable to run pip in the same interpreter
  - Threaded design prevents freezing
  - Save Log button: save the current pip output to a text file

## Installation

```bash
git clone https://github.com/Canesman/Python-Package-Library-Manager.git
cd Python-Package-Library-Manager
python "Python Manager.py"
```

## Usage

See the in-app UI. Note the security warning and confirm dialogs for destructive actions.

## Build a Standalone EXE

Install PyInstaller:

```bash
pip install pyinstaller
```

Build:

```bash
pyinstaller --onefile --noconsole --name "PythonManager" "Python Manager.py"
```

Add icon:

```bash
pyinstaller --onefile --noconsole --icon=python_manager.ico --name "PythonManager" "Python Manager.py"
```

## License

This project is licensed under the Apache License 2.0. See the LICENSE file for details.

## Author

Developed by **Crypto Tracers LLC**

GitHub Copilot used for inline comments.
