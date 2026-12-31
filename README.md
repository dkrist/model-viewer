# Model Viewer — STL & 3MF

A small 3D viewer for 3D-printing files. Drop in `.stl` or `.3mf` files (including Bambu Studio projects with several parts and colours) and rotate, zoom, hide parts and check sizes.

- Works offline: everything, including the 3D library, is inside `index.html`.
- Files never leave your computer. Nothing is uploaded.
- Installable on Windows and Mac with the **Install app** button. Installed from Edge or Chrome, it also shows up under **Open with** for `.stl` and `.3mf` files.

## Features

- Open files with drag-and-drop or **Open files…** (several at once)
- Bambu 3MF: multi-part objects, filament colours from the project, part names
- Plain 3MF (Cup Maker plates, other slicers) and binary or ASCII STL
- Views: Iso, Top, Front, Right, Bottom, Fit (**F** key)
- Model color: filament swatches, a custom color, and reset to the original colors. The last color is remembered in the browser for the next `.stl`; `.3mf` files open in their own colors
- Section view: cut the model open along X, Y or Z at an exact position in mm, with the cut faces filled in. The cut stays with each part when exploded
- Show/hide and recolour each part, wireframe (**W** key), explode slider
- Help button (**?** key): a short guide inside the app, with a link to the full [printable guide](guide.pdf)
- Size readout: width × depth × height, triangle count, volume and solid-PLA weight
- Separate files placed side by side; 256 mm print bed for scale

## Put it on GitHub Pages (free hosting)

1. In **GitHub Desktop**: *File → Add local repository…* and choose this `model-viewer` folder. When it says it isn't a repository yet, choose **create a repository** here, then **Publish repository**. Untick **Keep this code private**: free GitHub Pages needs a public repo.
2. On github.com open the repo → **Settings → Pages** → *Source: Deploy from a branch* → Branch **main**, folder **/ (root)** → **Save**.
3. After a minute the viewer is live at `https://dkrist.github.io/model-viewer/`.

## Install it on Windows or Mac

1. Open the GitHub Pages address in your browser.
2. Click **Install app** in the side panel, then confirm.
3. It now has its own window and icon, and works without internet.

| Browser | What **Install app** does | Opens files from Explorer / Finder |
|---|---|---|
| Edge or Chrome, Windows or Mac | Opens the browser's install window | Yes |
| Safari on Mac (macOS Sonoma 14 or later) | Shows the steps: **File → Add to Dock** | No, open files from inside the app |
| Firefox | Says which browser to use instead | No |

### Open STL / 3MF files from Explorer or Finder

Right-click a `.stl` or `.3mf` → **Open with → Choose another app** → **Model Viewer**. The first time, the app asks permission to open the file; allow it. Bambu Studio stays your default for double-clicking unless you change it. On a Mac, right-click the file in Finder → **Open With → Model Viewer**.

## Updating

Edit `src/app.html`, raise `VERSION` in `sw.js` (for example to `model-viewer-v8`), run `python tools/build.py`, then commit and push. **Help** shows the version and release time. Installed copies update the next time they open while online.

## Editing

Edit `src/app.html`, then run `python tools/build.py` to rebuild `index.html` (it inlines three.js from `vendor/three-r128/`). See [docs/BUILD_NOTES.md](docs/BUILD_NOTES.md) for how it works and [docs/ROADMAP.md](docs/ROADMAP.md) for what's next.

To change the printable guide, edit `docs/guide/guide.html`, then run `python tools/build_guide.py` (it uses the Edge or Chrome on your computer).

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole viewer, built from `src/app.html` (three.js r128 is included in the file) |
| `guide.pdf` | Printable user guide, built from `docs/guide/` |
| `src/`, `vendor/`, `tools/` | Source, three.js r128 and the build script |
| `docs/` | Build notes, roadmap and project brief |
| `manifest.webmanifest` | App name, icons, and the `.stl` / `.3mf` file handlers |
| `sw.js` | Offline cache |
| `icons/` | App icons |

Built by Claude for David Krist. Uses [three.js](https://threejs.org) (MIT licence).
