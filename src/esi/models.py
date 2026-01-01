"""
Data models for ESI API responses.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Pilot:
    """Pilot/Character information."""
    character_id: int
    name: str
    corporation_id: int


@dataclass
class Corporation:
    """Corporation information."""
    corporation_id: int
    name: str
    ticker: str
    alliance_id: Optional[int] = None
    member_count: Optional[int] = None


@dataclass
class Alliance:
    """Alliance information."""
    alliance_id: int
    name: str
    ticker: str
    member_count: Optional[int] = None


@dataclass
class WarTarget:
    """Complete war target information."""
    pilot: Pilot
    corporation: Corporation
    alliance: Optional[Alliance]
    ship_type: str
    system: str
    war_eligible: bool

    def __post_init__(self):
        """Calculate war eligibility after initialization."""
        # NPC corporations have IDs less than 2000000
        # Player corporations have IDs >= 2000000
        self.war_eligible = self.corporation.corporation_id >= 2000000
