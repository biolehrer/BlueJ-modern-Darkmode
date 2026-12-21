"""Prüft die Theme-Dateien vor dem Installieren: python3 tools/check_css.py

- Klammern und Deklarationen
- cubic-bezier nur mit Werten 0..1 (JavaFX 23 wirft sonst einen Fehler)
- Anzahl der Werte bei -fx-*-insets/-radius/-width passt zur Anzahl der Farben
- Selektorlisten mit :hover/:focused/:pressed tragen den Zustand bei jedem
  Button-Selektor (sonst gilt der Stil dauerhaft, so kam das Blau in die
  Editor-Leiste)
- der Testergebnis-Balken bleibt grün/rot: .progress-bar > .bar nimmt nur
  -fx-accent, nie eine feste Farbe (sonst wäre er immer blau)
"""
import glob, re, sys

def top(s):
    d = 0; n = 1
    for c in s:
        d += c == '('; d -= c == ')'
        if c == ',' and d == 0: n += 1
    return n

ok = True
for f in sorted(glob.glob('theme/**/*.css', recursive=True)):
    s = re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S)
    errs = []
    if s.count('{') != s.count('}') or s.count('(') != s.count(')'): errs.append('Klammern')
    for m in re.findall(r'cubic-bezier\(([^)]*)\)', s):
        if not all(0 <= float(x) <= 1 for x in m.split(',')): errs.append(f'cubic-bezier({m})')
    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', s):
        for d in [x.strip() for x in body.split(';') if x.strip()]:
            if not re.match(r'^[-a-z]+\s*:', d): errs.append(f'Deklaration: {d[:60]}')
        for pre in ['background', 'border']:
            c = re.search(r'-fx-%s-color:([^;]*);' % pre, body)
            if not c: continue
            n = top(c.group(1))
            for key in ['insets', 'radius', 'width']:
                m = re.search(r'-fx-%s-%s:([^;]*);' % (pre, key), body)
                if m and top(m.group(1)) not in (1, n): errs.append(f'{sel.strip()[:50]}: -fx-{pre}-{key}')
        if re.search(r'\.progress-bar\s*>\s*\.bar', sel):
            m = re.search(r'-fx-background-color:([^;]*);', body)
            if m and m.group(1).strip() != '-fx-accent': errs.append('Fortschrittsbalken mit fester Farbe (Testergebnis-Balken)')
        parts = [x.strip() for x in sel.split(',')]
        for st in [':hover', ':focused', ':pressed']:
            if any(st in x for x in parts):
                bad = [x for x in parts if '> .button' in x and st not in x]
                if bad: errs.append(f'{st} fehlt bei: {", ".join(bad)}')
    print(f, 'ok' if not errs else errs)
    ok &= not errs
sys.exit(0 if ok else 1)
