"""
Ship type detection and pilot name extraction from OCR text.
Identifies high-value targets from Eve Online overview.
"""

from typing import List, Tuple, Optional
from fuzzywuzzy import fuzz


class ShipDetector:
    """Detects high-value ship types from OCR text."""

    # High-value ship types
    FREIGHTERS = [
        "Charon", "Obelisk", "Fenrir", "Providence"
    ]

    JUMP_FREIGHTERS = [
        "Rhea", "Nomad", "Ark", "Anshar"
    ]

    DEEP_SPACE_TRANSPORTS = [
        "Impel", "Bustard", "Mastodon", "Occator"
    ]

    BLOCKADE_RUNNERS = [
        "Crane", "Prorator", "Viator", "Prowler"
    ]

    T1_INDUSTRIALS = [
        # Caldari
        "Badger", "Tayra",
        # Amarr
        "Sigil", "Bestower",
        # Gallente
        "Nereus", "Kryos", "Epithal", "Miasmos", "Iteron Mark V",
        # Minmatar
        "Wreathe", "Hoarder", "Mammoth"
    ]

    ORE_HAULERS = [
        "Bowhead",  # Ship transporter
        "Primae",   # Planetary interaction hauler
        "Porpoise"  # Mining foreman ship
    ]

    UPWELL_SHIPS = [
        "Avalanche",
        "Squall",
        "Torrent"
    ]

    T1_BATTLECRUISERS = [
        # Combat Battlecruisers
        "Prophecy", "Harbinger",      # Amarr
        "Ferox", "Drake",              # Caldari
        "Brutix", "Myrmidon",          # Gallente
        "Cyclone", "Hurricane",        # Minmatar
        # Attack Battlecruisers (Tier 3)
        "Oracle",                      # Amarr
        "Naga",                        # Caldari
        "Talos",                       # Gallente
        "Tornado"                      # Minmatar
    ]

    T2_BATTLECRUISERS = [
        # Command Ships
        "Damnation", "Absolution",     # Amarr
        "Nighthawk", "Vulture",        # Caldari
        "Eos", "Astarte",              # Gallente
        "Claymore", "Sleipnir"         # Minmatar
    ]

    FACTION_BATTLECRUISERS = [
        # Navy Issue
        "Drake Navy Issue",
        "Brutix Navy Issue",
        "Hurricane Fleet Issue",
        "Harbinger Navy Issue",
        # Other
        "Gnosis"                       # Sisters of EVE
    ]

    T1_BATTLESHIPS = [
        # Amarr
        "Apocalypse", "Armageddon", "Abaddon",
        # Caldari
        "Scorpion", "Raven", "Rokh",
        # Gallente
        "Dominix", "Hyperion", "Megathron",
        # Minmatar
        "Typhoon", "Tempest", "Maelstrom"
    ]

    T2_BATTLESHIPS = [
        # Marauders
        "Paladin", "Golem", "Kronos", "Vargur",
        # Black Ops
        "Redeemer", "Widow", "Sin", "Panther"
    ]

    FACTION_BATTLESHIPS = [
        # Amarr Navy
        "Apocalypse Navy Issue", "Armageddon Navy Issue",
        # Caldari Navy
        "Scorpion Navy Issue", "Raven Navy Issue",
        # Gallente Navy
        "Dominix Navy Issue", "Megathron Navy Issue",
        # Minmatar Fleet
        "Typhoon Fleet Issue", "Tempest Fleet Issue",
        # Pirate Faction
        "Nightmare", "Rattlesnake", "Machariel", "Vindicator",
        "Bhaalgorn", "Barghest", "Nestor",
        # Triglavian
        "Leshak",
        # Other
        "Praxis"
    ]

    FACTION_CRUISERS = [
        # Caldari Navy
        "Caracal Navy Issue", "Osprey Navy Issue",
        # Amarr Navy
        "Omen Navy Issue", "Augoror Navy Issue",
        # Gallente Navy
        "Vexor Navy Issue", "Exequror Navy Issue",
        # Minmatar Fleet
        "Stabber Fleet Issue", "Scythe Fleet Issue",
        # Pirate Faction
        "Orthrus", "Gila", "Vigilant", "Cynabal", "Phantasm", "Ashimmu",
        # Other
        "Stratios"
    ]

    ORCAS = ["Orca"]

    T2_MINING = ["Skiff", "Mackinaw", "Hulk"]

    def __init__(self, fuzzy_threshold: int = 70):
        """
        Initialize the ship detector.

        Args:
            fuzzy_threshold: Minimum fuzzy match score (0-100)
        """
        self.fuzzy_threshold = fuzzy_threshold

        # Combine all high-value ships
        self.high_value_ships = (
            self.FREIGHTERS +
            self.JUMP_FREIGHTERS +
            self.DEEP_SPACE_TRANSPORTS +
            self.BLOCKADE_RUNNERS +
            self.T1_INDUSTRIALS +
            self.ORE_HAULERS +
            self.UPWELL_SHIPS +
            self.T1_BATTLECRUISERS +
            self.T2_BATTLECRUISERS +
            self.FACTION_BATTLECRUISERS +
            self.T1_BATTLESHIPS +
            self.T2_BATTLESHIPS +
            self.FACTION_BATTLESHIPS +
            self.FACTION_CRUISERS +
            self.ORCAS +
            self.T2_MINING
        )

    def fuzzy_match(self, text: str, ship_name: str) -> int:
        """
        Calculate fuzzy match score between text and ship name.
        Uses token_sort_ratio to avoid partial substring matches.

        Args:
            text: Text to match
            ship_name: Ship name to match against

        Returns:
            Match score (0-100)
        """
        # Use token_sort_ratio instead of partial_ratio
        # This prevents "Viator" from matching "Vindicator"
        # It requires more of the words to match
        return fuzz.token_sort_ratio(text.lower(), ship_name.lower())

    def find_ship_in_line(self, line: str) -> Optional[str]:
        """
        Find a high-value ship name in a line of text.

        Args:
            line: Text line to search

        Returns:
            Ship name if found, None otherwise
        """
        for ship_name in self.high_value_ships:
            score = self.fuzzy_match(line, ship_name)
            if score >= self.fuzzy_threshold:
                return ship_name

        return None

    def extract_pilot_name(self, line: str, ship_name: str) -> Optional[str]:
        """
        Extract pilot name from the same line as ship name.
        Assumes Eve overview format: "[distance] [icon] PilotName [ShipType]"

        Args:
            line: Text line containing ship and pilot
            ship_name: Ship name found in the line

        Returns:
            Pilot name if found, None otherwise
        """
        # Try to find ship name in line (case insensitive)
        line_lower = line.lower()
        ship_lower = ship_name.lower()

        ship_index = line_lower.find(ship_lower)
        if ship_index == -1:
            # Ship not found in line, return None
            return None

        # Extract text before ship name
        text_before_ship = line[:ship_index].strip()

        # Split by whitespace
        words = text_before_ship.split()

        if not words:
            return None

        # The pilot name is typically the last word/phrase before the ship
        # Filter out common non-name patterns (distances, icons, etc.)
        filtered_words = []
        for word in words:
            # Skip if it looks like a distance (contains 'km' or 'm')
            if 'km' in word.lower() or word.endswith('m'):
                continue
            # Skip if it's just numbers
            if word.replace(',', '').replace('.', '').isdigit():
                continue
            # Skip very short words (likely icons/symbols)
            if len(word) < 2:
                continue

            filtered_words.append(word)

        if not filtered_words:
            return None

        # Join the last few words as pilot name (in case of multi-word names)
        # Eve names are typically 1-3 words
        pilot_name = ' '.join(filtered_words[-3:])

        return pilot_name.strip()

    def detect_targets(self, lines: List[str]) -> List[Tuple[str, str]]:
        """
        Detect high-value targets from OCR text lines.

        Args:
            lines: List of text lines from OCR

        Returns:
            List of (pilot_name, ship_type) tuples
        """
        targets = []

        for line in lines:
            ship_name = self.find_ship_in_line(line)

            if ship_name:
                pilot_name = self.extract_pilot_name(line, ship_name)

                if pilot_name:
                    targets.append((pilot_name, ship_name))
                else:
                    # Log that we found a ship but couldn't extract pilot
                    print(f"Warning: Found ship '{ship_name}' but couldn't extract pilot name from: {line}")

        return targets

    def is_high_value_ship(self, ship_name: str) -> bool:
        """
        Check if a ship is considered high-value.

        Args:
            ship_name: Ship name to check

        Returns:
            True if high-value, False otherwise
        """
        return ship_name in self.high_value_ships

    def detect_targets_from_table(self, words: List[dict], column_ranges: dict = None) -> List[Tuple[str, str]]:
        """
        Detect high-value targets from positioned OCR data (Eve overview table).
        Matches pilot names with ship types by row and column position.

        Args:
            words: List of word dictionaries with 'text', 'left', 'top', etc.
            column_ranges: Optional dict with column pixel ranges. If None, uses defaults.
                          Format: {"distance": [min, max], "pilot": [min, max], ...}

        Returns:
            List of (pilot_name, ship_type) tuples
        """
        if not words:
            return []

        # Group words into rows based on Y position
        ROW_TOLERANCE = 15  # Words within 15 pixels vertically are same row
        rows = []
        current_row = []
        last_top = -999

        sorted_words = sorted(words, key=lambda w: (w['top'], w['left']))

        for word in sorted_words:
            if abs(word['top'] - last_top) > ROW_TOLERANCE:
                if current_row:
                    rows.append(current_row)
                current_row = [word]
                last_top = word['top']
            else:
                current_row.append(word)

        if current_row:
            rows.append(current_row)

        print(f"DEBUG: Grouped into {len(rows)} rows")

        # Process each row to find pilot name and ship type
        targets = []
        for row_idx, row in enumerate(rows):
            # Sort row by X position (left to right)
            row_sorted = sorted(row, key=lambda w: w['left'])

            # Define column ranges (after 3x upscaling)
            # Use provided column ranges or defaults
            if column_ranges is None:
                column_ranges = {
                    "distance": [0, 450],
                    "pilot": [450, 1200],
                    "ship": [1200, 1800],
                    "corp": [1800, 2400],
                    "velocity": [2400, 9999]
                }

            DISTANCE_COL = tuple(column_ranges["distance"])
            PILOT_COL = tuple(column_ranges["pilot"])
            SHIP_COL = tuple(column_ranges["ship"])
            CORP_COL = tuple(column_ranges["corp"])
            VELOCITY_COL = tuple(column_ranges["velocity"])

            # Extract words from each column
            pilot_words = []
            ship_words = []

            for word in row_sorted:
                x = word['left']

                # Pilot name column
                if PILOT_COL[0] < x < PILOT_COL[1]:
                    # Skip if it looks like distance (has 'km')
                    if 'km' in word['text'].lower():
                        continue
                    # Skip if it's just numbers
                    if word['text'].replace(',', '').replace('.', '').isdigit():
                        continue
                    # Skip very short words (icons)
                    if len(word['text']) < 2:
                        continue
                    pilot_words.append(word['text'])

                # Ship type column
                elif SHIP_COL[0] < x < SHIP_COL[1]:
                    ship_words.append(word['text'])

            # Find ship type in ship column ONLY
            ship_text = ' '.join(ship_words)
            ship_name = None
            best_score = 0
            best_candidate = None

            for candidate in self.high_value_ships:
                score = self.fuzzy_match(ship_text, candidate)
                if score > best_score:
                    best_score = score
                    best_candidate = candidate
                if score >= self.fuzzy_threshold:
                    ship_name = candidate
                    break

            if not ship_name:
                # Debug: show what we found and the best match
                if ship_text and best_score > 50:
                    print(f"DEBUG: Row {row_idx}: Ship text '{ship_text}' best match: {best_candidate} (score: {best_score}, threshold: {self.fuzzy_threshold})")
                continue

            # Found a high-value ship! Get the pilot name from pilot column
            if pilot_words:
                pilot_name = ' '.join(pilot_words)
                targets.append((pilot_name, ship_name))
                print(f"DEBUG: Row {row_idx}: Pilot='{pilot_name}' Ship={ship_name} (from '{ship_text}')")
            else:
                print(f"DEBUG: Row {row_idx}: Found {ship_name} but no pilot name in pilot column")

        return targets
