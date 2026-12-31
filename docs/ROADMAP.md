# Model Viewer: roadmap

## Done (v1, Nov 2026)

- Offline, installable STL/3MF viewer with Bambu colours, views, show/hide, explode and a size readout
- GitHub Pages hosting and the Edge app install, with **Open with** for `.stl` / `.3mf`

## Done (v3, Dec 2026)

- Model color swatches, custom color, remembered color and reset
- Hover messages, and the hand pointer on everything clickable

## Done (v4, Dec 2026)

- Section view along X, Y or Z, with a position in mm, flip and filled cut faces

## Done (v5, Dec 2026)

- Install app button for Windows and Mac, with steps for Safari and Firefox

## Done (v6, Dec 2026)

- Help button with a short guide, and a printable PDF guide

## Done (v7, Dec 2026)

- Version, release date and time in Help
- Corrected install steps for Chrome, and for copies opened from disk

## Done (v8, Dec 2026)

- Fixed the side panel disappearing when a browser extension adds its own box to the page

## Done (v9, Dec 2026)

- Browser check in Help, with a message on the main screen only for problems
- One-time offer to open `.stl` and `.3mf` files with Model Viewer after installing

## Done (v10, Dec 2026)

- Copy details button in Help, for asking for help
- Phones and tablets say that installing happens on a computer, with a button to share the link
- Install steps show the browser version, when they were checked and Chrome's install icon
- Browser check confirms when a file has opened from Explorer or Finder

## Next: Windows Explorer preview-pane add-in (planned, not started)

**Goal:** select an `.stl` or `.3mf` in File Explorer and see a rotatable 3D preview in the preview pane (Alt+P), with Bambu filament colours. That's what Microsoft's 3D Viewer used to do before it was retired.

### Research (Nov 2026): nothing existing does this

| Project | What it does | Gap |
|---|---|---|
| [PowerToys File Explorer add-ons](https://learn.microsoft.com/windows/powertoys/file-explorer) | STL **thumbnails**. Preview pane handlers for SVG, Markdown, PDF, G-code and code (Monaco in WebView2) | No 3D preview pane, no 3MF |
| [F3D](https://github.com/f3d-app/f3d) | Fast desktop viewer; its Windows shell extension (`F3DShellExtension.dll`) gives thumbnails for many formats | Thumbnails only, not an interactive preview pane |
| [stl-thumb](https://github.com/unlimitedbacon/stl-thumb) | Rust/OpenGL STL thumbnail generator for Explorer | STL only, static |
| [space-thumbnails](https://github.com/EYHN/space-thumbnails) | Rust Explorer extension: 3D thumbnails (glTF, 3DS, …) | Static thumbnails, no 3MF colours |
| [3mfthumb](https://github.com/themanyone/3mfthumb) | Shows the thumbnail image embedded in a 3MF | Static image only |
| [QuickLook](https://github.com/QL-Win/QuickLook) | Spacebar preview window; built-in HelixViewer for OBJ/STL/FBX | Separate pop-up, not the preview pane; no 3MF |
| Microsoft 3D Viewer | Had a rotatable preview pane via "Microsoft 3MF Shell Thumbnail and Preview Handler" | Removed from the Store 1 Jul 2026; existing installs keep working |

Building blocks: Microsoft's [Building Preview Handlers](https://learn.microsoft.com/windows/win32/shell/building-preview-handlers) guide and its Recipe Preview Handler sample. PowerToys' C# `PreviewHandlerCommon` and its WebView2-based Monaco/Markdown previewers are the closest model to follow.

### Proposed design

- **C# class library** implementing `IPreviewHandler`, `IInitializeWithFile` (or `IInitializeWithStream`), `IObjectWithSite` and `IOleWindow`. Target .NET 8 with COM hosting (or .NET Framework 4.8 to keep it simple). x64.
- **UI:** a WebView2 control parented to the preview pane HWND. It loads this repo's viewer from a local copy (`index.html` shipped with the add-in), so the two can't drift apart.
- **Passing the file:** read the file bytes in C#, then post them to the page through `PostWebMessageAsJson`/`PostSharedBuffer`. Add a small `preview` mode to `src/app.html`: no side panel, a few view buttons, auto-fit. Navigating to a `file://` URL could work but is less reliable.
- **Registration:**
  - `HKCR\.stl\ShellEx\{8895b1c6-b41f-4c1c-a562-0d564250836f}` → handler CLSID, and the same for `.3mf`
  - add the handler to `HKLM\Software\Microsoft\Windows\CurrentVersion\PreviewHandlers`
  - set an AppID for the surrogate host (prevhost.exe)
  - ship an installer (WiX or Inno Setup) with an uninstaller
- **Optional:** a thumbnail provider (`IThumbnailProvider`) that renders a still image, or uses the PNG embedded in Bambu 3MFs (`Metadata/plate_1.png`).

### Risks and questions

- WebView2 inside prevhost.exe: it needs a writable user-data folder (for example `%LOCALAPPDATA%\ModelViewerPreview`) and care with focus and keyboard handling. PowerToys shows it's workable.
- Big files: Bambu projects can be tens of MB, so stream them and cap the triangle count for preview.
- Overriding existing handlers (Bambu Studio, PowerToys). Make the install opt-in for each extension.
- Code signing isn't needed for personal use; SmartScreen may warn on the installer.

### Effort

Medium: a few focused sessions. Best done as a Claude Code project in Visual Studio on David's Windows PC, because it needs local building, registering and testing in Explorer.

## Smaller ideas

- Measure tool: click two points to get the distance
- Section view extras: drag the cut on the model, angled cuts, measure on the cut face
- Show the plate thumbnail and print settings (layer height, filament) from Bambu 3MFs
- Multi-plate Bambu projects: plate picker
- Screenshot to PNG
