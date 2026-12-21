#!/usr/bin/env bash
# BlueJ Dark Modern - installer for macOS
#
#   bash install.sh                 full theme (editor, main window, terminal, ...)
#   bash install.sh --editor-only   editor and dialogs only, BlueJ.app stays untouched
#   bash install.sh --kompilieren   German UI only: also rename "Übersetzen" to
#                                "Kompilieren"
#   bash install.sh --resign        as above, then re-sign BlueJ.app locally
#                                (only needed if macOS says "BlueJ is damaged")
#   BLUEJ_APP=/path/BlueJ.app bash install.sh   if BlueJ is installed elsewhere
set -euo pipefail

MARKER="BlueJ Dark Modern"
HERE="$(cd "$(dirname "$0")" && pwd)"
THEME="$HERE/theme"
APP="${BLUEJ_APP:-/Applications/BlueJ.app}"
USERDIR="$HOME/Library/Preferences/org.bluej"
STATE="$HOME/.bluej-dark-modern"

EDITOR_ONLY=0; RESIGN=0; KOMPILIEREN=0
for a in "$@"; do
  case "$a" in
    --editor-only) EDITOR_ONLY=1 ;;
    --resign) RESIGN=1 ;;
    --kompilieren) KOMPILIEREN=1 ;;
    *) echo "Unknown option: $a"; exit 1 ;;
  esac
done

say()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m  %s\n' "$*"; }

if pgrep -f "BlueJ.app/Contents" >/dev/null 2>&1; then
  warn "BlueJ is running. Quit it first (Cmd+Q), then run this again."
  exit 1
fi

mkdir -p "$STATE" "$USERDIR"

# ---------------------------------------------------------------- Editor ---
# BlueJ loads ~/Library/Preferences/org.bluej/java-colors.css last in the
# editor and dialogs, so this needs no change to BlueJ.app.
USERCSS="$USERDIR/java-colors.css"
if [[ -f "$USERCSS" ]] && ! grep -q "$MARKER" "$USERCSS"; then
  cp "$USERCSS" "$STATE/java-colors.user-backup.css"
  say "Backed up your existing java-colors.css."
fi
cat "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/editor.css" "$THEME/app/misc.css" > "$USERCSS"
say "Editor theme installed."

# ------------------------------------------------- terminal scope boxes ---
# The execution scope boxes in the terminal stay on; terminal.css tints them.
# An older version of this script turned them off: undo that here.
PROPS="$USERDIR/bluej.properties"
if [[ -f "$STATE/showScopes-old" && -f "$PROPS" ]]; then
  grep -v '^bluej.terminal.showScopes=' "$PROPS" > "$PROPS.tmp" || true
  cat "$STATE/showScopes-old" >> "$PROPS.tmp"
  mv "$PROPS.tmp" "$PROPS"
  rm -f "$STATE/showScopes-old"
  say "Terminal execution scopes turned back on."
fi

if [[ $EDITOR_ONLY == 1 ]]; then
  say "Done (editor only). Start BlueJ and open a class."
  exit 0
fi

# ------------------------------------------------------------ main window -
SS="$APP/Contents/Java/stylesheets"
if [[ ! -f "$SS/pkgmgrframe.css" ]]; then
  warn "BlueJ not found at $APP"
  warn "Run it like this: BLUEJ_APP=\"/path/to/BlueJ.app\" bash install.sh"
  exit 1
fi

BACKUP="$STATE/original-stylesheets"
if grep -q "$MARKER" "$SS/pkgmgrframe.css" 2>/dev/null; then
  # already installed: rebuild from the backup
  [[ -d "$BACKUP" ]] || { warn "Theme is installed but no backup was found. Aborting."; exit 1; }
else
  # fresh install (or BlueJ was updated): back up the current originals
  rm -rf "$BACKUP"; cp -R "$SS" "$BACKUP"
  say "Backed up original stylesheets to $BACKUP"
fi

if ! touch "$SS/.dm-write-test" 2>/dev/null; then
  warn "macOS does not allow Terminal to modify BlueJ.app."
  warn "Turn on Terminal in System Settings > Privacy & Security > App Management,"
  warn "restart Terminal and run bash install.sh again."
  warn "(The editor theme is already installed.)"
  exit 1
fi
rm -f "$SS/.dm-write-test"

patch_file() {  # $1 = file in stylesheets, rest = theme files to append
  local target="$1"; shift
  [[ -f "$BACKUP/$target" ]] || return 0
  { cat "$BACKUP/$target"; printf '\n\n/* ===== %s ===== */\n' "$MARKER"; cat "$@"; } > "$SS/$target"
}
patch_file pkgmgrframe.css "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/pkgmgrframe.css"
patch_file terminal.css    "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/terminal.css"
patch_file inspectors.css  "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/inspectors.css"
patch_file tests.css       "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/misc.css"
patch_file debugger.css    "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/misc.css"
patch_file dialogs.css     "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/app/misc.css"
say "Main window, terminal, inspector, tests, debugger and dialogs themed."

# ------------------------------- German UI: Übersetzen -> Kompilieren ---
LANGDIR="$APP/Contents/Java/german"
LANGBACKUP="$STATE/original-german"
LANGFILES="labels dialogues moe.help"
if [[ $KOMPILIEREN == 1 && -d "$LANGDIR" ]]; then
  if [[ ! -d "$LANGBACKUP" ]]; then
    mkdir -p "$LANGBACKUP"
    for f in $LANGFILES; do if [[ -f "$LANGDIR/$f" ]]; then cp "$LANGDIR/$f" "$LANGBACKUP/$f"; fi; done
  fi
  for f in $LANGFILES; do
    [[ -f "$LANGBACKUP/$f" ]] || continue
    sed -e 's/\\u00dc_bersetzen/_Kompilieren/g' \
        -e 's/\\u00dcbersetzung/Kompilierung/g' \
        -e 's/\\u00fcbersetzung/Kompilierung/g' \
        -e 's/\\u00dcbersetzen/Kompilieren/g' \
        -e 's/\\u00fcbersetzen/kompilieren/g' \
        -e 's/\\u00fcbersetzt/kompiliert/g' \
        "$LANGBACKUP/$f" > "$LANGDIR/$f"
  done
  say "German UI: \"Übersetzen\" is now \"Kompilieren\"."
elif [[ $KOMPILIEREN == 0 && -d "$LANGBACKUP" && -d "$LANGDIR" ]]; then
  cp -R "$LANGBACKUP/." "$LANGDIR/"
  rm -rf "$LANGBACKUP"
  say "Restored original German labels (use --kompilieren to rename again)."
fi

# ------------------------------------------------------------- app icon ----
# Dark version of the BlueJ icon (theme/icon/bluej-dark.icns, generated from
# the original with tools/dark_icon.py).
ICON="$APP/Contents/Resources/bluej.icns"
if [[ -f "$THEME/icon/bluej-dark.icns" && -f "$ICON" ]]; then
  if [[ ! -f "$STATE/original-icon/bluej.icns" ]]; then
    mkdir -p "$STATE/original-icon"; cp "$ICON" "$STATE/original-icon/bluej.icns"
  fi
  cp "$THEME/icon/bluej-dark.icns" "$ICON"
  touch "$APP"
  say "Dark app icon set (the Dock updates after BlueJ restarts)."
fi

if [[ $RESIGN == 1 ]]; then
  say "Re-signing BlueJ.app locally (ad-hoc) ..."
  xattr -cr "$APP"
  codesign --force --deep --sign - "$APP"
  say "Re-signed."
fi

say "Done. Start BlueJ."
echo "    If macOS says 'BlueJ is damaged': bash install.sh --resign"
echo "    Restore the original look:        bash uninstall.sh"
