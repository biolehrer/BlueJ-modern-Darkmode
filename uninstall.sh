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

say "Fertig. BlueJ neu starten."
