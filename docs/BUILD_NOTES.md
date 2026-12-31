# Model Viewer: build notes

Built 28 Nov 2026 with Claude, as a spin-off of David's 3D Printing project (sliding-lid boxes, removable cup system, Cup Maker).

## What it is

A single-page 3D viewer for `.stl` and `.3mf` files that:

- runs fully offline (three.js r128 is inlined into `index.html`)
- never uploads files: everything is read in the browser
- installs as a desktop app from Edge or Chrome, and registers for **Open with** on `.stl` / `.3mf`

Live: https://dkrist.github.io/model-viewer/ · Repo: https://github.com/dkrist/model-viewer

## Files

| Path | Purpose |
|---|---|
| `src/app.html` | Source of the page (HTML, CSS, JS). Has three placeholders where the libraries are inlined |
| `vendor/three-r128/` | three.js r128 (`three.min.js`, `OrbitControls.js`, `STLLoader.js`, MIT licence) |
| `tools/build.py` | Inlines the vendor files into `src/app.html` → `index.html` |
| `index.html` | Built output that GitHub Pages serves. Don't edit by hand |
| `manifest.webmanifest` | App name, icons, `file_handlers` for `.stl` / `.3mf` (`launch_type: single-client`) |
| `sw.js` | Offline cache, network-first. Bump `VERSION` on every release |
| `icons/` | 192 and 512 px app icons |

## How the code works (src/app.html)

- **Rendering:** three.js WebGLRenderer, PerspectiveCamera (Z up), OrbitControls with damping, hemisphere light plus two directional lights, double-sided `MeshStandardMaterial`.
- **Zip reader:** our own reader. It parses the zip central directory and inflates entries with the browser's `DecompressionStream('deflate-raw')`, so no JSZip/fflate is needed. No Zip64 support (files over 4 GB).
- **3MF loader:**
  1. Finds the root model through `_rels/.rels`, then walks build `item`s → `object`s → `component`s.
  2. Follows `p:path` into `3D/Objects/*.model`, the Bambu production extension.
  3. Composes 3MF transforms. 3MF uses a row-vector 4×3 layout, converted to a column-major `Matrix4`.
  4. Colours come from Bambu `Metadata/model_settings.config`, where object and part `extruder` values index into `filament_colour` in `Metadata/project_settings.config`. Bambu part ids equal the component object ids.
  5. If there's no extruder data, it falls back to `basematerials` `displaycolor`, then to one colour per file.
  6. Skips items with `printable="0"`.
- **STL:** the three.js `STLLoader` handles both ASCII and binary.
- **Layout:**
  - Separate files are placed side by side along X with a 10 mm gap (toggle).
  - Explode moves each part away from the file's centre.
  - The 256 mm bed grid follows the models: it's centred under them at their lowest Z.
- **Model color:** `setModelColor` recolors every part and saves the color in `localStorage` (`model-viewer-color`).
  - `.stl` files open in the saved color; `.3mf` files keep their own until a model color is picked.
  - Recoloring one part from the parts list isn't saved.
  - Reset restores each part's `original` color and forgets the saved one.
- **Section view:** `updateSection` gives each part its own clipping plane and applies all the settings.
  - The position is measured on the assembled model, then each plane moves with its part, so Explode doesn't change the cut.
  - Files placed side by side are each measured from their own low side, so every file is cut. With side by side off, all files share one position.
  - Cut faces are filled with a stencil count (back faces minus front faces) for each part. Models with holes in the surface can show gaps or stray fill.
  - The plane sits 0.002 mm inside the kept half, so flat faces exactly at the cut position don't flicker.
  - The fill sheets live in the `cuts` group, not `world`, so they don't affect `bounds()`.
  - The size readout always covers the whole model.
- **Size readout:** world-space bounding box of visible parts, triangle count, signed-volume sum, and weight at 1.24 g/cm³ for solid PLA.
- **Open with:** `launchQueue.setConsumer` takes file handles from the OS.
- **Install button:** saves the browser's `beforeinstallprompt` event and calls `prompt()` on click. Each event works once.
  - Safari and Firefox never send that event, so `installHelp` shows steps for the browser instead. The same steps appear in Edge and Chrome if the event hasn't arrived, for example when the app is already installed.
  - Hidden when running as the installed app (`display-mode: standalone`) and on phones that don't offer an install.
  - The real install window needs https or localhost, so it can't be tested from a local file.
- **Help:** a `<dialog id="help">` with a short guide. Update its text, and the PDF, whenever a feature changes.
  - Opens from the Help button or the `?` key. Opening a file closes it.
- **Printable guide:** `guide.pdf` (US Letter), built from `docs/guide/guide.html` by `tools/build_guide.py`.
  - The running heads and page numbers are CSS `@page` margin boxes, which need Edge or Chrome 131 or later.
  - The page numbers in the contents list are typed in by hand, because the browser can't fill them in. Check them after each build.
  - The pictures show a made-up sample box, not a real project.
- **Version info:** the end of Help shows the version, release time and how the copy is running. `tools/build.py` fills in the first two.
- **Local copies can't be installed.** Browsers only install from a website, so on `file:` the button links to the live site.
- **Browser check:** `browserChecks` lists 3D graphics, .3mf support, live or saved copy, install and opening from Explorer or Finder. Help shows all of it; the main screen shows only problems. Extensions, blocked installs and the default app can't be detected from a web page.
- **Copy details:** puts the version, browser and check results on the clipboard. File names are never included. If copying is blocked, the text appears selected.
- **Install steps:** update `STEPS_CHECKED` whenever the steps are compared with the browsers again.
- **Opening from Explorer or Finder:** the first file that arrives through `launchQueue` is remembered (`localStorage` `model-viewer-opened-from-files`), so the browser check can say it works.
- **Default app offer:** shown once (`localStorage` `model-viewer-default-offer`), after installing or on the installed app's first run. The button is a plain `ms-settings:defaultapps` link; Windows makes the user confirm the change.
- **Service worker:** registered only on https and not inside claude.ai.

## Decisions and lessons

- **Single self-contained file.** CDN loading failed inside the claude.ai artifact sandbox, and offline use matters for an installed app.
- **Own zip reader.** It avoids another library and `DecompressionStream` is in every current browser.
- **Bed z-fighting fix (flicker in Bottom view).** The grid lines sat at the model's bottom face (Z=0). Fixes:
  - grid lines moved to Z −0.15 and the bed plate to Z −0.3
  - the bed is hidden automatically whenever the camera is below it
- **`bounds()` must call `world.updateMatrixWorld(true)`.** Otherwise Fit and the size readout use stale positions right after layout.
- **Edge install.** File handling only registers if the install completes and you click **Allow** on the app prompt. David's first attempt didn't finish; the second worked (seen in `edge://apps`).
- **Explorer preview pane.** An installed web app can't be a Windows preview handler. That needs a native COM add-in: see ROADMAP.

- **Browser extensions add boxes to the page.** With the layout on `body`, one squeezed the view and the 3D picture covered the side panel (seen in David's Chrome). Keep the layout inside `#app`, never on `body`.

## Test files and known-good values

| File | Expect |
|---|---|
| Cup Maker lid 200 × 90 with title (Bambu, 2 parts) | 96.80 × 206.80 × 7.70 mm, grey body plus blue inlay, about 55.7 g |
| CupSystem_FullSet_42Cups.3mf (42 objects via components) | 236.28 × 246.67 × 14.70 mm, about 193.7 g |
| cup_3x1.stl | 22.87 × 83.48 × 14.70 mm |
| Mixed: STL, Bambu base and plain plate 3MF | 3 files side by side, no errors |

## Release steps

1. Edit `src/app.html`.
2. Bump `VERSION` in `sw.js`.
3. Run `python tools/build.py`. It puts that version and the current time in Help, so do this last, just before publishing.
   If the guide changed, also run `python tools/build_guide.py`.
4. Test locally: open `index.html` in a browser and load the test files.
5. Commit and push to `main`. Pages redeploys in about a minute, and installed apps update next time they open online.
