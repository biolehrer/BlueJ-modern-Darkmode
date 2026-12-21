# BlueJ Modern Darkmode

Ein modernes Dark Theme für **BlueJ 6** auf macOS und Windows: dunkle Flächen in GitHub- und VS-Code-Farben, dezentes Glas auf den Werkzeugleisten, Klassen-Karten nach Klassenart und weiche Hover-Animationen.

![Hauptfenster mit Klassendiagramm](screenshots/hauptfenster.png)

![Editor](screenshots/editor.png)

## Was sich ändert

- **Hauptfenster:** Klassendiagramm, Objektleiste und Codepad als leicht durchsichtige Frost-Karten auf einem dezent leuchtenden Hintergrund. Die Werkzeugspalte ist eine Glasleiste.
- **Klassen-Karten:** eigene Akzentfarbe je Klassenart (Klasse, abstrakt, Interface, Enum, Test), klare Ränder, gedämpfte Schraffur für "nicht kompiliert".
- **Editor:** Syntax-Farben im GitHub-Dark-Stil, dunkle Scope-Blöcke, eine Glasleiste mit den Buttons, Tabs als Ordnerreiter.
- **Alles andere:** Konsole, Objekt-Inspektor, Testergebnisse, Debugger, Dialoge, Menüs und Tooltips.
- **Bewegung:** Buttons heben sich beim Hover, Klassen-Karten wachsen leicht, Scrollbars blenden auf.
- **App-Icon:** das BlueJ-Icon auf dunkler Kachel, der Vogel mit weißem Rand im Notion-Stil.

## Installation

### macOS

1. BlueJ beenden (Cmd+Q).
2. Unter [**Releases**](https://github.com/biolehrer/BlueJ-modern-Darkmode/releases/latest) die Datei `bluej-modern-darkmode-v….zip` laden und entpacken.
3. Terminal öffnen, `cd ` tippen (mit Leerzeichen), den entpackten Ordner ins Terminal ziehen, Enter. Dann:

   ```bash
   chmod +x install.sh uninstall.sh
   ./install.sh
   ```

4. BlueJ starten.

| Befehl | Wirkung |
|---|---|
| `./install.sh` | komplettes Theme |
| `./install.sh --kompilieren` | zusätzlich heißt "Übersetzen" in der deutschen Oberfläche "Kompilieren" |
| `./install.sh --editor-only` | nur der Editor wird dunkel, BlueJ.app bleibt unverändert |
| `./install.sh --resign` | wie `./install.sh`, signiert BlueJ.app danach lokal neu (nur bei der Meldung "beschädigt") |

#### Mögliche Meldungen (macOS)

| Meldung | Lösung |
|---|---|
| "macOS erlaubt dem Terminal nicht, BlueJ.app zu verändern" | Systemeinstellungen → Datenschutz & Sicherheit → **App-Verwaltung** → Terminal einschalten, Terminal neu starten, `./install.sh` wiederholen |
| "BlueJ ist beschädigt und kann nicht geöffnet werden" | `./install.sh --resign` |
| "BlueJ läuft gerade" | BlueJ mit Cmd+Q beenden, nochmal starten |

### Windows

1. BlueJ beenden.
2. Unter [**Releases**](https://github.com/biolehrer/BlueJ-modern-Darkmode/releases/latest) die Datei `bluej-modern-darkmode-v….zip` laden und entpacken (Rechtsklick → *Alle extrahieren*).
3. Im entpackten Ordner **`install.cmd` doppelklicken**. Windows fragt nach Administratorrechten, weil BlueJ unter `C:\Program Files\BlueJ` liegt.
4. BlueJ starten.

Mit Optionen: im Ordner in die Adresszeile `cmd` tippen, Enter, dann zum Beispiel:

| Befehl | Wirkung |
|---|---|
| `install.cmd` | komplettes Theme |
| `install.cmd -Kompilieren` | zusätzlich "Kompilieren" statt "Übersetzen" |
| `install.cmd -EditorOnly` | nur der Editor wird dunkel, der BlueJ-Ordner bleibt unverändert |
| `install.cmd -BlueJPath "D:\Apps\BlueJ"` | falls BlueJ nicht im Standardordner liegt |

Zurück zum Original: `uninstall.cmd` doppelklicken.

Unter Windows bekommen die BlueJ-Verknüpfungen (Startmenü, Desktop, an die Taskleiste angeheftet) das dunkle Icon. Das Icon des laufenden Programms in der Taskleiste steckt in `bluej.exe` und bleibt original.

#### Mögliche Meldungen (Windows)

| Meldung | Lösung |
|---|---|
| "Der Computer wurde durch Windows geschützt" | *Weitere Informationen* → *Trotzdem ausführen* |
| Script startet nicht, Datei ist blockiert | Rechtsklick auf `install.cmd` und `install.ps1` → *Eigenschaften* → Häkchen bei *Zulassen* |
| "BlueJ nicht gefunden" | `install.cmd -BlueJPath "Pfad\zu\BlueJ"` (der Ordner, in dem `lib` liegt) |
| Neues Icon erscheint nicht | Explorer neu starten oder einmal ab- und anmelden |

Die Windows-Scripts sind neu und noch wenig getestet. Wenn etwas hakt, gern ein Issue anlegen.

### Update und Deinstallieren

- **Nach einem BlueJ-Update:** `./install.sh` bzw. `install.cmd` erneut ausführen (mit denselben Optionen wie vorher).
- **Neue Theme-Version:** die neueste Zip unter [Releases](https://github.com/biolehrer/BlueJ-modern-Darkmode/releases) laden und das Install-Script erneut ausführen.
- **Zurück zum Original:** `./uninstall.sh` bzw. `uninstall.cmd`. Das stellt Stylesheets, Sprachdateien, Einstellungen und Icon wieder her.

## Wie es funktioniert

BlueJ zeichnet seine Oberfläche mit JavaFX und liest die Farben aus CSS-Dateien.

- **Editor:** BlueJ lädt `java-colors.css` aus dem Benutzerordner als letzte Datei (macOS: `~/Library/Preferences/org.bluej`, Windows: `%USERPROFILE%\bluej`). Dort liegt das Editor-Theme.
- **Alles andere:** Das Install-Script sichert die Stylesheets von BlueJ (macOS: `BlueJ.app/Contents/Java/stylesheets`, Windows: `C:\Program Files\BlueJ\lib\stylesheets`) nach `~/.bluej-dark-modern/` und hängt die Theme-Regeln **an** die Originaldateien an. Weil nichts ersetzt wird, passt das Theme auch zu künftigen BlueJ-Versionen.

### Glas und Licht

Glas gibt es nur auf schwebenden Ebenen: Werkzeugspalte, Editor-Leiste, Menüs und Tooltips. Buttons sind schlicht und flach. Glas wirkt nur, wenn etwas durchscheint. Darum trägt der Fensterhintergrund ein dezentes blaues und violettes Licht, und die Leisten sind durchsichtig. Dazu kommen eine Linse mit hellerem Rand (Lichtbrechung), eine feine Lichtkante, haarfeine Farbsäume (Dispersion) an Ober- und Unterkante und ein weicher Schatten. Die Werte erzeugt `tools/glass.py`.

Drei Ebenen ziehen sich durch alle Fenster: der Rahmen mit dem Licht, Karten aus leicht durchsichtigem Frost und Glasleisten für die Werkzeuge. Die Rundungen sind aufeinander abgestimmt (Karte 14, Klasse 12, Button 10). Die Codefläche des Editors ist deckend, damit Code gut lesbar bleibt. Große Flächen haben bewusst keine Schatten, weil die beim Scrollen Rechenzeit kosten.

### Bewegung

Die Bewegungen kommen aus dem [Animations-Archiv](https://github.com/biolehrer/animation_archive) und seinen Federn aus `motion.ts`. Kommen dauert länger als Gehen:

| Bewegung | Feder im Archiv | in BlueJ |
|---|---|---|
| Hover auf Buttons, Check-Boxen, Tabs (straff) | `SNAPPY` spring(0.3, 0.25) | 340 ms, `cubic-bezier(0.33, 0.47, 0.13, 1)` |
| Klassen-Karten wachsen, Scrollbars blenden auf (ruhig) | `CALM` spring(0.4, 0) | 460 ms, `cubic-bezier(0.22, 0.18, 0.17, 1)` |
| zurück in den Ruhezustand (gehen) | `exitEase` 0.4p + 0.6p² | 180 ms, `cubic-bezier(0.33, 0.13, 0.67, 0.47)` |

### Klassen-Karten

| Klassenart | Akzent |
|---|---|
| Klasse | Bernstein |
| abstrakte Klasse | Bernstein, gestrichelter Rand |
| Interface | Türkis |
| Enum | Rosé |
| Test | Grün |

Ausgewählte Karten haben einen schmalen blauen Rand mit leichtem Schein.

Objekte in der Objektleiste und der Objekt-Inspektor sind im Original knallrot gemalt. Das Theme blendet das aus und zeichnet sie im selben Stil wie die Karten, nur kräftiger: rot getönte Fläche, satter roter Rand, Fokus blau.

### App-Icon

Auf dem Mac ersetzt `install.sh` `BlueJ.app/Contents/Resources/bluej.icns` durch `theme/icon/bluej-dark.icns`, eine Version des BlueJ-Icons auf dunkler Kachel (unter Windows: `bluej-dark.ico` für die Verknüpfungen) mit dezentem blauen und violetten Licht und weicher Innenkante. Der Vogel behält seine Farben, ist auf 78 % verkleinert und hat wie das Notion-Icon einen scharfen weißen Rand (6 px) um die rundum geschlossene schwarze Kontur. Erzeugt wird sie mit `tools/dark_icon.py` aus dem Original-Icon. Das Original wird gesichert, und `uninstall.sh` legt es zurück. Zeigt das Dock nach dem Neustart von BlueJ noch das alte Icon, hilft im Terminal `killall Dock`.

Das Icon stammt aus BlueJ, das unter der GNU GPL steht; die dunkle Version ist eine Bearbeitung davon.

### Konsole

BlueJ legt hinter jede Methodenausgabe in der Konsole einen Kasten ("Terminal execution scopes"), im Original fest weiß. Das Theme behält BlueJs Form (runde Ecken, Abstand zwischen den Aufrufen) und färbt die Kästen nur dezent blau ein, Fehlerausgaben rot. Der Text hat Abstand zum Kastenrand und zum Fensterrand. Abschalten lassen sich die Kästen unter *Einstellungen → Benutzeroberfläche → "Show Terminal execution scopes"*.

### Grenzen

- **Kein echtes Weichzeichnen:** JavaFX kennt kein `backdrop-filter`, das Glas ist vorgetäuscht.
- **Keine Federn:** JavaFX 23 (in BlueJ 6) erlaubt in `cubic-bezier` nur Werte von 0 bis 1. Die Kurven federn deshalb nicht über, und Hintergründe wechseln ohne Überblenden.
- **Fest im Code:** Einige Dinge zeichnet BlueJ fest im Code, etwa die Schraffur auf den Klassen und die Pfeile im Diagramm (die werden per Effekt hellgrau eingefärbt).
- **Kein Projekt-Hinweis:** Der Hinweis "Benutzen Sie das Projektmenü …" ist ausgeblendet, weil er durch den Frost durchscheinen würde.
- **Kein Stride:** Der Stride-Editor (BlueJs Blockeditor) ist nicht angepasst.
- **Fenstertitel:** Die grauen Titelleisten zeichnet macOS, nicht BlueJ. Per CSS sind sie nicht erreichbar.

## Anpassen

- Syntax- und Scope-Farben, Editor-Leiste, Tabs: `theme/editor.css`
- Klassendiagramm, Karten, Werkzeugspalte: `theme/app/pkgmgrframe.css`
- Buttons, Menüs, Tooltips, Animationen: `theme/glass-motion.css`
- Grundfarben: `theme/base.css`
- Glas-Werte: `tools/glass.py`

Vor dem Installieren eigener Änderungen prüft `python3 tools/check_css.py` die Theme-Dateien auf Fehler, die BlueJ sonst still ignorieren würde. Danach `./install.sh` erneut ausführen.
