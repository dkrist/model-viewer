"""Build guide.pdf, the printable user guide, from docs/guide/guide.html.

Usage (from the repo root):  python tools/build_guide.py
Uses the Edge or Chrome already on this computer to make the PDF, so there is nothing to install.
After building, bump VERSION in sw.js so installed copies pick up the new guide.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "guide" / "guide.html"
OUTPUT = ROOT / "guide.pdf"

# Usual places for Edge and Chrome on Windows and Mac, then the command names used on Linux.
PLACES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
COMMANDS = ["microsoft-edge", "google-chrome", "chromium", "chrome"]


def find_browser():
    """Return the browser to use. Set the BROWSER_PATH environment variable to choose one yourself."""
    choices = [os.environ.get("BROWSER_PATH")] + PLACES + [shutil.which(c) for c in COMMANDS]
    for choice in choices:
        if choice and Path(choice).exists():
            return choice
    sys.exit("Edge or Chrome was not found. Set BROWSER_PATH to the browser's full path.")


# Remove the old PDF first, so a failed build can't be mistaken for a new one.
OUTPUT.unlink(missing_ok=True)
# A temporary profile lets this run while the browser is already open.
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
    subprocess.run([
        find_browser(), "--headless", "--disable-gpu", f"--user-data-dir={profile}",
        "--no-pdf-header-footer",  # the page design has its own running heads and page numbers
        f"--print-to-pdf={OUTPUT}", SOURCE.as_uri(),
    ], check=True, timeout=120)
if not OUTPUT.exists():
    sys.exit("The browser ran but did not write guide.pdf.")
print(f"guide.pdf built: {OUTPUT.stat().st_size // 1024} KB")
