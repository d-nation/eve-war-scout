"""
Report generator for war target data.
Analyzes CSV data and generates intelligence reports.
"""

import csv
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Tuple


class ReportGenerator:
    """Generates intelligence reports from war target CSV data."""

    def __init__(self, csv_filepath: str):
        """
        Initialize the report generator.

        Args:
            csv_filepath: Path to the war targets CSV file
        """
        self.csv_filepath = csv_filepath

    def read_targets(self) -> List[Dict]:
        """
        Read all targets from CSV file.

        Returns:
            List of target dictionaries
        """
        targets = []
        try:
            with open(self.csv_filepath, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    targets.append(row)
        except FileNotFoundError:
            return []

        return targets

    def analyze_targets(self) -> Tuple[Dict, Dict]:
        """
        Analyze targets to build corporation and alliance intelligence.

        Returns:
            Tuple of (corp_data, alliance_data) where each is a dict with:
            - 'count': number of sightings
            - 'pilots': set of pilot names
            - 'ships': dict of ship_type -> count
            - 'systems': dict of system -> count
        """
        targets = self.read_targets()

        corp_data = defaultdict(lambda: {
            'count': 0,
            'pilots': set(),
            'ships': defaultdict(int),
            'systems': defaultdict(int),
            'alliance': None,
            'member_count': None
        })

        alliance_data = defaultdict(lambda: {
            'count': 0,
            'pilots': set(),
            'ships': defaultdict(int),
            'systems': defaultdict(int),
            'corporations': set(),
            'member_count': None
        })

        for target in targets:
            corp_name = target['corporation']
            alliance_name = target['alliance']
            pilot_name = target['pilot']
            ship_type = target['ship_type']
            system = target['system']
            corp_members = target.get('corp_members', '')
            alliance_corps = target.get('alliance_corps', '')

            # Update corporation data
            corp_data[corp_name]['count'] += 1
            corp_data[corp_name]['pilots'].add(pilot_name)
            corp_data[corp_name]['ships'][ship_type] += 1
            corp_data[corp_name]['systems'][system] += 1
            if alliance_name:
                corp_data[corp_name]['alliance'] = alliance_name
            if corp_members:
                corp_data[corp_name]['member_count'] = corp_members

            # Update alliance data if present
            if alliance_name:
                alliance_data[alliance_name]['count'] += 1
                alliance_data[alliance_name]['pilots'].add(pilot_name)
                alliance_data[alliance_name]['ships'][ship_type] += 1
                alliance_data[alliance_name]['systems'][system] += 1
                alliance_data[alliance_name]['corporations'].add(corp_name)
                if alliance_corps:
                    alliance_data[alliance_name]['member_count'] = alliance_corps

        return dict(corp_data), dict(alliance_data)

    def generate_report(self, output_filepath: str) -> None:
        """
        Generate a formatted intelligence report.

        Args:
            output_filepath: Path to save the report file
        """
        corp_data, alliance_data = self.analyze_targets()

        with open(output_filepath, 'w') as f:
            # Header
            f.write("=" * 80 + "\n")
            f.write("EVE WAR SCOUT - INTELLIGENCE REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

            # Summary statistics
            total_sightings = sum(data['count'] for data in corp_data.values())
            unique_pilots = set()
            for data in corp_data.values():
                unique_pilots.update(data['pilots'])

            f.write("SUMMARY\n")
            f.write("-" * 80 + "\n")
            f.write(f"Total Sightings:      {total_sightings}\n")
            f.write(f"Unique Pilots:        {len(unique_pilots)}\n")
            f.write(f"Corporations:         {len(corp_data)}\n")
            f.write(f"Alliances:            {len(alliance_data)}\n")
            f.write("\n\n")

            # Alliance rankings
            if alliance_data:
                f.write("ALLIANCE RANKINGS (by sightings)\n")
                f.write("=" * 80 + "\n\n")

                # Sort by count descending
                sorted_alliances = sorted(
                    alliance_data.items(),
                    key=lambda x: x[1]['count'],
                    reverse=True
                )

                for rank, (alliance_name, data) in enumerate(sorted_alliances, 1):
                    f.write(f"{rank}. [ALLIANCE] {alliance_name}\n")
                    f.write(f"   Sightings:      {data['count']}\n")
                    f.write(f"   Unique Pilots:  {len(data['pilots'])}\n")
                    f.write(f"   Corps Sighted:  {len(data['corporations'])}\n")
                    if data['member_count']:
                        f.write(f"   Alliance Size:  {data['member_count']} total corporations\n")

                    # Top systems
                    top_systems = sorted(
                        data['systems'].items(),
                        key=lambda x: x[1],
                        reverse=True
                    )[:3]
                    f.write(f"   Top Systems:    {', '.join(f'{s} ({c})' for s, c in top_systems)}\n")

                    # Ship types
                    ship_list = sorted(
                        data['ships'].items(),
                        key=lambda x: x[1],
                        reverse=True
                    )
                    f.write(f"   Ships Seen:     {', '.join(f'{s} ({c})' for s, c in ship_list)}\n")
                    f.write("\n")

                f.write("\n")

            # Corporation rankings
            f.write("CORPORATION RANKINGS (by sightings)\n")
            f.write("=" * 80 + "\n\n")

            # Sort by count descending
            sorted_corps = sorted(
                corp_data.items(),
                key=lambda x: x[1]['count'],
                reverse=True
            )

            for rank, (corp_name, data) in enumerate(sorted_corps, 1):
                f.write(f"{rank}. [CORP] {corp_name}\n")
                if data['alliance']:
                    f.write(f"   Alliance:       {data['alliance']}\n")
                f.write(f"   Sightings:      {data['count']}\n")
                f.write(f"   Unique Pilots:  {len(data['pilots'])}\n")
                if data['member_count']:
                    f.write(f"   Corp Size:      {data['member_count']} total members\n")

                # Top systems
                top_systems = sorted(
                    data['systems'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
                f.write(f"   Top Systems:    {', '.join(f'{s} ({c})' for s, c in top_systems)}\n")

                # Ship types
                ship_list = sorted(
                    data['ships'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                f.write(f"   Ships Seen:     {', '.join(f'{s} ({c})' for s, c in ship_list)}\n")
                f.write("\n")

            # Footer
            f.write("\n" + "=" * 80 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 80 + "\n")
