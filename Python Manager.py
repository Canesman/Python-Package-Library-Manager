# Python Manager
# This script provides management utilities for Python environments, packages, and scripts.
import sys
import subprocess
import threading
import json
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from tkinter import filedialog

DEFAULT_PACKAGE_NAME = "Python Package and Library Manager"


class PythonManagerGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Python Package and Library Manager")
        self.geometry("950x600")

        self.worker_thread = None

        # Main frame
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Notebook (tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.X, pady=(0, 10))

        self.packages_tab = ttk.Frame(self.notebook)
        self.updates_tab = ttk.Frame(self.notebook)
        self.tools_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.packages_tab, text="Packages")
        self.notebook.add(self.updates_tab, text="Updates")
        self.notebook.add(self.tools_tab, text="Tools")

        # ---- Packages tab ----
        self._build_packages_tab()

        # ---- Updates tab ----
        self._build_updates_tab()

        # ---- Tools tab ----
        self._build_tools_tab()

        # Status label
        self.status_var = tk.StringVar(value="Status: Idle")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var)
        self.status_label.pack(anchor="w", pady=(0, 5))

        # Progress bar (indeterminate)
        self.progress_bar = ttk.Progressbar(main_frame, mode="indeterminate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        # Output label + box
        output_label = ttk.Label(main_frame, text="pip output:")
        output_label.pack(anchor="w")

        self.output_box = ScrolledText(main_frame, wrap=tk.WORD, height=18)
        self.output_box.pack(fill=tk.BOTH, expand=True)
        self.output_box.configure(state=tk.DISABLED)

        # Info at bottom
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(5, 0))

        python_path = sys.executable
        ttk.Label(
            info_frame,
            text=f"Using Python: {python_path}",
            font=("Segoe UI", 8)
        ).pack(side=tk.LEFT)

    # ================== UI BUILDERS ==================

    def _build_packages_tab(self):
        # Package row
        pkg_frame = ttk.Frame(self.packages_tab)
        pkg_frame.pack(fill=tk.X, pady=(10, 10), padx=5)

        ttk.Label(pkg_frame, text="Package:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        self.package_var = tk.StringVar(value=DEFAULT_PACKAGE_NAME)
        self.pkg_entry = ttk.Entry(pkg_frame, textvariable=self.package_var, width=30)
        self.pkg_entry.pack(side=tk.LEFT, padx=(5, 10))

        pkg_tip = ttk.Label(
            pkg_frame,
            text="(e.g. tkinter, numpy, pandas, flask, etc.)",
            font=("Segoe UI", 8, "italic")
        )
        pkg_tip.pack(side=tk.LEFT)

        # First button row: install / uninstall / upgrade / requirements
        btn_row1 = ttk.Frame(self.packages_tab)
        btn_row1.pack(fill=tk.X, pady=(0, 5), padx=5)

        self.install_button = ttk.Button(
            btn_row1,
            text="Install package",
            command=self.start_install
        )
        self.install_button.pack(side=tk.LEFT)

        self.upgrade_var = tk.BooleanVar(value=False)
        self.upgrade_check = ttk.Checkbutton(
            btn_row1,
            text="--upgrade",
            variable=self.upgrade_var
        )
        self.upgrade_check.pack(side=tk.LEFT, padx=(10, 10))

        self.uninstall_button = ttk.Button(
            btn_row1,
            text="Uninstall package",
            command=self.uninstall_package
        )
        self.uninstall_button.pack(side=tk.LEFT, padx=(0, 10))

        self.reqs_button = ttk.Button(
            btn_row1,
            text="Install from requirements.txt",
            command=self.install_from_requirements
        )
        self.reqs_button.pack(side=tk.LEFT)

        # Second button row: status / checks
        btn_row2 = ttk.Frame(self.packages_tab)
        btn_row2.pack(fill=tk.X, pady=(5, 10), padx=5)

        self.check_installed_button = ttk.Button(
            btn_row2,
            text="Check if installed",
            command=self.check_if_installed
        )
        self.check_installed_button.pack(side=tk.LEFT)

        self.check_version_button = ttk.Button(
            btn_row2,
            text="Check version",
            command=self.check_version
        )
        self.check_version_button.pack(side=tk.LEFT, padx=(5, 5))

        self.show_installed_button = ttk.Button(
            btn_row2,
            text="Show installed packages",
            command=self.show_installed_packages
        )
        self.show_installed_button.pack(side=tk.LEFT, padx=(5, 0))

    def _build_updates_tab(self):
        frame = ttk.Frame(self.updates_tab)
        frame.pack(fill=tk.X, pady=10, padx=5)

        self.check_updates_button = ttk.Button(
            frame,
            text="Check for updates",
            command=self.check_for_updates
        )
        self.check_updates_button.pack(side=tk.LEFT, padx=(0, 10))

        self.update_all_button = ttk.Button(
            frame,
            text="Update all outdated packages",
            command=self.update_all_outdated
        )
        self.update_all_button.pack(side=tk.LEFT)

        desc = ttk.Label(
            self.updates_tab,
            text="Tip: 'Check for updates' shows a list of outdated packages.\n"
                 "'Update all outdated packages' will upgrade everything pip reports as outdated.",
            justify=tk.LEFT
        )
        desc.pack(anchor="w", padx=5, pady=(5, 0))

    def _build_tools_tab(self):
        frame = ttk.Frame(self.tools_tab)
        frame.pack(fill=tk.X, pady=10, padx=5)

        self.fix_env_button = ttk.Button(
            frame,
            text="Fix pip environment",
            command=self.fix_pip_environment
        )
        self.fix_env_button.pack(side=tk.LEFT)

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
        name = self.package_var.get().strip()
        return name or DEFAULT_PACKAGE_NAME

    def clear_output(self):
        self.output_box.configure(state=tk.NORMAL)
        self.output_box.delete("1.0", tk.END)
        self.output_box.configure(state=tk.DISABLED)

    def append_output(self, text: str):
        # For streaming output
        self.output_box.configure(state=tk.NORMAL)
        self.output_box.insert(tk.END, text)
        self.output_box.see(tk.END)
        self.output_box.configure(state=tk.DISABLED)

    def set_buttons_state(self, state: str):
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
                pass

    def begin_task(self, action_label: str):
        self.clear_output()
        self.status_var.set(f"Status: {action_label}...")
        self.set_buttons_state("disabled")
        try:
            self.progress_bar.start(10)
        except tk.TclError:
            pass

    def end_task(self, final_status: str | None = None):
        if final_status:
            self.status_var.set(final_status)
        self.set_buttons_state("normal")
        try:
            self.progress_bar.stop()
        except tk.TclError:
            pass

    def start_pip_task(self, cmd, action_label: str):
        """Generic runner for a single pip command."""
        if self.worker_thread and self.worker_thread.is_alive():
            return  # something already running

        self.begin_task(action_label)

        def target():
            try:
                self.append_output(f"Running: {' '.join(cmd)}\n\n")

                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                for line in process.stdout:
                    self.append_output(line)

                process.wait()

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
                self.after(0, lambda: self.end_task(final_status))

            except Exception as e:
                self.append_output(f"\n\nUnexpected error during {action_label}: {e}\n")
                self.after(0, lambda: self.end_task(f"Status: {action_label} error"))

        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()

    # ================== BUTTON ACTIONS: PACKAGES ==================

    def start_install(self):
        pkg = self.get_package_name()
        if not pkg:
            return

        cmd = [sys.executable, "-m", "pip", "install"]
        if self.upgrade_var.get():
            cmd.append("--upgrade")
        cmd.append(pkg)

        self.start_pip_task(cmd, f"Install {pkg}")

    def uninstall_package(self):
        pkg = self.get_package_name()
        if not pkg:
            return

        cmd = [sys.executable, "-m", "pip", "uninstall", "-y", pkg]
        self.start_pip_task(cmd, f"Uninstall {pkg}")

    def install_from_requirements(self):
        path = filedialog.askopenfilename(
            title="Select requirements.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        cmd = [sys.executable, "-m", "pip", "install", "-r", path]
        self.start_pip_task(cmd, f"Install from {path}")

    def show_installed_packages(self):
        cmd = [sys.executable, "-m", "pip", "list"]
        self.start_pip_task(cmd, "Show installed packages")

    def check_if_installed(self):
        pkg = self.get_package_name()
        if not pkg:
            return

        cmd = [sys.executable, "-m", "pip", "show", pkg]
        self.start_pip_task(cmd, f"Check if {pkg} is installed")

    def check_version(self):
        pkg = self.get_package_name()
        if not pkg:
            return

        cmd = [sys.executable, "-m", "pip", "show", pkg]
        self.start_pip_task(cmd, f"Check version of {pkg}")

    # ================== BUTTON ACTIONS: UPDATES ==================

    def check_for_updates(self):
        cmd = [sys.executable, "-m", "pip", "list", "--outdated", "--format=columns"]
        self.start_pip_task(cmd, "Check for updates")

    def update_all_outdated(self):
        """Find all outdated packages via JSON and upgrade them."""
        if self.worker_thread and self.worker_thread.is_alive():
            return

        action_label = "Update all outdated packages"
        self.begin_task(action_label)

        def target():
            try:
                # Step 1: get outdated packages
                list_cmd = [
                    sys.executable,
                    "-m",
                    "pip",
                    "list",
                    "--outdated",
                    "--format=json",
                ]
                self.append_output(f"Getting outdated packages:\n{' '.join(list_cmd)}\n\n")

                proc = subprocess.Popen(
                    list_cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                )

                json_output = ""
                for line in proc.stdout:
                    json_output += line
                    self.append_output(line)

                proc.wait()

                if proc.returncode != 0:
                    self.append_output(
                        f"\nFailed to get outdated packages (exit code {proc.returncode}).\n"
                    )
                    self.after(
                        0,
                        lambda: self.end_task(
                            f"Status: Failed to get outdated packages (exit code {proc.returncode})"
                        ),
                    )
                    return

                try:
                    outdated_data = json.loads(json_output)
                except Exception as e:
                    self.append_output(f"\n\nJSON parsing error: {e}\n")
                    self.after(0, lambda: self.end_task("Status: JSON parse error"))
                    return

                outdated_pkgs = [pkg["name"] for pkg in outdated_data]

                if not outdated_pkgs:
                    self.append_output("\nNo outdated packages found.\n")
                    self.after(0, lambda: self.end_task("Status: No outdated packages found"))
                    return

                self.append_output(
                    "\nOutdated packages detected:\n  " + ", ".join(outdated_pkgs) + "\n"
                )

                # Step 2: upgrade them all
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

                for line in proc2.stdout:
                    self.append_output(line)

                proc2.wait()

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
                self.append_output(
                    f"\n\nUnexpected error during update all outdated: {e}\n"
                )
                self.after(
                    0,
                    lambda: self.end_task("Status: Update all outdated error"),
                )

        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()

    # ================== BUTTON ACTIONS: TOOLS ==================

    def fix_pip_environment(self):
        """Run a small 'repair' sequence for pip."""
        if self.worker_thread and self.worker_thread.is_alive():
            return

        action_label = "Fix pip environment"
        self.begin_task(action_label)

        def run_step(cmd, title):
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
                # 1) Upgrade pip
                rc1 = run_step(
                    [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
                    "Upgrade pip"
                )

                # 2) pip check
                rc2 = run_step(
                    [sys.executable, "-m", "pip", "check"],
                    "Check installed packages"
                )

                # 3) Clear pip cache
                rc3 = run_step(
                    [sys.executable, "-m", "pip", "cache", "purge"],
                    "Clear pip cache"
                )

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

        self.worker_thread = threading.Thread(target=target, daemon=True)
        self.worker_thread.start()


if __name__ == "__main__":
    app = PythonManagerGUI()
    app.mainloop()
