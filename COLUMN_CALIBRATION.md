# Column Calibration Guide

Eve War Scout needs to know where each column appears in your Eve Online overview to accurately extract pilot names and ship types. Different screen resolutions, UI scaling settings, and overview layouts require different column positions.

## Why Calibrate?

The default column ranges are configured for a specific setup and may not work correctly with:
- Different screen resolutions
- Different Eve UI scaling settings
- Different overview column widths
- Custom overview layouts

## How Column Detection Works

When Eve War Scout processes a screenshot:
1. The image is upscaled 3x for better OCR accuracy
2. Text is extracted with position information (X, Y coordinates)
3. Words are grouped into rows based on Y position
4. Each row is divided into columns based on X position ranges
5. Ship types are matched from the "ship" column
6. Pilot names are extracted from the "pilot" column

## Finding Your Column Ranges

### Step 1: Capture a Test Screenshot

1. Set up your Eve Overview as you normally use it
2. Make sure some ships are visible in the overview
3. Run monitoring for one cycle to capture a screenshot
4. Check `data/debug_screenshots/` - you'll find:
   - `latest_capture.png` - The raw screenshot
   - `latest_capture_preprocessed.png` - The processed image used for OCR

**Note**: Only the latest screenshot is kept to save storage space. The files are overwritten on each monitoring cycle.

### Step 2: Analyze the Preprocessed Image

Open `data/debug_screenshots/latest_capture_preprocessed.png`. This shows the image after 3x upscaling and preprocessing - the same image the OCR processes.

### Step 3: Measure Column Positions

You need to find the X-coordinate ranges for each column. Use an image editor or viewer that shows pixel coordinates:

1. **Distance Column**: Typically the leftmost column
   - Measure the X position where distance values start
   - Measure where distance values end
   - Example: `[0, 450]`

2. **Pilot Name Column**: Next to distance
   - Measure X position where pilot names start
   - Measure where pilot names end
   - Example: `[450, 1200]`

3. **Ship Type Column**: Where ship names appear
   - Measure X position where ship types start
   - Measure where ship types end
   - Example: `[1200, 1800]`

4. **Corporation Column**: Next to ship type
   - Measure X position where corp names start
   - Measure where corp names end
   - Example: `[1800, 2400]`

5. **Velocity Column**: Rightmost column
   - Measure X position where velocity starts
   - Set end to a large value (e.g., 9999)
   - Example: `[2400, 9999]`

### Step 4: Update Configuration

Edit your `config.json` file and add/update the `column_ranges` section:

```json
{
  "column_ranges": {
    "distance": [0, 450],
    "pilot": [450, 1200],
    "ship": [1200, 1800],
    "corp": [1800, 2400],
    "velocity": [2400, 9999]
  }
}
```

Replace the values with your measured ranges.

### Step 5: Test

Run monitoring again and check if ships are being detected correctly. Look at the debug output to see if:
- Ship types are being found correctly
- Pilot names don't include ship types
- No false matches

## Troubleshooting

### Ships Not Being Detected

If ships aren't being detected:
1. Check the debug output for lines like: `DEBUG: Row X: Ship text 'Charon' best match: Charon (score: 68)`
2. If the ship text looks wrong, your "ship" column range may be incorrect
3. Adjust the ship column range and try again

### Ship Names Appearing in Pilot Names

If you see ship names at the end of pilot names:
1. Your "pilot" and "ship" column ranges may be overlapping
2. Reduce the end value of the "pilot" range
3. Increase the start value of the "ship" range

### Words Missing or Incorrect

If OCR is missing words:
1. Check the preprocessed image - is the text readable?
2. The fuzzy matching threshold may be too high (default: 70)
3. Your overview UI scale may be very small - try increasing it in Eve

## Advanced: Automatic Calibration (Future Feature)

A future version may include an automatic calibration tool that:
- Analyzes overview screenshots
- Detects column boundaries automatically
- Tests the configuration with sample data
- Guides you through the setup process

For now, manual calibration is required.

## Getting Help

If you're having trouble calibrating:
1. Share `data/debug_screenshots/latest_capture_preprocessed.png`
2. Share your current `config.json` column_ranges
3. Describe what's being detected incorrectly
4. Post an issue on the GitHub repository

**Tip**: The debug screenshots are overwritten each monitoring cycle, so save a copy if you need to reference them later for troubleshooting.
