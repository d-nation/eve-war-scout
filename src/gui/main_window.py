"""
Main GUI window for Eve War Scout.
Provides interface for system input, region selection, and monitoring control.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime
from typing import Optional

from ..config.manager import ConfigManager
from ..capture.screenshot import ScreenshotCapture
from ..ocr.parser import OCRParser
from ..ocr.ship_detector import ShipDetector
from ..esi.client import ESIClient
from ..esi.models import WarTarget
from ..data.csv_writer import CSVWriter
from ..data.report_generator import ReportGenerator
from .region_selector import select_region


class MainWindow:
    """Main application window."""

    def __init__(self):
        """Initialize the main window."""
        print("Initializing components...")
        # Initialize components
        self.config = ConfigManager()
        self.screenshot_capture = ScreenshotCapture()
        self.ocr_parser = OCRParser()
        self.ship_detector = ShipDetector()
        self.esi_client = ESIClient()
        self.csv_writer = CSVWriter(self.config.get_output_file())
        self.report_generator = ReportGenerator(self.config.get_output_file())

        # Monitoring state
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.session_targets_count = 0

        print("Creating GUI window...")
        # Create GUI
        self.root = tk.Tk()
        self.root.title("Eve War Scout")
        self.root.geometry("600x400")
        self.root.resizable(False, False)

        print("Creating widgets...")
        self._create_widgets()
        print("Loading saved settings...")
        self._load_saved_settings()
        print("MainWindow initialization complete!")

    def _create_widgets(self):
        """Create GUI widgets."""
        # Main frame - use pack for simpler layout
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title_label = tk.Label(
            main_frame,
            text="Eve War Scout",
            font=("Arial", 16, "bold"),
            bg="white"
        )
        title_label.pack(pady=(0, 20))

        # System input
        system_frame = tk.Frame(main_frame, bg="white")
        system_frame.pack(fill=tk.X, pady=5)

        tk.Label(system_frame, text="System Name:", bg="white").pack(side=tk.LEFT, padx=5)
        self.system_entry = tk.Entry(system_frame, width=30)
        self.system_entry.pack(side=tk.LEFT, padx=5)

        # Region selection
        region_container = tk.Frame(main_frame, bg="white")
        region_container.pack(fill=tk.X, pady=5)

        tk.Label(region_container, text="Screenshot Region:", bg="white").pack(side=tk.LEFT, padx=5)

        self.region_button = tk.Button(
            region_container,
            text="Select Region",
            command=self.select_region
        )
        self.region_button.pack(side=tk.LEFT, padx=5)

        self.region_label = tk.Label(region_container, text="Not set", bg="white")
        self.region_label.pack(side=tk.LEFT, padx=5)

        # Monitoring controls
        control_frame = tk.Frame(main_frame, bg="white")
        control_frame.pack(pady=20)

        self.start_button = tk.Button(
            control_frame,
            text="Start Monitoring",
            command=self.start_monitoring,
            width=20
        )
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = tk.Button(
            control_frame,
            text="Stop Monitoring",
            command=self.stop_monitoring,
            width=20,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)

        # Report generation button
        report_frame = tk.Frame(main_frame, bg="white")
        report_frame.pack(pady=10)

        self.report_button = tk.Button(
            report_frame,
            text="Generate Report",
            command=self.generate_report,
            width=20,
            bg="#4CAF50",
            fg="black"
        )
        self.report_button.pack()

        # Status display
        status_frame = tk.LabelFrame(main_frame, text="Status", bg="white", padx=10, pady=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.status_text = tk.Text(status_frame, height=10, width=60, state=tk.DISABLED)
        self.status_text.pack(fill=tk.BOTH, expand=True)

        # Initial status
        self.update_status("Ready. Configure system and region, then start monitoring.")

    def _load_saved_settings(self):
        """Load saved settings from config."""
        # Load last system
        last_system = self.config.get_last_system()
        if last_system:
            self.system_entry.insert(0, last_system)

        # Load region
        region = self.config.get_region()
        if region:
            self.region_label.config(
                text=f"{region['width']}x{region['height']} at ({region['x']}, {region['y']})"
            )

    def update_status(self, message: str):
        """
        Update status text display.

        Args:
            message: Status message to display
        """
        self.status_text.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)

    def select_region(self):
        """Open region selector to choose screenshot area."""
        try:
            # Get available monitors
            monitors = self.screenshot_capture.get_monitors()
            self.update_status(f"Found {len(monitors)} monitor(s)")

            # If multiple monitors, let user choose
            monitor_index = 1
            if len(monitors) > 1:
                # Create monitor selection dialog
                monitor_names = []
                for m in monitors:
                    monitor_names.append(
                        f"Monitor {m['index']}: {m['width']}x{m['height']} at ({m['left']}, {m['top']})"
                    )

                # Simple dialog to choose monitor
                choice_dialog = tk.Toplevel(self.root)
                choice_dialog.title("Select Monitor")
                choice_dialog.geometry("400x300")
                choice_dialog.transient(self.root)
                choice_dialog.grab_set()

                selected_monitor = tk.IntVar(value=1)

                tk.Label(
                    choice_dialog,
                    text="Which monitor is Eve Online on?",
                    font=("Arial", 12, "bold")
                ).pack(pady=10)

                for i, name in enumerate(monitor_names, start=1):
                    tk.Radiobutton(
                        choice_dialog,
                        text=name,
                        variable=selected_monitor,
                        value=i,
                        font=("Arial", 11)
                    ).pack(anchor=tk.W, padx=20, pady=5)

                def on_monitor_selected():
                    choice_dialog.destroy()

                tk.Button(
                    choice_dialog,
                    text="Continue",
                    command=on_monitor_selected,
                    bg="green",
                    fg="white",
                    font=("Arial", 12),
                    padx=20,
                    pady=10
                ).pack(pady=20)

                choice_dialog.wait_window()
                monitor_index = selected_monitor.get()
                self.update_status(f"Selected monitor {monitor_index}")

            # Capture full screen of selected monitor
            self.update_status(f"Capturing screenshot of monitor {monitor_index}...")
            screenshot = self.screenshot_capture.capture_full_screen(monitor_index)
            self.update_status(f"Screenshot captured: {screenshot.size}")

            # Open region selector, passing self.root as parent
            self.update_status("Opening region selector...")
            region = select_region(screenshot, self.root)

            if region:
                x, y, width, height = region
                # Save to config with monitor index
                print(f"DEBUG: Saving region with monitor_index={monitor_index}")
                self.config.set_region(x, y, width, height, monitor_index)
                # Update label
                self.region_label.config(text=f"{width}x{height} on monitor {monitor_index}")
                self.update_status(f"Region selected: {width}x{height} on monitor {monitor_index}")
            else:
                self.update_status("Region selection cancelled")

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Region selection error:\n{error_details}")
            messagebox.showerror("Error", f"Failed to select region: {e}")
            self.update_status(f"Error selecting region: {e}")

    def start_monitoring(self):
        """Start monitoring for war targets."""
        # Validate inputs
        system = self.system_entry.get().strip()
        if not system:
            messagebox.showwarning("Missing System", "Please enter a system name")
            return

        region = self.config.get_region()
        if not region:
            messagebox.showwarning("Missing Region", "Please select a screenshot region")
            return

        # Save system name
        self.config.set_last_system(system)

        # Reset session counter
        self.session_targets_count = 0

        # Update UI
        self.monitoring = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.system_entry.config(state=tk.DISABLED)
        self.region_button.config(state=tk.DISABLED)

        self.update_status(f"Started monitoring in {system}")

        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self):
        """Stop monitoring."""
        self.monitoring = False

        # Update UI
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.system_entry.config(state=tk.NORMAL)
        self.region_button.config(state=tk.NORMAL)

        self.update_status(f"Stopped monitoring. Total targets found: {self.session_targets_count}")

    def generate_report(self):
        """Generate intelligence report from collected data."""
        try:
            # Generate report filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = f"data/reports/intel_report_{timestamp}.txt"

            # Ensure reports directory exists
            import os
            os.makedirs("data/reports", exist_ok=True)

            # Generate report
            self.update_status("Generating intelligence report...")
            self.report_generator.generate_report(report_path)

            # Show success message
            self.update_status(f"Report generated: {report_path}")
            messagebox.showinfo(
                "Report Generated",
                f"Intelligence report saved to:\n{report_path}"
            )

            # Open report in default text editor
            import subprocess
            subprocess.run(["open", report_path])

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Report generation error:\n{error_details}")
            messagebox.showerror("Error", f"Failed to generate report: {e}")
            self.update_status(f"Error generating report: {e}")

    def _monitoring_loop(self):
        """Main monitoring loop (runs in background thread)."""
        interval = self.config.get_screenshot_interval()
        system = self.system_entry.get().strip()
        region = self.config.get_region()

        while self.monitoring:
            try:
                # Capture screenshot - capture full monitor then crop to region
                self.update_status("Capturing screenshot...")

                # Get which monitor to capture
                monitor_index = region.get('monitor_index', 1)
                print(f"DEBUG: Region config: {region}")
                print(f"DEBUG: Using monitor_index={monitor_index}")

                # Capture full monitor
                full_screenshot = self.screenshot_capture.capture_full_screen(monitor_index)

                # Crop to selected region
                screenshot = full_screenshot.crop((
                    region['x'],
                    region['y'],
                    region['x'] + region['width'],
                    region['y'] + region['height']
                ))

                self.update_status(f"Captured region {region['width']}x{region['height']} from monitor {monitor_index}")

                # Save only the latest screenshot (overwrite previous)
                import os
                debug_dir = "data/debug_screenshots"
                os.makedirs(debug_dir, exist_ok=True)
                debug_path = f"{debug_dir}/latest_capture.png"
                screenshot.save(debug_path)
                self.update_status(f"Saved latest screenshot to {debug_path}")
                self.update_status(f"Screenshot size: {screenshot.size}, mode: {screenshot.mode}")

                # Run OCR with table extraction
                self.update_status("Running OCR with table detection...")
                words = self.ocr_parser.extract_table_data(screenshot, debug_path=debug_path)
                self.update_status(f"OCR extracted {len(words)} words")

                # Show sample words for debugging
                if words:
                    sample = [f"{w['text']}@({w['left']},{w['top']})" for w in words[:10]]
                    self.update_status(f"Sample: {sample}")

                # Detect targets using table-aware method
                self.update_status("Detecting high-value ships...")
                column_ranges = self.config.get_column_ranges()
                targets = self.ship_detector.detect_targets_from_table(words, column_ranges)

                if targets:
                    self.update_status(f"━━━ Found {len(targets)} high-value ship(s) ━━━")

                    # Show all detected ships
                    for pilot_name, ship_type in targets:
                        self.update_status(f"  • {ship_type}: {pilot_name}")

                    # Query ESI API for each target
                    war_eligible_count = 0
                    for pilot_name, ship_type in targets:
                        self.update_status(f"\nChecking pilot: {pilot_name} ({ship_type})...")

                        result = self.esi_client.get_full_pilot_info(pilot_name)

                        if result:
                            pilot, corp, alliance = result

                            # Create war target object
                            war_target = WarTarget(
                                pilot=pilot,
                                corporation=corp,
                                alliance=alliance,
                                ship_type=ship_type,
                                system=system,
                                war_eligible=False  # Will be calculated in __post_init__
                            )

                            # Update counter
                            self.session_targets_count += 1
                            if war_target.war_eligible:
                                war_eligible_count += 1

                            status_msg = f"  Corp: {corp.name}"
                            if alliance:
                                status_msg += f" | Alliance: {alliance.name}"
                            status_msg += f" | War Eligible: {'YES' if war_target.war_eligible else 'NO (NPC corp)'}"

                            self.update_status(status_msg)

                            # Write to CSV (only if war-eligible and not duplicate)
                            was_written = self.csv_writer.write_target(war_target)
                            if was_written:
                                self.update_status(f"  ✓ Recorded to CSV")
                            elif war_target.war_eligible:
                                self.update_status(f"  ≈ Skipped (duplicate - already seen recently)")
                            else:
                                self.update_status(f"  ✗ Skipped (NPC corp not war-eligible)")
                        else:
                            self.update_status(f"  ✗ ERROR: Could not find pilot '{pilot_name}' in ESI")
                            self.update_status(f"     (Check spelling or OCR accuracy)")

                    self.update_status(f"\n━━━ Summary: {len(targets)} ships, {war_eligible_count} war-eligible ━━━")

                else:
                    self.update_status("━━━ No high-value ships detected ━━━")
                    self.update_status("  (Looking for: Freighters, Battleships, Orcas, T2 Mining ships)")
                    if words:
                        self.update_status(f"  OCR found text but no ship matches")

                # Wait for next interval
                self.update_status(f"Waiting {interval} seconds until next scan...")
                time.sleep(interval)

            except Exception as e:
                self.update_status(f"Error during monitoring: {e}")
                time.sleep(5)  # Wait a bit before retrying

    def run(self):
        """Run the application."""
        self.root.mainloop()

    def cleanup(self):
        """Cleanup resources."""
        self.monitoring = False
        self.screenshot_capture.close()
