"""Build index.html from src/app.html by inlining three.js r128 (so the app works offline).

Also fills in the version (from VERSION in sw.js) and the release time (now) shown in Help.

Usage (from the repo root):  bump VERSION in sw.js, then run  python tools/build.py
Build just before publishing, so the release time is right.
"""
from datetime import datetime, timezone
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "vendor" / "three-r128"
PARTS = {
    "/*__THREE__*/": V / "three.min.js",
    "/*__ORBIT__*/": V / "OrbitControls.js",
    "/*__STL__*/": V / "STLLoader.js",
}

html = (ROOT / "src" / "app.html").read_text(encoding="utf-8")
for tag, path in PARTS.items():
    js = path.read_text(encoding="utf-8")
    if "</script" in js:
        raise SystemExit(f"{path.name} contains </script>, cannot inline")
    if html.count(tag) != 1:
        raise SystemExit(f"placeholder {tag} must appear exactly once in src/app.html")
    html = html.replace(tag, "/* three.js r128 (MIT) */\n" + js)

# Version and release time for Help. Reading the version from sw.js keeps the two from drifting apart.
match = re.search(r"const VERSION = 'model-viewer-v([\w.]+)'", (ROOT / "sw.js").read_text(encoding="utf-8"))
if not match:
    raise SystemExit("VERSION was not found in sw.js")
released = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # stored in UTC, shown in the reader's time zone
for tag, value in {"__APP_VERSION__": match.group(1), "__RELEASED__": released}.items():
    if html.count(tag) != 1:
        raise SystemExit(f"placeholder {tag} must appear exactly once in src/app.html")
    html = html.replace(tag, value)

(ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
print(f"index.html built: version {match.group(1)}, released {released}, {len(html) // 1024} KB")
