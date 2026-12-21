#!/usr/bin/env bash
# BlueJ Dark Modern - Installer für macOS
#
#   ./install.sh                 komplettes Theme (Editor + Hauptfenster + Terminal ...)
#   ./install.sh --editor-only   nur Editor & Dialoge, BlueJ.app bleibt unverändert
#   ./install.sh --kompilieren   zusätzlich "Übersetzen" -> "Kompilieren" in der
#                                deutschen Oberfläche
#   ./install.sh --resign        wie oben + BlueJ.app lokal neu signieren
#                                (nur nötig, wenn macOS meldet "BlueJ ist beschädigt")
#   BLUEJ_APP=/pfad/BlueJ.app ./install.sh   falls BlueJ woanders liegt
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
    *) echo "Unbekannte Option: $a"; exit 1 ;;
  esac
done

say()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m  %s\n' "$*"; }

if pgrep -f "BlueJ.app/Contents" >/dev/null 2>&1; then
  warn "BlueJ läuft gerade. Bitte erst beenden (Cmd+Q), dann nochmal starten."
  exit 1
fi

mkdir -p "$STATE" "$USERDIR"

# ---------------------------------------------------------------- Editor ---
# BlueJ lädt ~/Library/Preferences/org.bluej/java-colors.css als letzte
# Datei in Editor und Dialogen -> braucht keine Änderung an BlueJ.app.
USERCSS="$USERDIR/java-colors.css"
if [[ -f "$USERCSS" ]] && ! grep -q "$MARKER" "$USERCSS"; then
  cp "$USERCSS" "$STATE/java-colors.user-backup.css"
  say "Deine bisherige java-colors.css gesichert."
fi
cat "$THEME/base.css" "$THEME/glass-motion.css" "$THEME/editor.css" "$THEME/app/misc.css" > "$USERCSS"
say "Editor-Theme installiert."

# ---------------------------------------------------- Konsolen-Kästen ------
# Die Ausführungs-Kästen in der Konsole bleiben an; terminal.css macht sie
# fast durchsichtig. Eine ältere Version dieses Scripts hat sie abgeschaltet:
# das hier wieder rückgängig machen.
PROPS="$USERDIR/bluej.properties"
if [[ -f "$STATE/showScopes-old" && -f "$PROPS" ]]; then
  grep -v '^bluej.terminal.showScopes=' "$PROPS" > "$PROPS.tmp" || true
  cat "$STATE/showScopes-old" >> "$PROPS.tmp"
  mv "$PROPS.tmp" "$PROPS"
  rm -f "$STATE/showScopes-old"
  say "Ausführungs-Kästen in der Konsole wieder eingeschaltet."
fi

if [[ $EDITOR_ONLY == 1 ]]; then
  say "Fertig (nur Editor). BlueJ starten und eine Klasse öffnen."
  exit 0
fi

# ------------------------------------------------------------ Hauptfenster -
SS="$APP/Contents/Java/stylesheets"
if [[ ! -f "$SS/pkgmgrframe.css" ]]; then
  warn "BlueJ nicht gefunden unter $APP"
  warn "Starte so: BLUEJ_APP=\"/pfad/zu/BlueJ.app\" ./install.sh"
  exit 1
fi

BACKUP="$STATE/original-stylesheets"
if grep -q "$MARKER" "$SS/pkgmgrframe.css" 2>/dev/null; then
  # schon installiert -> vom Backup aus neu aufbauen
  [[ -d "$BACKUP" ]] || { warn "Theme ist drin, aber kein Backup gefunden. Abbruch."; exit 1; }
else
  # frisch (oder BlueJ wurde aktualisiert) -> aktuelles Original sichern
  rm -rf "$BACKUP"; cp -R "$SS" "$BACKUP"
  say "Original-Stylesheets gesichert nach $BACKUP"
fi

if ! touch "$SS/.dm-write-test" 2>/dev/null; then
  warn "macOS erlaubt dem Terminal nicht, BlueJ.app zu verändern."
  warn "Systemeinstellungen > Datenschutz & Sicherheit > App-Verwaltung > Terminal einschalten,"
  warn "Terminal neu starten und ./install.sh nochmal ausführen."
  warn "(Der Editor ist trotzdem schon dunkel.)"
  exit 1
fi
rm -f "$SS/.dm-write-test"

patch_file() {  # $1 = Datei in stylesheets, Rest = anzuhängende Theme-Dateien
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
say "Hauptfenster, Terminal, Inspektor, Tests, Debugger und Dialoge installiert."

# ------------------------------------------------ Übersetzen -> Kompilieren -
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
  say "\"Übersetzen\" heißt jetzt \"Kompilieren\"."
elif [[ $KOMPILIEREN == 0 && -d "$LANGBACKUP" && -d "$LANGDIR" ]]; then
  cp -R "$LANGBACKUP/." "$LANGDIR/"
  rm -rf "$LANGBACKUP"
  say "Originale deutsche Texte wiederhergestellt (für Kompilieren: --kompilieren)."
fi

# ------------------------------------------------------------- App-Icon ----
# Dunkle Version des BlueJ-Icons (theme/icon/bluej-dark.icns, erzeugt mit
# tools/dark_icon.py aus dem Original: nur der hellgraue Hintergrund ist dunkel).
ICON="$APP/Contents/Resources/bluej.icns"
if [[ -f "$THEME/icon/bluej-dark.icns" && -f "$ICON" ]]; then
  if [[ ! -f "$STATE/original-icon/bluej.icns" ]]; then
    mkdir -p "$STATE/original-icon"; cp "$ICON" "$STATE/original-icon/bluej.icns"
  fi
  cp "$THEME/icon/bluej-dark.icns" "$ICON"
  touch "$APP"
  say "Dunkles App-Icon gesetzt (Dock aktualisiert sich nach dem Neustart von BlueJ)."
fi

if [[ $RESIGN == 1 ]]; then
  say "Signiere BlueJ.app lokal neu (ad-hoc) ..."
  xattr -cr "$APP"
  codesign --force --deep --sign - "$APP"
  say "Neu signiert."
fi

say "Fertig. BlueJ starten."
echo "    Meldet macOS 'BlueJ ist beschädigt': ./install.sh --resign"
echo "    Zurück zum Original:                 ./uninstall.sh"
