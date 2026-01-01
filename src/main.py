"""
Eve War Scout - Main Entry Point
Automated war target identification for Eve Online.
"""

import sys
from .gui.main_window import MainWindow


def main():
    """Main entry point for the application."""
    try:
        print("Starting Eve War Scout...")
        print("Initializing application...")
        app = MainWindow()
        print("Application initialized, starting GUI...")
        app.run()
        print("GUI closed, cleaning up...")
        app.cleanup()
    except KeyboardInterrupt:
        print("\nApplication terminated by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
