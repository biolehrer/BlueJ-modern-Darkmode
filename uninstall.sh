#!/usr/bin/env bash
# BlueJ Dark Modern - restores the original state.
set -euo pipefail

APP="${BLUEJ_APP:-/Applications/BlueJ.app}"
USERDIR="$HOME/Library/Preferences/org.bluej"
STATE="$HOME/.bluej-dark-modern"
SS="$APP/Contents/Java/stylesheets"

say() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }

if [[ -d "$STATE/original-stylesheets" && -d "$SS" ]]; then
  cp -R "$STATE/original-stylesheets/." "$SS/"
  say "Restored original stylesheets in BlueJ.app."
fi

if [[ -f "$STATE/java-colors.user-backup.css" ]]; then
  cp "$STATE/java-colors.user-backup.css" "$USERDIR/java-colors.css"
  say "Restored your previous java-colors.css."
elif [[ -f "$USERDIR/java-colors.css" ]] && grep -q "BlueJ Dark Modern" "$USERDIR/java-colors.css"; then
  rm "$USERDIR/java-colors.css"
  say "Removed editor theme."
fi

PROPS="$USERDIR/bluej.properties"
if [[ -f "$STATE/showScopes-old" && -f "$PROPS" ]]; then
  grep -v '^bluej.terminal.showScopes=' "$PROPS" > "$PROPS.tmp" || true
  cat "$STATE/showScopes-old" >> "$PROPS.tmp"
  mv "$PROPS.tmp" "$PROPS"
  rm -f "$STATE/showScopes-old"
  say "Reset terminal setting."
fi

if [[ -d "$STATE/original-german" && -d "$APP/Contents/Java/german" ]]; then
  cp -R "$STATE/original-german/." "$APP/Contents/Java/german/"
  rm -rf "$STATE/original-german"
  say "Restored original German labels."
fi

if [[ -f "$STATE/original-icon/bluej.icns" && -d "$APP/Contents/Resources" ]]; then
  cp "$STATE/original-icon/bluej.icns" "$APP/Contents/Resources/bluej.icns"
  touch "$APP"
  say "Restored original app icon."
fi

say "Done. Restart BlueJ."
