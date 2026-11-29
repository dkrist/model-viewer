"""Build index.html from src/app.html by inlining three.js r128 (so the app works offline).

Usage (from the repo root):  python tools/build.py
After building, bump VERSION in sw.js so installed copies pick up the change.
"""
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
(ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
print(f"index.html built: {len(html) // 1024} KB")
