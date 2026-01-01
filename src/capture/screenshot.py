"""
Screenshot capture module using mss library.
Supports cross-platform screenshot capture with region selection.
"""

import mss
import mss.tools
from PIL import Image
from typing import Optional, Dict, Tuple
import io


class ScreenshotCapture:
    """Handles screenshot capture for both full screen and regions."""

    def __init__(self):
        """Initialize the screenshot capture."""
        self.sct = mss.mss()

    def get_monitors(self) -> list:
        """
        Get list of all available monitors.

        Returns:
            List of monitor dictionaries with index and dimensions
        """
        monitors = []
        for i, monitor in enumerate(self.sct.monitors[1:], start=1):  # Skip monitor 0 (all monitors)
            monitors.append({
                'index': i,
                'left': monitor['left'],
                'top': monitor['top'],
                'width': monitor['width'],
                'height': monitor['height']
            })
        return monitors

    def capture_full_screen(self, monitor_index: int = 1) -> Image.Image:
        """
        Capture a full screen screenshot of the specified monitor.

        Args:
            monitor_index: Monitor number (1-based index)

        Returns:
            PIL Image object
        """
        # Get the specific monitor
        monitor = self.sct.monitors[monitor_index]

        # Create explicit region dict to ensure we only capture this monitor
        region = {
            "top": monitor["top"],
            "left": monitor["left"],
            "width": monitor["width"],
            "height": monitor["height"],
            "mon": monitor_index  # Explicitly specify monitor
        }

        screenshot = self.sct.grab(region)

        # Convert to PIL Image
        img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
        return img

    def capture_region(self, x: int, y: int, width: int, height: int) -> Image.Image:
        """
        Capture a screenshot of a specific screen region.

        Args:
            x: X coordinate of top-left corner
            y: Y coordinate of top-left corner
            width: Width of region
            height: Height of region

        Returns:
            PIL Image object
        """
        # Define the region to capture
        monitor = {
            "top": y,
            "left": x,
            "width": width,
            "height": height
        }

        screenshot = self.sct.grab(monitor)

        # Convert to PIL Image
        img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
        return img

    def get_screen_size(self) -> Tuple[int, int]:
        """
        Get the size of the primary monitor.

        Returns:
            Tuple of (width, height)
        """
        monitor = self.sct.monitors[1]
        return monitor["width"], monitor["height"]

    def close(self):
        """Close the screenshot context."""
        self.sct.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
