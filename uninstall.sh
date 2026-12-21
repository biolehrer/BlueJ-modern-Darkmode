#!/usr/bin/env bash
# BlueJ Dark Modern - stellt den Originalzustand wieder her.
set -euo pipefail

APP="${BLUEJ_APP:-/Applications/BlueJ.app}"
USERDIR="$HOME/Library/Preferences/org.bluej"
STATE="$HOME/.bluej-dark-modern"
SS="$APP/Contents/Java/stylesheets"

say() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }

if [[ -d "$STATE/original-stylesheets" && -d "$SS" ]]; then
  cp -R "$STATE/original-stylesheets/." "$SS/"
  say "Original-Stylesheets in BlueJ.app wiederhergestellt."
fi

if [[ -f "$STATE/java-colors.user-backup.css" ]]; then
  cp "$STATE/java-colors.user-backup.css" "$USERDIR/java-colors.css"
  say "Deine frühere java-colors.css wiederhergestellt."
elif [[ -f "$USERDIR/java-colors.css" ]] && grep -q "BlueJ Dark Modern" "$USERDIR/java-colors.css"; then
  rm "$USERDIR/java-colors.css"
  say "Editor-Theme entfernt."
fi

PROPS="$USERDIR/bluej.properties"
if [[ -f "$STATE/showScopes-old" && -f "$PROPS" ]]; then
  grep -v '^bluej.terminal.showScopes=' "$PROPS" > "$PROPS.tmp" || true
  cat "$STATE/showScopes-old" >> "$PROPS.tmp"
  mv "$PROPS.tmp" "$PROPS"
  rm -f "$STATE/showScopes-old"
  say "Konsolen-Einstellung zurückgesetzt."
fi

if [[ -d "$STATE/original-german" && -d "$APP/Contents/Java/german" ]]; then
  cp -R "$STATE/original-german/." "$APP/Contents/Java/german/"
  rm -rf "$STATE/original-german"
  say "Originale deutsche Texte wiederhergestellt."
fi

if [[ -f "$STATE/original-icon/bluej.icns" && -d "$APP/Contents/Resources" ]]; then
  cp "$STATE/original-icon/bluej.icns" "$APP/Contents/Resources/bluej.icns"
  touch "$APP"
  say "Original-App-Icon wiederhergestellt."
fi

say "Fertig. BlueJ neu starten."
