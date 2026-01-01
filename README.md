# Eve War Scout

An automated intelligence gathering tool for Eve Online that monitors your overview for high-value war targets and generates detailed scouting reports.

## Features

- 🎯 **Automatic Target Detection** - Identifies high-value ships from your Eve Online overview
- 📊 **Intelligence Reports** - Generates ranked lists of corporations and alliances
- 🔍 **ESI API Integration** - Fetches pilot, corporation, and alliance data
- 💾 **Deduplication** - Only records each target once per 24 hours
- 📸 **Configurable Monitoring** - Adjustable screenshot interval and region selection
- ⚙️ **Extensible** - Customizable column detection for different UI setups

## Quick Start

### macOS

```bash
./setup_mac.sh    # Install dependencies (one-time)
./run.sh          # Launch the application
```

### Windows

1. Install Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki
2. Run setup:
   ```
   setup_windows.bat
   run.bat
   ```

### First-Time Setup

1. Enter the system name where you're monitoring (e.g., "Jita")
2. Click "Select Region" and drag to select your Eve Online overview
3. Click "Start Monitoring"

That's it! The application will now scan your overview every 30 seconds.

## Detected Ship Types

The tool automatically detects these high-value targets:

### Capital Ships
- **Freighters**: Charon, Obelisk, Fenrir, Providence
- **Jump Freighters**: Rhea, Nomad, Ark, Anshar

### Industrial Ships
- **Deep Space Transports**: Impel, Bustard, Mastodon, Occator
- **Blockade Runners**: Crane, Prorator, Viator, Prowler
- **T1 Industrials**: Badger, Tayra, Sigil, Bestower, Nereus, Kryos, Epithal, Miasmos, Iteron Mark V, Wreathe, Hoarder, Mammoth
- **ORE Ships**: Bowhead, Orca, Porpoise, Primae
- **Upwell Ships**: Avalanche, Squall, Torrent

### Combat Ships
- **T1 Battlecruisers**: Combat BCs (Prophecy, Harbinger, Ferox, Drake, Brutix, Myrmidon, Cyclone, Hurricane) and Attack BCs (Oracle, Naga, Talos, Tornado)
- **T2 Battlecruisers**: Command Ships (Damnation, Absolution, Nighthawk, Vulture, Eos, Astarte, Claymore, Sleipnir)
- **Faction Battlecruisers**: Navy Issue BCs (Drake Navy Issue, Brutix Navy Issue, Hurricane Fleet Issue, Harbinger Navy Issue), Gnosis
- **T1 Battleships**: All empire battleships (Apocalypse, Raven, Megathron, Typhoon, etc.)
- **T2 Battleships**: Marauders (Paladin, Golem, Kronos, Vargur) and Black Ops (Redeemer, Widow, Sin, Panther)
- **Faction Battleships**: Navy Issue battleships, pirate faction (Nightmare, Rattlesnake, Machariel, Vindicator, etc.), Leshak, Praxis
- **Faction Cruisers**: Navy Issue cruisers, pirate faction (Orthrus, Gila, Vigilant, Cynabal, etc.), Stratios

### Mining Ships
- **T2 Mining Barges**: Skiff, Mackinaw, Hulk

## Intelligence Reports

Click "Generate Report" to create a detailed intelligence report including:

- **Summary Statistics**: Total sightings, unique pilots, corporations, and alliances
- **Alliance Rankings**:
  - Sightings count and unique pilots spotted
  - Corps sighted vs total alliance size
  - Top systems where they operate
  - Ship types they fly
- **Corporation Rankings**:
  - Sightings count and unique pilots
  - Corporation size (total members)
  - Parent alliance information
  - Active systems and ship preferences

Reports are saved to `data/reports/intel_report_TIMESTAMP.txt` and automatically open after generation.

## Configuration

All settings are stored in `config.json`:

```json
{
  "region": {
    "x": 100,
    "y": 200,
    "width": 800,
    "height": 600,
    "monitor_index": 1
  },
  "last_system": "Jita",
  "screenshot_interval": 30,
  "output_file": "data/war_targets.csv",
  "column_ranges": {
    "distance": [0, 450],
    "pilot": [450, 1200],
    "ship": [1200, 1800],
    "corp": [1800, 2400],
    "velocity": [2400, 9999]
  }
}
```

### Column Calibration

Different screen resolutions and UI settings require different column positions. See **[COLUMN_CALIBRATION.md](COLUMN_CALIBRATION.md)** for instructions on calibrating column detection for your setup.

## Output Format

Data is saved to `data/war_targets.csv`:

| Column | Description |
|--------|-------------|
| timestamp | ISO 8601 timestamp of detection |
| system | Eve Online system name |
| pilot | Pilot/character name |
| corporation | Corporation name |
| corp_members | Number of members in the corporation |
| alliance | Alliance name (if applicable) |
| alliance_corps | Number of corporations in the alliance |
| ship_type | Ship type detected |
| war_eligible | true if not in NPC corp (war-eligible) |

**Deduplication**: The same pilot in the same ship in the same system is only recorded once per 24 hours.

## Advanced Installation

### Manual Installation

**Prerequisites:**
- Python 3.9 or higher
- Tesseract OCR (see **[INSTALL_TESSERACT.md](INSTALL_TESSERACT.md)**)

**Steps:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m src.main
```

### Building Standalone Executable

**macOS:**
```bash
./build_mac.sh
# Output: dist/EveWarScout
```

**Windows:**
```
build_windows.bat
REM Output: dist\EveWarScout.exe
```

**Note:** Tesseract OCR must still be installed on the system.

## ESI API Usage

This tool uses the Eve ESI API to fetch character, corporation, and alliance information.

**Important**: The tool only looks up pilot names discovered through legitimate gameplay (your overview). It does not perform systematic discovery or enumeration of characters.

The tool implements:
- Local caching to avoid duplicate API calls
- 24-hour deduplication to reduce API load
- Rate limiting (10ms between requests, well under ESI's 150 req/s limit)
- Error handling for API failures

## Troubleshooting

### Ships Not Being Detected

1. Check debug screenshots in `data/debug_screenshots/`:
   - `latest_capture.png` - The raw screenshot
   - `latest_capture_preprocessed.png` - The processed OCR image
2. Verify your column ranges are calibrated correctly (see COLUMN_CALIBRATION.md)
3. Ensure Eve UI text is readable (increase UI scale if needed)
4. Lower fuzzy matching threshold in ship_detector.py if needed

**Note**: Only the latest screenshots are kept to optimize storage. Previous captures are overwritten.

### OCR Not Working

- Ensure Tesseract is installed and in your PATH
- macOS users: Check that you're using Homebrew Python with Tk 8.6+
- Try adjusting the screenshot region to capture clearer text
- Check console output for OCR debug messages

### Region Selection Window Issues

- macOS users need Tk 8.6+ (use Homebrew Python, not system Python)
- Ensure you select the correct monitor if using multiple displays

### ESI API Errors

- Check your internet connection
- Verify ESI is online: https://esi.evetech.net
- Rate limiting: reduce screenshot frequency if needed

## Project Structure

```
eve-war-scout/
├── src/
│   ├── main.py                    # Entry point
│   ├── gui/
│   │   ├── main_window.py         # Main GUI
│   │   └── region_selector.py    # Region selection tool
│   ├── capture/
│   │   └── screenshot.py          # Screenshot capture
│   ├── ocr/
│   │   ├── parser.py              # OCR text extraction
│   │   └── ship_detector.py       # Ship type detection
│   ├── esi/
│   │   ├── client.py              # ESI API client
│   │   └── models.py              # Data models
│   ├── data/
│   │   ├── csv_writer.py          # CSV export with dedup
│   │   └── report_generator.py   # Intelligence report generator
│   └── config/
│       └── manager.py             # Config management
├── data/
│   ├── war_targets.csv            # Recorded targets
│   ├── reports/                   # Generated intelligence reports
│   └── debug_screenshots/         # Debug output for troubleshooting
├── config.json                    # Runtime configuration
├── requirements.txt               # Python dependencies
├── COLUMN_CALIBRATION.md          # Column detection setup guide
└── INSTALL_TESSERACT.md           # Tesseract installation guide
```

## License

This project is for educational and personal use only. Respect CCP's ESI API usage policies and Eve Online EULA.

## Disclaimer

This tool is not affiliated with or endorsed by CCP Games. Eve Online and all related marks are trademarks of CCP hf.

The tool only monitors your own game client's overview and performs public API lookups on pilots you've already discovered through normal gameplay. It does not provide any unfair advantage or violate CCP's policies.
