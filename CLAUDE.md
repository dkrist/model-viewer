# Model Viewer: notes for Claude

David's drag-and-drop STL/3MF viewer. It is an installable web app hosted on GitHub Pages at https://dkrist.github.io/model-viewer/.

## Before changing anything

- Read `docs/BUILD_NOTES.md` (how it works, decisions, known issues) and `docs/ROADMAP.md` (what's next, including the Windows preview-pane add-in).
- David is an experienced C# developer and product manager, new to 3D printing. He prints on a Bambu Lab P1S with AMS and uses Bambu Studio 02.09.01.70 on Windows 11, with Edge as the browser.
- He likes concise, friendly replies, printable checklists with ☐ boxes, and a 3D preview before anything gets printed.

## How to work in this repo

- Edit `src/app.html`, never `index.html`. Build with `python tools/build.py`, which inlines three.js r128 from `vendor/three-r128/` so the app works offline.
- For any change that ships, bump `VERSION` in `sw.js` first, then build: the build puts that version and the release time in Help.
- Keep it one self-contained page with no build tooling beyond `tools/build.py`, no npm and no CDN at runtime.
- Test with real files: Bambu multi-part 3MF (two-colour lids), plain 3MF (many objects), binary STL. Check sizes against known values (see BUILD_NOTES).
- Commit on `main`; GitHub Pages deploys from `main` / root.
