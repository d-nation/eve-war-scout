"""
Configuration manager for Eve War Scout.
Handles loading and saving configuration to config.json.
"""

import json
import os
from typing import Optional, Dict, Any


class ConfigManager:
    """Manages application configuration persistence."""

    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the configuration manager.

        Args:
            config_path: Path to the config file
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file.

        Returns:
            Configuration dictionary
        """
        if not os.path.exists(self.config_path):
            # Return default configuration
            return {
                "region": {
                    "x": None,
                    "y": None,
                    "width": None,
                    "height": None,
                    "monitor_index": 1
                },
                "last_system": "",
                "screenshot_interval": 30,
                "output_file": "data/war_targets.csv",
                "column_ranges": {
                    # Default column ranges (after 3x upscaling)
                    # These should be calibrated for each user's setup
                    "distance": [0, 450],
                    "pilot": [450, 1200],
                    "ship": [1200, 1800],
                    "corp": [1800, 2400],
                    "velocity": [2400, 9999]
                }
            }

        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Failed to load config: {e}")
            print("Using default configuration")
            return self._load_config()  # Returns default config

    def _save_config(self) -> None:
        """Save configuration to file."""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except IOError as e:
            print(f"Error: Failed to save config: {e}")

    def get_region(self) -> Optional[Dict[str, int]]:
        """
        Get saved screenshot region coordinates.

        Returns:
            Dictionary with x, y, width, height or None if not set
        """
        region = self.config.get("region", {})

        # Check if all required values are present and not None
        if all(region.get(key) is not None for key in ["x", "y", "width", "height"]):
            return region

        return None

    def set_region(self, x: int, y: int, width: int, height: int, monitor_index: int = 1) -> None:
        """
        Save screenshot region coordinates.

        Args:
            x: X coordinate of top-left corner (relative to monitor screenshot)
            y: Y coordinate of top-left corner (relative to monitor screenshot)
            width: Width of region
            height: Height of region
            monitor_index: Which monitor this region is on (1-based)
        """
        self.config["region"] = {
            "x": x,
            "y": y,
            "width": width,
            "height": height,
            "monitor_index": monitor_index
        }
        self._save_config()

    def get_last_system(self) -> str:
        """
        Get the last system name used.

        Returns:
            System name or empty string
        """
        return self.config.get("last_system", "")

    def set_last_system(self, system: str) -> None:
        """
        Save the last system name.

        Args:
            system: System name
        """
        self.config["last_system"] = system
        self._save_config()

    def get_screenshot_interval(self) -> int:
        """
        Get screenshot capture interval in seconds.

        Returns:
            Interval in seconds
        """
        return self.config.get("screenshot_interval", 30)

    def set_screenshot_interval(self, interval: int) -> None:
        """
        Set screenshot capture interval.

        Args:
            interval: Interval in seconds
        """
        self.config["screenshot_interval"] = interval
        self._save_config()

    def get_output_file(self) -> str:
        """
        Get the output CSV file path.

        Returns:
            File path
        """
        return self.config.get("output_file", "data/war_targets.csv")

    def set_output_file(self, filepath: str) -> None:
        """
        Set the output CSV file path.

        Args:
            filepath: File path
        """
        self.config["output_file"] = filepath
        self._save_config()

    def get_column_ranges(self) -> Dict[str, list]:
        """
        Get the column ranges for OCR parsing.

        Returns:
            Dictionary with column names as keys and [min, max] pixel positions
        """
        default_ranges = {
            "distance": [0, 450],
            "pilot": [450, 1200],
            "ship": [1200, 1800],
            "corp": [1800, 2400],
            "velocity": [2400, 9999]
        }
        return self.config.get("column_ranges", default_ranges)

    def set_column_ranges(self, distance, pilot, ship, corp, velocity) -> None:
        """
        Set custom column ranges for OCR parsing.

        Args:
            distance: Tuple of (min, max) pixel positions for distance column
            pilot: Tuple of (min, max) pixel positions for pilot name column
            ship: Tuple of (min, max) pixel positions for ship type column
            corp: Tuple of (min, max) pixel positions for corporation column
            velocity: Tuple of (min, max) pixel positions for velocity column
        """
        self.config["column_ranges"] = {
            "distance": list(distance),
            "pilot": list(pilot),
            "ship": list(ship),
            "corp": list(corp),
            "velocity": list(velocity)
        }
        self._save_config()
