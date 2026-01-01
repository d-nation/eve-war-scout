"""
ESI API client for Eve Online data.
Handles character, corporation, and alliance lookups.
"""

import requests
import time
from typing import Optional, Dict
from .models import Pilot, Corporation, Alliance


class ESIClient:
    """Client for interacting with Eve ESI API."""

    BASE_URL = "https://esi.evetech.net/latest"
    USER_AGENT = "EveWarScout/1.0 (https://github.com/yourusername/eve-war-scout)"

    def __init__(self):
        """Initialize the ESI client."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.USER_AGENT
        })

        # Cache for API responses to avoid duplicate calls
        self.pilot_cache: Dict[str, Optional[Pilot]] = {}
        self.corp_cache: Dict[int, Optional[Corporation]] = {}
        self.alliance_cache: Dict[int, Optional[Alliance]] = {}

        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.01  # 10ms between requests (well under 150 req/s limit)

    def _rate_limit(self):
        """Ensure we don't exceed rate limits."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()

    def _get(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """
        Make a GET request to ESI API.

        Args:
            endpoint: API endpoint (without base URL)
            params: Query parameters

        Returns:
            JSON response or None on error
        """
        self._rate_limit()

        url = f"{self.BASE_URL}{endpoint}"

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"ESI API Error: {e}")
            return None

    def search_character(self, name: str) -> Optional[int]:
        """
        Search for a character by name and return character ID.

        Args:
            name: Character name to search

        Returns:
            Character ID or None if not found
        """
        # Check cache first
        if name in self.pilot_cache:
            pilot = self.pilot_cache[name]
            return pilot.character_id if pilot else None

        # ESI search endpoint
        endpoint = "/universe/ids/"

        # POST request with character name
        url = f"{self.BASE_URL}{endpoint}"

        try:
            self._rate_limit()
            response = self.session.post(
                url,
                json=[name],  # Send as array of names
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            # Check if we got character matches
            if "characters" in data and len(data["characters"]) > 0:
                # Return the first match
                return data["characters"][0]["id"]

            print(f"Character not found in ESI: {name}")
            return None

        except requests.exceptions.RequestException as e:
            print(f"ESI search error for {name}: {e}")
            return None

    def get_pilot(self, name: str) -> Optional[Pilot]:
        """
        Get pilot information by name.

        Args:
            name: Pilot/character name

        Returns:
            Pilot object or None if not found
        """
        # Check cache
        if name in self.pilot_cache:
            return self.pilot_cache[name]

        # Search for character ID
        character_id = self.search_character(name)

        if character_id is None:
            print(f"Pilot not found: {name}")
            self.pilot_cache[name] = None
            return None

        # Get character info
        endpoint = f"/characters/{character_id}/"
        data = self._get(endpoint)

        if not data:
            self.pilot_cache[name] = None
            return None

        pilot = Pilot(
            character_id=character_id,
            name=data.get("name", name),
            corporation_id=data["corporation_id"]
        )

        # Cache the result
        self.pilot_cache[name] = pilot

        return pilot

    def get_corporation(self, corporation_id: int) -> Optional[Corporation]:
        """
        Get corporation information by ID.

        Args:
            corporation_id: Corporation ID

        Returns:
            Corporation object or None if not found
        """
        # Check cache
        if corporation_id in self.corp_cache:
            return self.corp_cache[corporation_id]

        endpoint = f"/corporations/{corporation_id}/"
        data = self._get(endpoint)

        if not data:
            self.corp_cache[corporation_id] = None
            return None

        corp = Corporation(
            corporation_id=corporation_id,
            name=data["name"],
            ticker=data["ticker"],
            alliance_id=data.get("alliance_id"),
            member_count=data.get("member_count")
        )

        # Cache the result
        self.corp_cache[corporation_id] = corp

        return corp

    def get_alliance(self, alliance_id: int) -> Optional[Alliance]:
        """
        Get alliance information by ID.

        Args:
            alliance_id: Alliance ID

        Returns:
            Alliance object or None if not found
        """
        # Check cache
        if alliance_id in self.alliance_cache:
            return self.alliance_cache[alliance_id]

        endpoint = f"/alliances/{alliance_id}/"
        data = self._get(endpoint)

        if not data:
            self.alliance_cache[alliance_id] = None
            return None

        alliance = Alliance(
            alliance_id=alliance_id,
            name=data["name"],
            ticker=data["ticker"],
            member_count=data.get("corporations_count")  # Note: ESI returns corporations_count for alliances
        )

        # Cache the result
        self.alliance_cache[alliance_id] = alliance

        return alliance

    def get_full_pilot_info(self, pilot_name: str) -> Optional[tuple]:
        """
        Get complete pilot, corporation, and alliance information.

        Args:
            pilot_name: Pilot name to lookup

        Returns:
            Tuple of (Pilot, Corporation, Alliance or None) or None if pilot not found
        """
        # Get pilot
        pilot = self.get_pilot(pilot_name)
        if not pilot:
            return None

        # Get corporation
        corp = self.get_corporation(pilot.corporation_id)
        if not corp:
            return None

        # Get alliance if exists
        alliance = None
        if corp.alliance_id:
            alliance = self.get_alliance(corp.alliance_id)

        return (pilot, corp, alliance)

    def clear_cache(self):
        """Clear all cached data."""
        self.pilot_cache.clear()
        self.corp_cache.clear()
        self.alliance_cache.clear()
