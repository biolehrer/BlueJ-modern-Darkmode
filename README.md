<p align="center"><img src="screenshots/icon.png" width="128" alt="Dark BlueJ app icon"></p>

# BlueJ Modern Dark Mode

**A complete dark theme for BlueJ 6 on macOS and Windows.** It themes the whole interface, not just the editor: class diagram, terminal, object inspector, debugger, test results, dialogs and the app icon. Dark surfaces in GitHub and VS Code colors, subtle glass on the tool bars, class cards colored by kind, and smooth hover animations.

![BlueJ 6](https://img.shields.io/badge/BlueJ-6-2f81f7) ![macOS | Windows](https://img.shields.io/badge/platform-macOS%20%7C%20Windows-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

🇩🇪 **[Deutsche Anleitung → README.de.md](README.de.md)**

![BlueJ Modern Dark Mode in action: hover animations on class cards, buttons and objects](screenshots/demo.gif)

## Why this theme

- **The whole UI, not just the editor.** Main window, class diagram, object bench, terminal, inspector, debugger, tests, dialogs, menus, tooltips and the app icon are all dark.
- **Made for BlueJ 6** (JavaFX 23). Many BlueJ dark themes were made for BlueJ 4 or 5.
- **macOS and Windows**, each with a one-step installer.
- **Safe to undo.** The theme extends BlueJ's stylesheets instead of replacing them and backs up everything it changes. The uninstall script restores it all.
- **Editor-only mode** if you don't want your BlueJ installation touched at all.

## What changes

- **Main window:** class diagram, object bench and codepad sit on slightly translucent frosted cards over a softly glowing background. The tool column is a glass bar.
- **Class cards:** an accent color per class kind (class, abstract, interface, enum, unit test), crisp borders, toned-down hatching for "not compiled".
- **Editor:** GitHub Dark syntax colors, dark scope blocks, a glass toolbar with the buttons, folder-style tabs.
- **Everything else:** terminal, object inspector, test results, debugger, dialogs, menus and tooltips.
- **Motion:** buttons lift on hover, class cards grow slightly, scrollbars fade in.
- **App icon:** the BlueJ bird on a dark tile, with a white outline in the style of the Notion icon.

## Screenshots

<p align="center">
  <img src="screenshots/main-window.png" alt="Main window with the class diagram, colored class cards and the glass tool column"><br>
  <sub><b>Main window:</b> class cards colored by kind, glass tool column, object bench and codepad</sub>
</p>

<p align="center">
  <img src="screenshots/editor.png" alt="Editor with the glass toolbar, folder-style tabs and GitHub Dark syntax colors"><br>
  <sub><b>Editor:</b> GitHub Dark syntax colors, scope blocks, glass toolbar and folder-style tabs</sub>
</p>

## Installation

Both systems use the same ZIP file. Download `bluej-modern-darkmode-v….zip` from [**Releases**](https://github.com/biolehrer/BlueJ-modern-Darkmode/releases/latest) and unzip it.
(Or just copy the link and past it into your AI agent so he'll install it for u :D)

### macOS

1. Quit BlueJ (Cmd+Q).
2. Open Terminal, type `cd ` (with a space), drag the unzipped folder into the Terminal window and press Enter. Then run:

   ```bash
   bash install.sh
   ```

3. Start BlueJ.

| Command | Effect |
|---|---|
| `bash install.sh` | full theme |
| `bash install.sh --editor-only` | only the editor turns dark, BlueJ.app stays untouched |
| `bash install.sh --kompilieren` | German UI only: also renames "Übersetzen" to "Kompilieren" |
| `bash install.sh --resign` | same as `bash install.sh`, then re-signs BlueJ.app locally (only if macOS says the app is damaged) |
| `BLUEJ_APP="/path/to/BlueJ.app" bash install.sh` | if BlueJ is not in `/Applications` |

#### Possible messages (macOS)

| Message | Fix |
|---|---|
| "macOS does not allow Terminal to modify BlueJ.app" | System Settings → Privacy & Security → **App Management** → turn on Terminal, restart Terminal, run `bash install.sh` again |
| "BlueJ is damaged and can't be opened" | `bash install.sh --resign` |
| "BlueJ is running" | quit BlueJ with Cmd+Q and run the script again |

### Windows

1. Quit BlueJ.
2. Unzip the file (right-click → *Extract All*).
3. In the unzipped folder, **double-click `install.cmd`**. Windows asks for administrator rights, because BlueJ lives in `C:\Program Files\BlueJ`.
4. Start BlueJ.

For options, type `cmd` into the folder's address bar, press Enter, then run for example:

| Command | Effect |
|---|---|
| `install.cmd` | full theme |
| `install.cmd -EditorOnly` | only the editor turns dark, the BlueJ folder stays untouched |
| `install.cmd -Kompilieren` | German UI only: also renames "Übersetzen" to "Kompilieren" |
| `install.cmd -BlueJPath "D:\Apps\BlueJ"` | if BlueJ is not in the default folder |

On Windows, the BlueJ shortcuts (Start menu, desktop, pinned to the taskbar) get the dark icon. The icon of the running program in the taskbar is built into `bluej.exe` and stays the original.

#### Possible messages (Windows)

| Message | Fix |
|---|---|
| "Windows protected your PC" | *More info* → *Run anyway* |
| The script does not start because the file is blocked | right-click `install.cmd` and `install.ps1` → *Properties* → check *Unblock* |
| "BlueJ not found" | `install.cmd -BlueJPath "path\to\BlueJ"` (the folder that contains `lib`) |
| The new icon does not show up | restart Explorer, or sign out and back in |

The Windows scripts are new and not widely tested yet. If something goes wrong, please [open an issue](https://github.com/biolehrer/BlueJ-modern-Darkmode/issues).

### Updating and uninstalling

- **After a BlueJ update:** run `bash install.sh` or `install.cmd` again, with the same options as before.
- **New theme version:** download the latest ZIP from [Releases](https://github.com/biolehrer/BlueJ-modern-Darkmode/releases) and run the install script again.
- **Back to the original:** `bash uninstall.sh` or `uninstall.cmd`. This restores the stylesheets, language files, settings and icon.

## FAQ

**Does it work on Linux?**
Not yet, there is no Linux installer. The theme itself is plain CSS, so a port is possible, and pull requests are welcome.

**Does it change my BlueJ installation?**
In editor-only mode, no: the editor theme lives in your user folder. The full theme appends rules to BlueJ's stylesheets and swaps the icon. Everything it changes is backed up in `.bluej-dark-modern` in your home folder, and the uninstall script puts it back.

**Will a BlueJ update break it?**
An update replaces BlueJ's files and with them the theme. Just run the install script again.

**Is this an official BlueJ project?**
No. It is an independent theme and not affiliated with the BlueJ team.

## How it works

BlueJ draws its UI with JavaFX and reads its colors from CSS files.

- **Editor:** BlueJ loads `java-colors.css` from the user folder last (macOS: `~/Library/Preferences/org.bluej`, Windows: `%USERPROFILE%\bluej`). The editor theme goes there.
- **Everything else:** the install script backs up BlueJ's stylesheets (macOS: `BlueJ.app/Contents/Java/stylesheets`, Windows: `C:\Program Files\BlueJ\lib\stylesheets`) to `~/.bluej-dark-modern/` and **appends** the theme rules to the original files. Since the stylesheets are only extended, not replaced, the theme keeps working with future BlueJ versions.

### Glass and light

Glass is only used on floating layers: the tool column, the editor toolbar, menus and tooltips. Buttons are plain and flat. Glass only works when something shows through, so the window background carries a subtle blue and violet light and the bars are translucent. On top of that come a lens with a brighter rim (refraction), a fine light edge, hairline color fringes (dispersion) at the top and bottom edges, and a soft shadow. The values are generated by `tools/glass.py`.

Three layers run through all windows: the frame with the light, cards made of slightly translucent frost, and glass bars for the tools. The corner radii match (card 14, class 12, button 10). The editor's code area is opaque so code stays easy to read. Large surfaces deliberately have no shadows, because shadows cost rendering time while scrolling.

### Motion

The animation curves are ported from the springs in [animation_archive](https://github.com/biolehrer/animation_archive) (`motion.ts`). Entering takes longer than leaving:

| Motion | Spring | In BlueJ |
|---|---|---|
| hover on buttons, check boxes, tabs (snappy) | `SNAPPY` spring(0.3, 0.25) | 340 ms, `cubic-bezier(0.33, 0.47, 0.13, 1)` |
| class cards grow, scrollbars fade in (calm) | `CALM` spring(0.4, 0) | 460 ms, `cubic-bezier(0.22, 0.18, 0.17, 1)` |
| back to rest (exit) | `exitEase` 0.4p + 0.6p² | 180 ms, `cubic-bezier(0.33, 0.13, 0.67, 0.47)` |

### Class cards

| Class kind | Accent |
|---|---|
| class | amber |
| abstract class | amber, dashed border |
| interface | teal |
| enum | rose |
| unit test | green |

Selected cards get a thin blue border with a soft glow.

In stock BlueJ, objects on the object bench and in the object inspector are painted bright red. The theme hides that and draws them in the same style as the class cards, just stronger: a red-tinted surface, a saturated red border and a blue focus.

### App icon

On macOS, `install.sh` replaces `BlueJ.app/Contents/Resources/bluej.icns` with `theme/icon/bluej-dark.icns`. On Windows, `bluej-dark.ico` is set on the shortcuts. The icon is the BlueJ icon on a dark tile with a subtle blue and violet light and a soft inner edge. The bird keeps its colors, is scaled to 78 % and, like the Notion icon, has a crisp white band (6 px) around a fully closed black outline. It is generated from the original icon by `tools/dark_icon.py`. The original is backed up, and the uninstall script puts it back. If the Dock still shows the old icon after restarting BlueJ, run `killall Dock` in Terminal.

The icon comes from BlueJ, which is licensed under the GNU GPL; the dark version is a modification of it.

### Terminal

BlueJ draws a box behind each method's output in the terminal ("terminal execution scopes"), fixed white in the original. The theme keeps BlueJ's shape (rounded corners, gap between calls) and only tints the boxes a subtle blue, error output red. The text has some room to the box edge and the window edge. You can turn the boxes off under *Preferences → Interface → "Show Terminal execution scopes"*.

### Limitations

- **No real blur:** JavaFX has no `backdrop-filter`, so the glass is simulated.
- **No overshoot:** JavaFX 23 (used by BlueJ 6) only allows values from 0 to 1 in `cubic-bezier`. The curves therefore don't overshoot, and backgrounds change without cross-fading.
- **Hard-coded drawing:** BlueJ draws some things directly in code, such as the hatching on uncompiled classes and the arrows in the diagram (those are tinted light gray with an effect).
- **No project hint:** the "use the Project menu …" hint is hidden, because it would show through the frosted card.
- **No Stride:** the Stride editor (BlueJ's frame-based editor) is not themed.
- **Window title bars:** the gray title bars are drawn by the operating system, not by BlueJ, and can't be styled with CSS.

## Customizing

- Syntax and scope colors, editor toolbar, tabs: `theme/editor.css`
- Class diagram, cards, tool column: `theme/app/pkgmgrframe.css`
- Buttons, menus, tooltips, animations: `theme/glass-motion.css`
- Base colors: `theme/base.css`
- Glass values: `tools/glass.py`
- README screenshots and demo GIF: `python3 tools/stage.py png|gif <capture> <output>` puts a capture on the same framed background

Before installing your own changes, run `python3 tools/check_css.py`. It checks the theme files for mistakes that BlueJ would otherwise silently ignore. Then run the install script again.

## License

The theme, scripts and tools are under the [MIT license](LICENSE). The icons in `theme/icon/` are a modified version of the BlueJ icon, which is licensed under the GNU GPL, so they are under the GPL as well.
