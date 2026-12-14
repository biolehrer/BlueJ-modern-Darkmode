# BlueJ Dark Modern

Kontrastreiches Dark Theme für **BlueJ 6** auf macOS, Farben angelehnt an GitHub Dark / VS Code.

![Vorschau](preview/preview.png)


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

### Konsole

BlueJ legt hinter jede Methodenausgabe in der Konsole einen Kasten ("Terminal execution scopes"). Im Original ist er fest weiß programmiert. Das Theme färbt ihn dunkelblau mit blauem Balken links (Fehlerausgaben rot), so bleibt die Markierung und die Schrift lesbar. Abschalten kannst du die Kästen unter *Einstellungen → Benutzeroberfläche → "Show Terminal execution scopes"*.

### Kompilieren statt Übersetzen (optional)

```bash
./install.sh --kompilieren
```

Benennt in der deutschen Oberfläche "Übersetzen" in "Kompilieren" um (Button, Menüs, Statusmeldungen, Dialoge). Ohne `--kompilieren` erneut installieren oder `./uninstall.sh` stellt die Originaltexte wieder her.

## Anpassen

- Syntax- und Scope-Farben: `theme/editor.css`
- Klassendiagramm: `theme/app/pkgmgrframe.css`
- Grundfarben, Buttons, Menüs: `theme/base.css`

Nach Änderungen erneut `./install.sh` ausführen.
