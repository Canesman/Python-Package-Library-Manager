# Python Package and Library Manager

*A GUI-based tool for managing Python packages with pip*
© 2025 Crypto Tracers LLC

## Overview

The **Python Package and Library Manager** is a graphical tool that makes it easy to manage Python packages, libraries, and environments. It enables users to install, uninstall, upgrade, repair packages and libraries, and to check the status of Python packages using pip.

All `pip` operations run in a **background thread**, keeping the interface fully responsive even during long installations or updates.

## Features

### Packages Tab

Perform common package operations:

- **Install package**

  ```bash
  pip install <package>
  ```
- **Install with --upgrade**
- **Uninstall package**

  ```bash
  pip uninstall -y <package>
  ```
- **Install from requirements.txt**
- **Check if installed**

  ```bash
  pip show <package>
  ```
- **Check version**
- **Show installed packages**

  ```bash
  pip list
  ```

### Updates Tab

- **Check for updates**
  ```bash
  pip list --outdated --format=columns
  ```
- **Update all outdated packages**
  - Reads outdated packages via JSON
  - Builds a unified update command
  - Upgrades everything in one process
  - Streams output to the GUI

### Tools Tab

Fix pip using a one-click repair sequence:

```bash
python -m pip install --upgrade pip
python -m pip check
python -m pip cache purge
```

### General Features

- Live pip output window
- Status label + progress bar
- Buttons disable during tasks
- Uses `sys.executable`
- Threaded design prevents freezing

## Installation

```bash
git clone https://github.com/Canesman/Python-Package-Library-Manager.git
cd Python-Package-Library-Manager
python "Python Manager.py"
```

## Usage

### Packages Tab

- Install/uninstall packages
- Install from requirements.txt
- Check versions
- List installed libraries

### Updates Tab

- Scan for outdated packages
- Update all outdated packages

### Tools Tab

- Run “Fix pip environment”

### Output Window

Streams pip output live.

### Interpreter Info

Shows the Python installation being managed.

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

## Troubleshooting

### 1. Dependency Resolver Warnings

Happens when pip installs something that breaks another package’s requirements.

Fix:

```bash
pip uninstall <package>
```

Or use a separate venv.

### 2. Permission Errors (Windows)

Use Admin or a venv:

```bash
python -m venv .venv
.venv\Scripts\activate
python "Python Manager.py"
```

### 3. “No module named pip”

Run Fix pip environment or reinstall Python.

### 4. GUI Freezing

Wait for pip (large downloads), or restart GUI.

### 5. Wrong Interpreter

App shows:

```
Using Python: C:\Path\To\python.exe
```

Activate desired venv first.

### 6. Update-all failures

Try:

```bash
pip install --upgrade <package>
```

## Author

Developed by **Crypto Tracers LLC**
