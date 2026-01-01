# Installing Tesseract OCR on macOS

You need Tesseract OCR for the Eve War Scout to read text from screenshots.

**Official Documentation:** https://tesseract-ocr.github.io/tessdoc/Installation.html

## Installation Methods

### Option 1: Homebrew (Recommended)
```bash
brew install tesseract
```

**Don't have Homebrew?** Install it first:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Option 2: MacPorts
```bash
sudo port install tesseract
```

**Note:** There are no official standalone .dmg or .pkg installers for macOS. You must use a package manager (Homebrew or MacPorts).

## After Installation

Verify Tesseract is installed:
```bash
tesseract --version
```

You should see something like:
```
tesseract 5.x.x
```

## Troubleshooting

### "command not found: tesseract"

The installation might not have added Tesseract to your PATH. Try:

1. Find where Tesseract was installed:
   ```bash
   find /usr/local /opt -name tesseract 2>/dev/null
   ```

2. Add it to your PATH in `~/.zprofile`:
   ```bash
   echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.zprofile
   source ~/.zprofile
   ```

3. Or if it's in `/opt/homebrew`:
   ```bash
   echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zprofile
   source ~/.zprofile
   ```

### Still Having Issues?

You can also set the Tesseract path directly in the Eve War Scout code. Edit `src/ocr/parser.py` and add this line at the top of the `OCRParser` class:

```python
pytesseract.pytesseract.tesseract_cmd = '/full/path/to/tesseract'
```

Replace `/full/path/to/tesseract` with the actual path you found.

## Do I Really Need This?

Yes! Tesseract is required for the OCR (Optical Character Recognition) that reads ship names and pilot names from your Eve Online overview screenshots. Without it, the app can't detect targets.
