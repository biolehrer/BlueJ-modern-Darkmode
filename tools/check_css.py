"""Checks the theme files before installing: python3 tools/check_css.py

BlueJ silently ignores broken CSS, so this catches mistakes early:
- balanced braces and valid declarations
- cubic-bezier only with values 0..1 (JavaFX 23 throws an error otherwise)
- number of values in -fx-*-insets/-radius/-width matches the number of colors
- selector lists with :hover/:focused/:pressed carry the state on every
  button selector (otherwise the style applies permanently)
- the test results bar stays green/red: .progress-bar > .bar only uses
  -fx-accent, never a fixed color (otherwise it would always be blue)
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
    if s.count('{') != s.count('}') or s.count('(') != s.count(')'): errs.append('unbalanced braces')
    for m in re.findall(r'cubic-bezier\(([^)]*)\)', s):
        if not all(0 <= float(x) <= 1 for x in m.split(',')): errs.append(f'cubic-bezier({m})')
    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', s):
        for d in [x.strip() for x in body.split(';') if x.strip()]:
            if not re.match(r'^[-a-z]+\s*:', d): errs.append(f'declaration: {d[:60]}')
        for pre in ['background', 'border']:
            c = re.search(r'-fx-%s-color:([^;]*);' % pre, body)
            if not c: continue
            n = top(c.group(1))
            for key in ['insets', 'radius', 'width']:
                m = re.search(r'-fx-%s-%s:([^;]*);' % (pre, key), body)
                if m and top(m.group(1)) not in (1, n): errs.append(f'{sel.strip()[:50]}: -fx-{pre}-{key}')
        if re.search(r'\.progress-bar\s*>\s*\.bar', sel):
            m = re.search(r'-fx-background-color:([^;]*);', body)
            if m and m.group(1).strip() != '-fx-accent': errs.append('progress bar with a fixed color (test results bar)')
        parts = [x.strip() for x in sel.split(',')]
        for st in [':hover', ':focused', ':pressed']:
            if any(st in x for x in parts):
                bad = [x for x in parts if '> .button' in x and st not in x]
                if bad: errs.append(f'{st} missing on: {", ".join(bad)}')
    print(f, 'ok' if not errs else errs)
    ok &= not errs
sys.exit(0 if ok else 1)
