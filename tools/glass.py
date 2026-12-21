"""Glas für BlueJ Dark Modern.

Erzeugt die CSS-Blöcke für die Glasflächen (Leisten, Menüs, Tooltips) und
das Farblicht im Fensterhintergrund. Ausgabe: python3 tools/glass.py

Idee: Glas wirkt nur, wenn etwas durchscheint. Darum
  - leuchtet der Fensterhintergrund dezent (blaues und violettes Licht),
  - sind die Leisten durchsichtig, das Licht scheint wirklich durch,
  - ist die Linse am Rand heller als in der Mitte (Lichtbrechung),
  - liegen Kante und Farbsäume als Rahmen, damit sie die Durchsicht nicht trüben,
  - schweben die Flächen mit einem weichen Schatten.
Glas gibt es nur auf schwebenden Ebenen. Buttons sind schlicht.
"""

SPECTRUM = [(255, 120, 150), (255, 170, 110), (255, 220, 120), (120, 230, 200), (110, 170, 255), (180, 130, 255)]


def spectrum(alpha, reverse=False):
    cols = SPECTRUM[::-1] if reverse else SPECTRUM
    n = len(cols)
    stops = [f"rgba({cols[0][0]},{cols[0][1]},{cols[0][2]},0.0) 0%"]
    for i, c in enumerate(cols):
        stops.append(f"rgba({c[0]},{c[1]},{c[2]},{alpha}) {int(10 + i * 80 / (n - 1))}%")
    stops.append(f"rgba({cols[-1][0]},{cols[-1][1]},{cols[-1][2]},0.0) 100%")
    return "linear-gradient(to right, " + ", ".join(stops) + ")"


# Fensterhintergrund: zwei große, weiche Lichter auf fast Schwarz
WINDOW_LIGHT = (
    "#010409,\n"
    "        radial-gradient(center 12% 0%, radius 75%, rgba(56,110,220,0.26) 0%, rgba(56,110,220,0.0) 100%),\n"
    "        radial-gradient(center 100% 100%, radius 70%, rgba(150,90,230,0.18) 0%, rgba(150,90,230,0.0) 100%)"
)
# Für Flächen innerhalb einer Karte (Editor-Leiste): Licht nur oben, läuft nach unten aus
CARD_LIGHT = (
    "#0d1117,\n"
    "        radial-gradient(center 8% 0%, radius 60%, rgba(56,110,220,0.20) 0%, rgba(56,110,220,0.0) 100%),\n"
    "        radial-gradient(center 92% 0%, radius 55%, rgba(150,90,230,0.15) 0%, rgba(150,90,230,0.0) 100%)"
)


# Karten im Hauptfenster: Frost, leicht durchsichtig. Das Fensterlicht
# scheint schwach durch, am Rand etwas heller (wie mattes Glas).
FROST = (
    "radial-gradient(center 50% 45%, radius 80%, rgba(12,16,22,0.72) 0%, rgba(12,16,22,0.72) 60%, rgba(34,42,56,0.62) 100%),\n"
    "        linear-gradient(to bottom, rgba(255,255,255,0.025), rgba(255,255,255,0.0) 40%)"
)
FROST_RIM = "linear-gradient(to bottom, rgba(255,255,255,0.13), rgba(255,255,255,0.05) 30%, rgba(255,255,255,0.04) 80%, rgba(150,185,255,0.10))"

# Editorfenster: ein großes Licht über das ganze Fenster. Sichtbar ist es nur
# oben (Tabs, Werkzeugleiste), dort aber als Ausschnitt eines weichen Verlaufs,
# ohne harte Kanten. Die Werkzeugleiste blendet unten in die Codefläche über.
EDITOR_LIGHT = (
    "#010409,\n"
    "        radial-gradient(center 10% 0%, radius 70%, rgba(56,110,220,0.24) 0%, rgba(56,110,220,0.0) 100%),\n"
    "        radial-gradient(center 95% 0%, radius 60%, rgba(150,90,230,0.17) 0%, rgba(150,90,230,0.0) 100%)"
)
TOPBAR_FADE = "linear-gradient(to bottom, rgba(13,17,23,0.0) 0%, rgba(13,17,23,0.35) 55%, #0d1117 100%)"


def glass(r, tall=False, opaque=False, k=1.0):
    """CSS-Block für eine Glasfläche mit Eckradius r."""
    t = 0.35 if tall else 1.0
    a = lambda x: round(x * k, 3)
    if opaque:  # Popups sind eigene Fenster: durchsichtig sähe man den Desktop
        mid, edge = "rgba(22,27,35,0.97)", "rgba(44,52,66,0.97)"
    else:
        mid, edge = "rgba(16,21,28,0.50)", "rgba(70,84,108,0.40)"
    bg = [
        f"radial-gradient(center 50% 45%, radius 75%, {mid} 0%, {mid} 50%, {edge} 100%)",
        f"linear-gradient(from 0% 0% to 100% 100%, rgba(255,255,255,{a(0.07)}) 0%, rgba(255,255,255,0.0) {int(40 * t) if tall else 40}%)",
        f"linear-gradient(to bottom, rgba(255,255,255,{a(0.20)}), rgba(255,255,255,0.0) {max(2, int(8 * t))}%)",
        f"linear-gradient(to top, rgba(150,190,255,{a(0.10)}), rgba(150,190,255,0.0) {max(3, int(12 * t))}%)",
    ]
    rim = (f"linear-gradient(to bottom, rgba(255,255,255,{a(0.24)}), rgba(255,255,255,{a(0.07)}) {int(30 * t)}%, "
           f"rgba(255,255,255,{a(0.05)}) {100 - int(30 * t)}%, rgba(150,185,255,{a(0.18)}))")
    inset = max(3, r // 2)
    shadow = "rgba(0,0,0,0.50), 24, 0, 0, 8" if not opaque else "rgba(0,0,0,0.55), 22, 0, 0, 7"
    return (
        "    -fx-background-color:\n        " + ",\n        ".join(bg) + ";\n"
        f"    -fx-background-insets: 0;\n"
        f"    -fx-background-radius: {r};\n"
        f"    -fx-border-color: {rim},\n"
        f"        {spectrum(a(0.20), reverse=True)} transparent {spectrum(a(0.40))} transparent;\n"
        f"    -fx-border-width: 1, 1 0 1 0;\n"
        f"    -fx-border-insets: 0, 1 {inset} 1 {inset};\n"
        f"    -fx-border-radius: {r}, {r - 1};\n"
        f"    -fx-effect: dropshadow(gaussian, {shadow});"
    )


if __name__ == "__main__":
    print("/* Fensterlicht */\n" + WINDOW_LIGHT + "\n")
    print("/* Leiste waagerecht */\n" + glass(14) + "\n")
    print("/* Leiste senkrecht */\n" + glass(14, tall=True) + "\n")
    print("/* Menü */\n" + glass(12, tall=True, opaque=True, k=0.85) + "\n")
    print("/* Tooltip */\n" + glass(9, opaque=True, k=0.85))
