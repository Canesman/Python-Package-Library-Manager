# Python Manager
# This script provides management utilities for Python environments, packages, and scripts.

import sys
import subprocess
import threading
import json
import queue  # thread-safe communication from workers to GUI
from typing import Optional
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from tkinter import filedialog
from subprocess import CalledProcessError

DEFAULT_PACKAGE_NAME = ""


class PythonManagerGUI(tk.Tk):
    """Main GUI application class for managing Python packages via pip."""

    def __init__(self):
        super().__init__()

        # Basic window configuration
        self.title("Python Package and Library Manager")
        self.geometry("950x600")

        # Handle to the background worker thread for pip operations
        self.worker_thread = None

        # Thread-safe queue for log/output messages from worker threads
        self.log_queue = queue.Queue()

        # Main frame that contains everything
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Notebook (tab control) for Packages / Updates / Tools
        self.notebook = ttk.Notebook(main_frame)
        # Let the notebook grow with the window both horizontally and vertically
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Individual tabs
        self.packages_tab = ttk.Frame(self.notebook)
        self.updates_tab = ttk.Frame(self.notebook)
        self.tools_tab = ttk.Frame(self.notebook)

        # Add tabs to notebook
        self.notebook.add(self.packages_tab, text="Packages")
        self.notebook.add(self.updates_tab, text="Updates")
        self.notebook.add(self.tools_tab, text="Tools")

        # ---- Packages tab ----
        self._build_packages_tab()

        # ---- Updates tab ----
        self._build_updates_tab()

        # ---- Tools tab ----
        self._build_tools_tab()

        # Prominent security warning about installing third-party packages
        warning_text = (
            "WARNING: Installing third-party packages or running requirements files "
            "may install untrusted code. Review package sources before installing."
        )
        self.warning_label = ttk.Label(main_frame, text=warning_text, foreground="red", wraplength=900)
        self.warning_label.pack(anchor="w", pady=(0, 5))

        # Status label (shows current operation status)
        self.status_var = tk.StringVar(value="Status: Idle")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var)
        self.status_label.pack(anchor="w", pady=(0, 5))

        # Progress bar (indeterminate, spins while a task is running)
        self.progress_bar = ttk.Progressbar(main_frame, mode="indeterminate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        # Output label + scrollable text box for pip output
        output_label = ttk.Label(main_frame, text="pip output:")
        output_label.pack(anchor="w")

        self.output_box = ScrolledText(main_frame, wrap=tk.WORD, height=18)
        self.output_box.pack(fill=tk.BOTH, expand=True)
        self.output_box.configure(state=tk.DISABLED)

        # Start polling the log queue from the main thread
        self._process_log_queue()

        # Info at bottom (shows which Python interpreter is being used)
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(5, 0))

        python_path = sys.executable
        ttk.Label(
            info_frame,
            text=f"Using Python: {python_path}",
            font=("Segoe UI", 8)
        ).pack(side=tk.LEFT)

        # Save Log button at the bottom-right
        self.save_log_button = ttk.Button(info_frame, text="Save Log", command=self.save_log)
        self.save_log_button.pack(side=tk.RIGHT)

    # ================== UI BUILDERS ==================

    def _build_packages_tab(self):
        """Build the UI elements for the 'Packages' tab."""
        # Package row (label + entry + hint)
        pkg_frame = ttk.Frame(self.packages_tab)
        pkg_frame.pack(fill=tk.X, pady=(10, 10), padx=5)

        ttk.Label(pkg_frame, text="Package:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        # Text variable for the package name input (start empty to avoid accidental installs)
        self.package_var = tk.StringVar(value=DEFAULT_PACKAGE_NAME)
        self.pkg_entry = ttk.Entry(pkg_frame, textvariable=self.package_var, width=30)
        self.pkg_entry.pack(side=tk.LEFT, padx=(5, 10))

        # Small hint about typical package names
        pkg_tip = ttk.Label(
            pkg_frame,
            text="(e.g. tkinter, numpy, pandas, flask, etc.)",
            font=("Segoe UI", 8, "italic")
        )
        pkg_tip.pack(side=tk.LEFT)

        # First button row: install / uninstall / upgrade / requirements
        btn_row1 = ttk.Frame(self.packages_tab)
        btn_row1.pack(fill=tk.X, pady=(0, 5), padx=5)

        # Install / upgrade single package
        self.install_button = ttk.Button(
            btn_row1,
            text="Install package",
            command=self.start_install
        )
        self.install_button.pack(side=tk.LEFT)

        # Toggle for adding --upgrade to the install command
        self.upgrade_var = tk.BooleanVar(value=False)
        self.upgrade_check = ttk.Checkbutton(
            btn_row1,
            text="--upgrade",
            variable=self.upgrade_var
        )
        self.upgrade_check.pack(side=tk.LEFT, padx=(10, 10))

        # Uninstall single package (non-interactive, uses -y)
        self.uninstall_button = ttk.Button(
            btn_row1,
            text="Uninstall package",
            command=self.uninstall_package
        )
        self.uninstall_button.pack(side=tk.LEFT, padx=(0, 10))

        # Install packages from a requirements.txt file
        self.reqs_button = ttk.Button(
            btn_row1,
            text="Install from requirements.txt",
            command=self.install_from_requirements
        )
        self.reqs_button.pack(side=tk.LEFT)

        # Second button row: status / checks
        btn_row2 = ttk.Frame(self.packages_tab)
        btn_row2.pack(fill=tk.X, pady=(5, 10), padx=5)

        # Check if the given package is installed (pip show)
        self.check_installed_button = ttk.Button(
            btn_row2,
            text="Check if installed",
            command=self.check_if_installed
        )
        self.check_installed_button.pack(side=tk.LEFT)

        # Check version of the package (pip show, look at Version: line)
        self.check_version_button = ttk.Button(
            btn_row2,
            text="Check version",
            command=self.check_version
        )
        self.check_version_button.pack(side=tk.LEFT, padx=(5, 5))

        # Show full list of installed packages (pip list)
        self.show_installed_button = ttk.Button(
            btn_row2,
            text="Show installed packages",
            command=self.show_installed_packages
        )
        self.show_installed_button.pack(side=tk.LEFT, padx=(5, 0))

    def _build_updates_tab(self):
        """Build the UI elements for the 'Updates' tab."""
        frame = ttk.Frame(self.updates_tab)
        frame.pack(fill=tk.X, pady=10, padx=5)

        # Show all outdated packages (pip list --outdated)
        self.check_updates_button = ttk.Button(
            frame,
            text="Check for updates",
            command=self.check_for_updates
        )
        self.check_updates_button.pack(side=tk.LEFT, padx=(0, 10))

        # Automatically upgrade every outdated package
        self.update_all_button = ttk.Button(
            frame,
            text="Update all outdated packages",
            command=self.update_all_outdated
        )
        self.update_all_button.pack(side=tk.LEFT)

        # Helper text explaining what each button does
        desc = ttk.Label(
            self.updates_tab,
            text="Tip: 'Check for updates' shows a list of outdated packages.\n"
                 "'Update all outdated packages' will upgrade everything pip reports as outdated.",
            justify=tk.LEFT
        )
        desc.pack(anchor="w", padx=5, pady=(5, 0))

    def _build_tools_tab(self):
        """Build the UI elements for the 'Tools' tab."""
        frame = ttk.Frame(self.tools_tab)
        frame.pack(fill=tk.X, pady=10, padx=5)

        # One-click "repair" pipeline for pip
        self.fix_env_button = ttk.Button(
            frame,
            text="Fix pip environment",
            command=self.fix_pip_environment
        )
        self.fix_env_button.pack(side=tk.LEFT)

        # Description of what "Fix pip environment" does
        desc = ttk.Label(
            self.tools_tab,
            text=(
                "Fix pip environment will run:\n"
                "  1) python -m pip install --upgrade pip\n"
                "  2) python -m pip check\n"
                "  3) python -m pip cache purge\n\n"
                "Use this if pip is acting weird or you suspect dependency issues."
            ),
            justify=tk.LEFT
        )
        desc.pack(anchor="w", padx=5, pady=(5, 0))

    # ================== UTILS ==================

    def get_package_name(self) -> str:
        """
        Returns the current package name from the entry.
        Does NOT substitute a non-package placeholder; returns an empty string if nothing entered.
        """
        return self.package_var.get().strip()

    def clear_output(self):
        """Clear the pip output text box (main-thread only)."""
        self.output_box.configure(state=tk.NORMAL)
        self.output_box.delete("1.0", tk.END)
        self.output_box.configure(state=tk.DISABLED)

    def append_output(self, text: str):
        """
        Thread-safe way to log output from anywhere.
        This does NOT touch Tk directly; it just enqueues text.
        The main thread will pick it up in _process_log_queue().
        """
        self.log_queue.put(text)

    def _process_log_queue(self):
        """
        Periodically called on the main thread to drain the log queue
        and update the Text widget. This is the ONLY place that
        actually modifies the output_box.
        """
        try:
            while True:
                text = self.log_queue.get_nowait()
                self.output_box.configure(state=tk.NORMAL)
                self.output_box.insert(tk.END, text)
                self.output_box.see(tk.END)
                self.output_box.configure(state=tk.DISABLED)
        except queue.Empty:
            pass

        # Schedule the next check
        self.after(50, self._process_log_queue)

    def set_buttons_state(self, state: str):
        """
        Enable or disable all interactive controls.
        Used while pip tasks are running to prevent overlapping operations.
        """
        widgets = [
            # Packages tab
            getattr(self, "install_button", None),
            getattr(self, "uninstall_button", None),
            getattr(self, "reqs_button", None),
            getattr(self, "check_installed_button", None),
            getattr(self, "check_version_button", None),
            getattr(self, "show_installed_button", None),
            getattr(self, "upgrade_check", None),
            getattr(self, "pkg_entry", None),

            # Updates tab
            getattr(self, "check_updates_button", None),
            getattr(self, "update_all_button", None),

            # Tools tab
            getattr(self, "fix_env_button", None),
        ]
        for w in widgets:
            if w is None:
                continue
            try:
                w.configure(state=state)
            except tk.TclError:
                # In case any widget is destroyed or not ready
                pass

    def begin_task(self, action_label: str):
        """
        Prepare the UI for a long-running task:
        - clear log
        - update status
        - disable buttons
        - start the progress bar animation
        """
        self.clear_output()
        self.status_var.set(f"Status: {action_label}...")
        self.set_buttons_state("disabled")
        try:
            self.progress_bar.start(10)
        except tk.TclError:
            # Progress bar may not be available in some edge cases
            pass

    def end_task(self, final_status: Optional[str] = None):
        """
        Wrap up a long-running task:
        - update final status (if provided)
        - re-enable buttons
        - stop the progress bar animation
        """
        if final_status:
            self.status_var.set(final_status)
        self.set_buttons_state("normal")
        try:
            self.progress_bar.stop()
        except tk.TclError:
            pass

    def start_pip_task(self, cmd, action_label: str):
        """
        Generic runner for a single pip command.
        Spawns a background thread to avoid freezing the GUI.
        All output is sent via append_output() (queue) and rendered
        on the main thread by _process_log_queue().
        """
        # Avoid starting a new task if one is already running
        if self.worker_thread and self.worker_thread.is_alive():
            return  # something already running

        self.begin_task(action_label)

        def target():
            try:
                # Show the command being executed
                self.append_output(f"Running: {' '.join(cmd)}\n\n")

                # Spawn pip as a subprocess and stream its combined stdout+stderr
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                # Read pip output line-by-line and show it in the GUI (via queue)
                for line in process.stdout:
                    self.append_output(line)

                process.wait()

                # Set appropriate status based on return code
                if process.returncode == 0:
                    final_status = f"Status: {action_label} completed successfully"
                    tail_msg = f"\n\n{action_label} finished successfully.\n"
                else:
                    final_status = (
                        f"Status: {action_label} failed (exit code {process.returncode})"
                    )
                    tail_msg = (
                        f"\n\n{action_label} failed with exit code {process.returncode}.\n"
                    )

                self.append_output(tail_msg)
                # Update status and UI from the main thread
                self.after(0, lambda: self.end_task(final_status))

            except Exception as e:
                # Catch-all for unexpected errors in the pip subprocess
                self.append_output(f"\n\nUnexpected error during {action_label}: {e}\n")
                self.after(0, lambda: self.end_task(f"Status: {action_label} error"))

        # Launch the worker thread
        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()

    # ================== BUTTON ACTIONS: PACKAGES ==================

    def start_install(self):
        """Handle 'Install package' button click."""
        pkg = self.get_package_name()
        if not pkg:
            self.append_output("Please enter a package name.\n")
            return

        cmd = [sys.executable, "-m", "pip", "install"]
        if self.upgrade_var.get():
            cmd.append("--upgrade")
        cmd.append(pkg)

        self.start_pip_task(cmd, f"Install {pkg}")

    def uninstall_package(self):
        """Handle 'Uninstall package' button click."""
        pkg = self.get_package_name()
        if not pkg:
            self.append_output("Please enter a package name.\n")
            return

        # Confirm destructive action
        if not messagebox.askyesno("Confirm uninstall", f"Are you sure you want to uninstall '{pkg}'?"):
            self.append_output(f"Uninstall of {pkg} cancelled by user.\n")
            return

        cmd = [sys.executable, "-m", "pip", "uninstall", "-y", pkg]
        self.start_pip_task(cmd, f"Uninstall {pkg}")

    def install_from_requirements(self):
        """Handle 'Install from requirements.txt' button click."""
        path = filedialog.askopenfilename(
            title="Select requirements.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        # Confirm running an external requirements file
        if not messagebox.askyesno("Confirm install from requirements", f"Install packages from:\n{path}?"):
            self.append_output("Install from requirements cancelled by user.\n")
            return

        cmd = [sys.executable, "-m", "pip", "install", "-r", path]
        self.start_pip_task(cmd, f"Install from {path}")

    def show_installed_packages(self):
        """Run 'pip list' and display all installed packages."""
        cmd = [sys.executable, "-m", "pip", "list"]
        self.start_pip_task(cmd, "Show installed packages")

    def check_if_installed(self):
        """Run 'pip show <package>' to see if a package is installed."""
        pkg = self.get_package_name()
        if not pkg:
            self.append_output("Please enter a package name.\n")
            return

        cmd = [sys.executable, "-m", "pip", "show", pkg]
        self.start_pip_task(cmd, f"Check if {pkg} is installed")

    def check_version(self):
        """Run 'pip show <package>' to see its version and details."""
        pkg = self.get_package_name()
        if not pkg:
            self.append_output("Please enter a package name.\n")
            return

        cmd = [sys.executable, "-m", "pip", "show", pkg]
        self.start_pip_task(cmd, f"Check version of {pkg}")

    # ================== BUTTON ACTIONS: UPDATES ==================

    def check_for_updates(self):
        """Run 'pip list --outdated' and show outdated packages in a table format."""
        cmd = [sys.executable, "-m", "pip", "list", "--outdated", "--format=columns"]
        self.start_pip_task(cmd, "Check for updates")

    def update_all_outdated(self):
        """
        Find all outdated packages via JSON and upgrade them in a single pip command.
        This function now:
        - captures 'pip list --outdated --format=json' output reliably,
        - attempts to locate the JSON array in the captured output and parse it,
        - then streams the upgrade step output for visibility.
        """
        # Avoid overlapping tasks
        if self.worker_thread and self.worker_thread.is_alive():
            return

        # Ask for confirmation before upgrading everything
        if not messagebox.askyesno("Confirm update all", "This will upgrade all outdated packages. Continue?"):
            self.append_output("Update-all cancelled by user.\n")
            return

        action_label = "Update all outdated packages"
        self.begin_task(action_label)

        def target():
            try:
                # Step 1: get outdated packages as JSON (capture whole output to avoid parse issues)
                list_cmd = [
                    sys.executable,
                    "-m",
                    "pip",
                    "list",
                    "--outdated",
                    "--format=json",
                ]
                self.append_output(f"Getting outdated packages:\n{' '.join(list_cmd)}\n\n")

                try:
                    output = subprocess.check_output(list_cmd, stderr=subprocess.STDOUT, text=True)
                    # Show the raw output in the UI
                    self.append_output(output)
                except CalledProcessError as e:
                    # pip returned non-zero while listing; show combined output and abort.
                    self.append_output(e.output or f"\nCommand failed with exit code {e.returncode}\n")
                    self.after(
                        0,
                        lambda: self.end_task(
                            f"Status: Failed to get outdated packages (exit code {e.returncode})"
                        ),
                    )
                    return

                # Robustly find the JSON array inside output (some pip outputs may have extra warnings)
                start = output.find('[')
                end = output.rfind(']')
                if start == -1 or end == -1 or end < start:
                    self.append_output("\nCould not find JSON output from pip. Aborting update-all.\n")
                    self.after(0, lambda: self.end_task("Status: JSON parse error"))
                    return

                json_text = output[start:end + 1]
                try:
                    outdated_data = json.loads(json_text)
                except Exception as e:
                    self.append_output(f"\n\nJSON parsing error: {e}\n")
                    self.after(0, lambda: self.end_task("Status: JSON parse error"))
                    return

                # Extract just the package names
                outdated_pkgs = [pkg["name"] for pkg in outdated_data]

                if not outdated_pkgs:
                    # Nothing to update
                    self.append_output("\nNo outdated packages found.\n")
                    self.after(0, lambda: self.end_task("Status: No outdated packages found"))
                    return

                self.append_output(
                    "\nOutdated packages detected:\n  " + ", ".join(outdated_pkgs) + "\n"
                )

                # Step 2: upgrade them all in one command and stream output
                cmd = [
                    sys.executable,
                    "-m",
                    "pip",
                    "install",
                    "--upgrade",
                ] + outdated_pkgs

                self.append_output(f"\nUpdating packages:\n{' '.join(cmd)}\n\n")

                proc2 = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                )

                # Stream upgrade output
                for line in proc2.stdout:
                    self.append_output(line)

                proc2.wait()

                # Final status depending on success/failure
                if proc2.returncode == 0:
                    self.append_output("\n\nAll outdated packages have been updated.\n")
                    self.after(
                        0,
                        lambda: self.end_task(
                            "Status: Updated all outdated packages successfully"
                        ),
                    )
                else:
                    self.append_output(
                        f"\n\nUpdate failed with exit code {proc2.returncode}.\n"
                    )
                    self.after(
                        0,
                        lambda: self.end_task(
                            f"Status: Update failed (exit code {proc2.returncode})"
                        ),
                    )

            except Exception as e:
                # Catch-all for unexpected errors in the update-all flow
                self.append_output(
                    f"\n\nUnexpected error during update all outdated: {e}\n"
                )
                self.after(
                    0,
                    lambda: self.end_task("Status: Update all outdated error"),
                )

        # Launch background worker thread
        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()

    # ================== BUTTON ACTIONS: TOOLS ==================

    def fix_pip_environment(self):
        """
        Run a simple 'repair' sequence for pip:
        1) Upgrade pip itself
        2) Run 'pip check' to detect dependency issues
        3) Purge pip cache
        """
        # Avoid overlapping tasks
        if self.worker_thread and self.worker_thread.is_alive():
            return

        action_label = "Fix pip environment"
        self.begin_task(action_label)

        def run_step(cmd, title):
            """
            Helper to run a single step (subprocess command) in the repair sequence.
            Streams output and returns the process exit code.
            """
            self.append_output(f"\n=== {title} ===\n")
            self.append_output(f"Running: {' '.join(cmd)}\n\n")

            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )

            for line in proc.stdout:
                self.append_output(line)

            proc.wait()
            self.append_output(f"\n[{title}] exit code: {proc.returncode}\n")
            return proc.returncode

        def target():
            try:
                # 1) Upgrade pip to the latest version
                rc1 = run_step(
                    [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
                    "Upgrade pip"
                )

                # 2) Check for dependency issues
                rc2 = run_step(
                    [sys.executable, "-m", "pip", "check"],
                    "Check installed packages"
                )

                # 3) Clear pip cache to remove old wheels, etc.
                rc3 = run_step(
                    [sys.executable, "-m", "pip", "cache", "purge"],
                    "Clear pip cache"
                )

                # Compose final status message based on individual step results
                if rc1 == 0 and rc2 == 0 and rc3 == 0:
                    final_status = "Status: Fix pip environment completed successfully"
                else:
                    final_status = (
                        f"Status: Fix pip environment finished with some errors "
                        f"(codes: {rc1}, {rc2}, {rc3})"
                    )

                self.after(0, lambda: self.end_task(final_status))

            except Exception as e:
                self.append_output(f"\n\nUnexpected error during fix pip environment: {e}\n")
                self.after(
                    0,
                    lambda: self.end_task("Status: Fix pip environment error"),
                )

        # Launch background repair worker
        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()

    def save_log(self):
        """Save the current output box contents to a file chosen by the user."""
        path = filedialog.asksaveasfilename(
            title="Save log as",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            content = self.output_box.get("1.0", tk.END)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.append_output(f"\nLog saved to: {path}\n")
        except Exception as e:
            self.append_output(f"\nFailed to save log: {e}\n")


if __name__ == "__main__":
    # Entry point for the application
    app = PythonManagerGUI()
    app.mainloop()
