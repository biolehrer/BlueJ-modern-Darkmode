# BlueJ Dark Modern

Kontrastreiches Dark Theme für **BlueJ 6** auf macOS, Farben angelehnt an GitHub Dark / VS Code.

![Vorschau](preview/preview.png)

*Die Vorschau ist mit den echten Theme-Farben nachgebaut, kein Screenshot aus BlueJ.*

## Was wird dunkel?

- Java-Editor: Syntax-Farben, dunkle Scope-Blöcke, Zeilennummern, Tabs, Code-Vervollständigung, Fehler-Popups
- Hauptfenster: Klassendiagramm, Objektleiste, Codepad, Buttons
- Terminal, Objekt-Inspektor, Testergebnisse, Debugger, Dialoge
- Knöpfe, Felder, Menüs, Scrollbars, alles flach und abgerundet

## Installation

1. BlueJ beenden (Cmd+Q).
2. Terminal öffnen, in diesen Ordner wechseln und ausführen:

   ```bash
   cd ~/Downloads/bluej-dark-modern
   chmod +x install.sh uninstall.sh
   ./install.sh
   ```

3. BlueJ starten.

### Mögliche Meldungen

| Meldung | Lösung |
|---|---|
| "macOS erlaubt dem Terminal nicht, BlueJ.app zu verändern" | Systemeinstellungen → Datenschutz & Sicherheit → **App-Verwaltung** → Terminal einschalten, Terminal neu starten, nochmal `./install.sh` |
| "BlueJ ist beschädigt und kann nicht geöffnet werden" | `./install.sh --resign` (signiert BlueJ lokal neu) |
| Du willst BlueJ.app gar nicht anfassen | `./install.sh --editor-only`, dann wird nur der Editor dunkel |

## Zurück zum Original

```bash
./uninstall.sh
```

## Wie es funktioniert

BlueJ zeichnet seine Oberfläche mit JavaFX und liest Farben aus CSS-Dateien.

- **Editor:** BlueJ lädt `~/Library/Preferences/org.bluej/java-colors.css` als letzte Datei. Dort liegt das Editor-Theme, BlueJ.app bleibt unverändert.
- **Alles andere:** Das Script sichert `BlueJ.app/Contents/Java/stylesheets` nach `~/.bluej-dark-modern/` und hängt die Theme-Regeln **an** die Originaldateien an. Weil nichts ersetzt wird, passt das Theme auch zu künftigen BlueJ-Versionen.
- **Nach einem BlueJ-Update** einfach `./install.sh` nochmal ausführen.

Die Pfeile im Klassendiagramm zeichnet BlueJ fest in Schwarz. Ein CSS-Effekt (`innershadow`) färbt sie hellgrau. Sollten sie unsichtbar sein, bitte melden.

## Anpassen

- Syntax- und Scope-Farben: `theme/editor.css`
- Klassendiagramm: `theme/app/pkgmgrframe.css`
- Grundfarben, Buttons, Menüs: `theme/base.css`

Nach Änderungen erneut `./install.sh` ausführen.

Die Stärke der Scope-Farben regelst du weiter in BlueJ unter *Einstellungen → Editor*.
