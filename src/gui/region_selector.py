"""
Interactive region selector GUI.
Allows users to select a screen region by clicking and dragging.
"""

import tkinter as tk
from tkinter import messagebox
from PIL import Image
from typing import Optional, Tuple
import tempfile
import os


class RegionSelector:
    """Interactive region selection window."""

    def __init__(self, screenshot: Image.Image, parent=None):
        """
        Initialize the region selector.

        Args:
            screenshot: PIL Image of full screen
            parent: Parent window (optional)
        """
        self.screenshot = screenshot
        self.selected_region = None
        self.parent = parent

        # Hide parent window if provided
        if self.parent:
            self.parent.withdraw()

        # Create toplevel window instead of new Tk instance
        if parent:
            self.root = tk.Toplevel(parent)
        else:
            self.root = tk.Tk()

        # Calculate display scale factor (Retina displays)
        # If screenshot is much larger than expected, we need to scale down the display
        self.scale_factor = 1.0
        if self.screenshot.width > 2000 or self.screenshot.height > 1200:
            # Likely a Retina display - scale down by 2
            self.scale_factor = 0.5

        display_width = int(self.screenshot.width * self.scale_factor)
        display_height = int(self.screenshot.height * self.scale_factor)

        # Set window size to scaled size
        self.root.geometry(f"{display_width}x{display_height}+0+0")
        self.root.attributes('-topmost', True)
        self.root.configure(cursor="cross", bg="black")
        self.root.overrideredirect(True)  # Remove window decorations

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_cancel)

        # Drawing state
        self.start_x = None
        self.start_y = None
        self.rect_id = None

        # Create canvas with scaled size
        # Scale the screenshot for display if needed
        if self.scale_factor != 1.0:
            display_img = self.screenshot.resize(
                (display_width, display_height),
                Image.LANCZOS
            )
        else:
            display_img = self.screenshot

        self.canvas = tk.Canvas(
            self.root,
            width=display_width,
            height=display_height,
            highlightthickness=0,
            bg="black"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Force window to render
        self.root.update()

        # Ensure screenshot is in RGB mode
        if display_img.mode != 'RGB':
            display_img = display_img.convert('RGB')

        # Save as GIF for Tk compatibility
        self.temp_file = tempfile.NamedTemporaryFile(suffix='.gif', delete=False)
        self.temp_path = self.temp_file.name
        self.temp_file.close()

        # Save as GIF
        display_img.save(self.temp_path, 'GIF')

        # Load using tkinter PhotoImage
        self.photo = tk.PhotoImage(file=self.temp_path)

        # Add to canvas
        self.img_id = self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)

        # Force update
        self.canvas.update()

        # Simple instructions at top (using display coordinates)
        self.canvas.create_text(
            display_width // 2,
            20,
            text="CLICK AND DRAG to select your Eve Online overview area - Press ESC to close",
            fill="yellow",
            font=("Arial", 16, "bold"),
            tags="instructions"
        )

        # Place buttons on the canvas so they're always visible
        # Cancel button - bottom left corner
        self.cancel_button = tk.Button(
            self.canvas,
            text="✗ CANCEL (ESC)",
            command=self.on_cancel,
            bg="red",
            fg="white",
            font=("Arial", 16, "bold"),
            padx=40,
            pady=15,
            cursor="hand2"
        )
        self.canvas.create_window(
            20,
            display_height - 20,
            window=self.cancel_button,
            anchor=tk.SW
        )

        # Confirm button - bottom right corner
        self.confirm_button = tk.Button(
            self.canvas,
            text="✓ CONFIRM (ENTER)",
            command=self.on_confirm,
            bg="green",
            fg="white",
            font=("Arial", 16, "bold"),
            padx=40,
            pady=15,
            cursor="hand2"
        )
        self.confirm_window = self.canvas.create_window(
            display_width - 20,
            display_height - 20,
            window=self.confirm_button,
            anchor=tk.SE
        )

        # Bind events
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.root.bind("<Return>", self.on_confirm)
        self.root.bind("<Escape>", self.on_cancel)

    def on_mouse_down(self, event):
        """Handle mouse button press."""
        self.start_x = event.x
        self.start_y = event.y

        # Remove previous rectangle if exists
        if self.rect_id:
            self.canvas.delete(self.rect_id)

    def on_mouse_drag(self, event):
        """Handle mouse drag to draw rectangle."""
        if self.start_x is None or self.start_y is None:
            return

        # Remove previous rectangle and size label
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        self.canvas.delete("size_label")

        # Draw new rectangle with thicker outline
        self.rect_id = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            event.x,
            event.y,
            outline="red",
            width=4,
            tags="selection"
        )

        # Show current size
        width = abs(event.x - self.start_x)
        height = abs(event.y - self.start_y)
        self.canvas.create_text(
            (self.start_x + event.x) // 2,
            (self.start_y + event.y) // 2,
            text=f"{width} x {height}",
            fill="red",
            font=("Arial", 16, "bold"),
            tags="size_label"
        )

    def on_mouse_up(self, event):
        """Handle mouse button release."""
        if self.start_x is None or self.start_y is None:
            return

        # Calculate region
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)

        width = x2 - x1
        height = y2 - y1

        # Validate region size
        if width < 50 or height < 50:
            messagebox.showwarning(
                "Region Too Small",
                "Please select a larger region (minimum 50x50 pixels)"
            )
            self.start_x = None
            self.start_y = None
            if self.rect_id:
                self.canvas.delete(self.rect_id)
                self.rect_id = None
            return

        # Store selected region (scale back to original resolution)
        if self.scale_factor != 1.0:
            # Convert display coordinates back to original screenshot coordinates
            orig_x1 = int(x1 / self.scale_factor)
            orig_y1 = int(y1 / self.scale_factor)
            orig_width = int(width / self.scale_factor)
            orig_height = int(height / self.scale_factor)
            self.selected_region = (orig_x1, orig_y1, orig_width, orig_height)
        else:
            self.selected_region = (x1, y1, width, height)

        # Clear previous selection indicators
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        self.canvas.delete("size_label")
        self.canvas.delete("selection_indicator")

        # Draw final selection with thick green border
        self.rect_id = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline="#00FF00",  # Bright green
            width=6,
            tags="selection"
        )

        # Add semi-transparent green overlay in the selected area
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill="green",
            stipple="gray50",
            tags="selection_indicator"
        )

        # Show confirmation text at center of selection with background
        text_bg = self.canvas.create_rectangle(
            (x1 + x2) // 2 - 250,
            (y1 + y2) // 2 - 80,
            (x1 + x2) // 2 + 250,
            (y1 + y2) // 2 + 80,
            fill="green",
            outline="white",
            width=4,
            tags="selection_indicator"
        )

        self.canvas.create_text(
            (x1 + x2) // 2,
            (y1 + y2) // 2,
            text=f"✓ REGION SELECTED\n{width} x {height} pixels\n\nPress ENTER or click green CONFIRM button\n(bottom right corner)",
            fill="white",
            font=("Arial", 18, "bold"),
            tags="selection_indicator"
        )

        # Make confirm button flash/pulse to draw attention
        self.confirm_button.config(bg="#00FF00", font=("Arial", 18, "bold"))

        # Raise confirm button to top so it's definitely visible
        self.canvas.tag_raise(self.confirm_window)

    def on_confirm(self, event=None):
        """Handle confirmation (Enter key)."""
        if self.selected_region is None:
            messagebox.showwarning(
                "No Region Selected",
                "Please select a region before confirming"
            )
            return

        self._cleanup()

    def on_cancel(self, event=None):
        """Handle cancellation (Escape key)."""
        self.selected_region = None
        self._cleanup()

    def _cleanup(self):
        """Clean up and restore parent window."""
        # Clean up temp file
        if hasattr(self, 'temp_path') and os.path.exists(self.temp_path):
            try:
                os.unlink(self.temp_path)
            except:
                pass  # Ignore cleanup errors

        self.root.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.lift()

    def run(self) -> Optional[Tuple[int, int, int, int]]:
        """
        Run the region selector and return the selected region.

        Returns:
            Tuple of (x, y, width, height) or None if cancelled
        """
        self.root.mainloop()
        return self.selected_region


def select_region(screenshot: Image.Image, parent=None) -> Optional[Tuple[int, int, int, int]]:
    """
    Helper function to select a screen region.

    Args:
        screenshot: Full screen screenshot as PIL Image
        parent: Parent window (optional)

    Returns:
        Tuple of (x, y, width, height) or None if cancelled
    """
    selector = RegionSelector(screenshot, parent)
    return selector.run()
