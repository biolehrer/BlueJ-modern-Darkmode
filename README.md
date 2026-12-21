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

### Glas & Bewegung

Glas gibt es nur auf schwebenden Ebenen: auf der Werkzeugspalte, der Editor-Leiste, auf Menüs und Tooltips. Buttons sind schlicht und flach. Glas wirkt nur, wenn etwas durchscheint. Darum trägt der Fensterhintergrund ein dezentes blaues und violettes Licht, und die Leisten sind durchsichtig, sodass es durchleuchtet. Dazu kommen eine Linse mit hellerem Rand (Lichtbrechung), eine feine Lichtkante, Farbsäume (Dispersion) an Ober- und Unterkante und ein weicher Schatten. JavaFX kann den Hintergrund nicht weichzeichnen. Die Werte erzeugt `tools/glass.py`.

**Aus einem Guss:** Drei Ebenen ziehen sich durch alle Fenster: der Rahmen mit dezentem Farblicht, Karten aus leicht durchsichtigem Frost (Klassendiagramm, Objektleiste, Codepad; der Editor ist deckend, damit Code gut lesbar bleibt) und Glasleisten für die Werkzeuge. Im Editor liegt ein einziges großes Licht auf dem ganzen Fenster, Tabs und Werkzeugleiste zeigen davon nur den oberen Ausschnitt. Die Buttons in der Werkzeugspalte und der Editor-Leiste sitzen als Segmente in einer gemeinsamen Leiste. Der aktive Editor-Tab geht wie ein Ordnerreiter nahtlos in den Editor über. Die Rundungen sind abgestimmt: Karte 14, Klasse 12, Button 10. Große Flächen haben bewusst keine Schatten, weil die beim Scrollen Rechenzeit kosten.

Die Bewegungen kommen aus dem [Animations-Archiv](https://github.com/biolehrer/animation_archive) und seinen Federn aus `motion.ts`. Kommen dauert länger als Gehen:

| Bewegung | Feder im Archiv | in BlueJ |
|---|---|---|
| Hover auf Buttons, Check-Boxen, Tabs (straff) | `SNAPPY` spring(0.3, 0.25) | 340 ms, `cubic-bezier(0.33, 0.47, 0.13, 1)` |
| Klassen-Karten wachsen, Scrollbars blenden auf (ruhig) | `CALM` spring(0.4, 0) | 460 ms, `cubic-bezier(0.22, 0.18, 0.17, 1)` |
| zurück in den Ruhezustand (gehen) | `exitEase` 0.4p + 0.6p² | 180 ms, `cubic-bezier(0.33, 0.13, 0.67, 0.47)` |

Buttons heben sich beim Hover um 1 px und geben beim Drücken nach (96 %). Klassen-Karten wachsen beim Hover auf 103 %, ausgewählte leuchten blau. JavaFX 23, das BlueJ 6 mitbringt, erlaubt in `cubic-bezier` nur Werte von 0 bis 1. Deshalb federn die Kurven nicht über, und Hintergründe wechseln ohne Überblenden.

### Klassen-Karten

Jede Klassenart hat eine eigene Akzentfarbe: Klasse Bernstein, abstrakte Klasse Bernstein gestrichelt, Interface Türkis, Enum Rosé, Test Grün. Die Karten sind klar und flach: eine ganz leicht getönte Fläche, ein scharfer Rand in der Akzentfarbe und eine feine Linie unter dem Namen. Die Schraffur für "nicht kompiliert" ist gedämpft. Ausgewählte Karten haben einen schmalen blauen Rand mit leichtem Schein.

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

Vor dem Installieren eigener Änderungen: `python3 tools/check_css.py` prüft die Theme-Dateien auf Fehler, die BlueJ sonst still ignoriert.
