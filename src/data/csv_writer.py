"""
CSV writer for war target data.
Handles writing target information to CSV file.
"""

import csv
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from ..esi.models import WarTarget


class CSVWriter:
    """Writes war target data to CSV file."""

    CSV_HEADERS = [
        "timestamp",
        "system",
        "pilot",
        "corporation",
        "corp_members",
        "alliance",
        "alliance_corps",
        "ship_type",
        "war_eligible"
    ]

    def __init__(self, filepath: str, dedupe_minutes: int = 1440):
        """
        Initialize the CSV writer.

        Args:
            filepath: Path to CSV file
            dedupe_minutes: Only write the same target once per this many minutes (default: 1440 = 24 hours)
        """
        self.filepath = filepath
        self.dedupe_minutes = dedupe_minutes

        # Track recently written targets: (pilot, system, ship_type) -> timestamp
        self.recent_targets: Dict[Tuple[str, str, str], datetime] = {}

        # Ensure directory exists
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        # Create file with headers if it doesn't exist
        if not os.path.exists(filepath):
            self._write_headers()
        else:
            # Load recent targets from existing CSV to avoid duplicates on restart
            self._load_recent_targets()

    def _write_headers(self):
        """Write CSV headers to file."""
        with open(self.filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(self.CSV_HEADERS)

    def _load_recent_targets(self):
        """Load recent targets from existing CSV to prevent duplicates on restart."""
        try:
            cutoff_time = datetime.now() - timedelta(minutes=self.dedupe_minutes)

            with open(self.filepath, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Parse timestamp
                    try:
                        timestamp = datetime.fromisoformat(row['timestamp'])

                        # Only load recent entries (within dedupe window)
                        if timestamp > cutoff_time:
                            key = (row['pilot'], row['system'], row['ship_type'])
                            self.recent_targets[key] = timestamp
                    except (ValueError, KeyError):
                        continue
        except FileNotFoundError:
            pass

    def _should_write_target(self, target: WarTarget) -> bool:
        """
        Check if target should be written based on deduplication rules.

        Args:
            target: WarTarget to check

        Returns:
            True if target should be written, False if it's a duplicate
        """
        key = (target.pilot.name, target.system, target.ship_type)

        # Check if we've seen this target recently
        if key in self.recent_targets:
            last_seen = self.recent_targets[key]
            time_since_last_seen = datetime.now() - last_seen

            # If seen within dedupe window, skip
            if time_since_last_seen < timedelta(minutes=self.dedupe_minutes):
                return False

        return True

    def write_target(self, target: WarTarget) -> bool:
        """
        Write a single war target to CSV.
        Only writes war-eligible targets (non-NPC corporations).
        Deduplicates based on (pilot, system, ship_type) within the dedupe window.

        Args:
            target: WarTarget object to write

        Returns:
            True if target was written, False if skipped (duplicate or not war-eligible)
        """
        # Skip non-war-eligible targets
        if not target.war_eligible:
            return False

        # Skip if duplicate
        if not self._should_write_target(target):
            return False

        # Get current timestamp
        now = datetime.now()
        timestamp = now.isoformat()

        # Get alliance info or empty strings
        alliance_name = target.alliance.name if target.alliance else ""
        alliance_corps = target.alliance.member_count if target.alliance and target.alliance.member_count else ""

        # Get corp member count or empty string
        corp_members = target.corporation.member_count if target.corporation.member_count else ""

        # Prepare row data
        row = [
            timestamp,
            target.system,
            target.pilot.name,
            target.corporation.name,
            corp_members,
            alliance_name,
            alliance_corps,
            target.ship_type,
            target.war_eligible
        ]

        # Append to CSV
        with open(self.filepath, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)

        # Update recent targets cache
        key = (target.pilot.name, target.system, target.ship_type)
        self.recent_targets[key] = now

        return True

    def write_targets(self, targets: list):
        """
        Write multiple war targets to CSV.

        Args:
            targets: List of WarTarget objects
        """
        for target in targets:
            self.write_target(target)
