"""Dunkle Version des BlueJ-Icons: python3 tools/dark_icon.py bluej.icns bluej-dark.icns

Nur der hellgraue Hintergrund wird ersetzt (Fläche, die vom Rand aus erreichbar
ist, ohne die schwarze Kontur des Vogels zu überschreiten). Die äußere Kontur
des Vogels wird weiß, damit sie auf Dunkel sichtbar bleibt; sonst bleibt der
Vogel unverändert. Neuer Hintergrund: neutral fast schwarz wie die dunklen macOS-Icons
(Notion & Co.), mit einer weichen hellen Kante, oben am deutlichsten.
Kantenpixel (Hintergrund gemischt mit schwarzer Kontur) werden neu gemischt,
damit kein heller Saum bleibt.
"""
import sys
GROW = 6     # so weit (px bei 256) wird die schwarze Kontur vom Rand her weiß
SCALE = 0.82 # Größe des Vogels gegenüber dem Original
from collections import deque
import numpy as np
from PIL import Image

def dark_background(w, h):
    """Neutral fast schwarz wie die dunklen macOS-Icons (Notion & Co.),
    oben minimal heller."""
    y = np.mgrid[0:h, 0:w][0].astype(float) / h
    top, bottom = np.array([26, 26, 28], float), np.array([19, 19, 21], float)
    return top[None, None, :] * (1 - y[..., None]) + bottom[None, None, :] * y[..., None]

def soft_edge(alpha, h, w):
    """Weiche helle Kante innen an der Kachel: oben deutlich, zu den Seiten und
    nach unten schwächer. Gibt je Pixel den Aufhellungsanteil zurück."""
    inside = alpha > 0
    dist = np.zeros(alpha.shape, float); cur = inside.copy()
    for d in range(1, 10):
        nxt = cur.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt &= np.roll(np.roll(cur, dy, 0), dx, 1)
        dist[cur & ~nxt] = d
        cur = nxt
    dist[cur] = 10
    y = np.mgrid[0:h, 0:w][0].astype(float) / h
    strength = 0.07 + 0.11 * np.clip(1 - y * 1.6, 0, 1)      # oben bis 0,18, unten 0,07
    return np.where(inside, strength * np.exp(-(dist - 1) / 2.2), 0.0)

def convert(im):
    a = np.asarray(im.convert('RGBA')).astype(float)
    rgb, alpha = a[..., :3], a[..., 3]
    h, w = alpha.shape
    mx, mn = rgb.max(-1), rgb.min(-1)
    # Hintergrund ist hellgrau (ca. 205-240), das Gesicht reinweiß (255)
    light = (mx / 255 > 0.55) & (mx < 247) & ((mx - mn) / np.maximum(mx, 1) < 0.12) & (alpha > 200)
    # Fluten vom Rand der Fläche aus
    seen = np.zeros_like(light)
    q = deque()
    for (yy, xx) in [(int(h * 0.12), w // 2), (int(h * 0.5), int(w * 0.14)), (int(h * 0.84), int(w * 0.5)), (int(h * 0.88), int(w * 0.2))]:
        if light[yy, xx]: q.append((yy, xx)); seen[yy, xx] = True
    while q:
        yy, xx = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = yy + dy, xx + dx
            if 0 <= ny < h and 0 <= nx < w and light[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True; q.append((ny, nx))
    bg = seen
    # Referenzhelligkeit des alten Hintergrunds (lokal glatt)
    L = rgb.mean(-1)
    lbg = np.median(L[bg])
    new_bg = dark_background(w, h)
    out = rgb.copy()
    out[bg] = new_bg[bg]
    # Saum: Pixel neben dem Hintergrund, die Mischungen aus Hintergrund und Kontur sind
    ring = np.zeros_like(bg)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            ring |= np.roll(np.roll(bg, dy, 0), dx, 1)
    ring &= ~bg & (alpha > 0) & ((mx - mn) / np.maximum(mx, 1) < 0.2)
    t = np.clip(1 - L / lbg, 0, 1)          # Anteil Kontur (schwarz)
    out[ring] = ((1 - t[ring])[:, None] * new_bg[ring])
    # Äußere Kontur weiß: schwarze Pixel bis GROW px neben dem Hintergrund werden
    # zu Weiß (Schnabel und Augenstreifen bleiben innen schwarz). Mischpixel
    # (schwarz mit Hintergrund oder Fläche) werden anteilig aufgehellt.
    near = bg.copy()
    grow = bg.copy()
    for _ in range(GROW):
        g = grow.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g |= np.roll(np.roll(grow, dy, 0), dx, 1)
        grow = g
    near = grow & ~bg & (alpha > 0)
    white = np.array([235, 241, 247], float)
    dark = np.clip(1 - rgb.max(-1) / 190, 0, 1)        # 1 = schwarz, 0 = blau/weiß
    out[near] = out[near] + dark[near][:, None] * (white - out[near]) * 0.95
    # Lichtkante oben (innerhalb der Fläche)
    inside = alpha > 200
    top = np.zeros_like(inside)
    for k in range(1, 4):
        top |= inside & ~np.roll(inside, k, 0)
    top &= (np.arange(h)[:, None] < h * 0.5)
    # Vogel verkleinern: Hintergrund-Ebene (dunkel + Lichtkante) und Vogel-Ebene
    # trennen, den Vogel um die Mitte seines Rahmens skalieren und mittig setzen.
    inside = alpha > 0
    core = inside.copy()
    for _ in range(6):          # Abstand zur Kachelkante: dort ist kein Vogel
        c = core.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c &= np.roll(np.roll(core, dy, 0), dx, 1)
        core = c
    bird = core & ~bg
    # nur große zusammenhängende Flächen (der Vogel), keine Restpixel am Rand
    lab = np.zeros(bird.shape, int); keep = np.zeros_like(bird); n = 0
    for sy, sx in zip(*np.nonzero(bird)):
        if lab[sy, sx]: continue
        n += 1; comp = [(sy, sx)]; lab[sy, sx] = n; q = deque(comp)
        while q:
            yy, xx = q.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < h and 0 <= nx < w and bird[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = n; q.append((ny, nx)); comp.append((ny, nx))
        if len(comp) > 200:
            for yy, xx in comp: keep[yy, xx] = True
    bird = keep
    back = new_bg.copy()
    edge = soft_edge(alpha, h, w)
    back = back + edge[..., None] * (np.array([255, 255, 255]) - back)
    back_img = Image.fromarray(np.dstack([np.clip(back, 0, 255), alpha]).astype(np.uint8), 'RGBA')
    bird_rgba = np.dstack([np.clip(out, 0, 255), np.where(bird, alpha, 0)]).astype(np.uint8)
    bird_img = Image.fromarray(bird_rgba, 'RGBA')
    ys, xs = np.nonzero(bird)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    piece = bird_img.crop(box)
    nw, nh = round(piece.width * SCALE), round(piece.height * SCALE)
    piece = piece.resize((nw, nh), Image.LANCZOS)
    cx = (box[0] + box[2]) / 2 * 0 + w / 2          # waagerecht in die Mitte
    cy = (box[1] + box[3]) / 2                      # senkrecht wie im Original
    cy = cy + (h / 2 - cy) * 0.5                    # halb zur Mitte hin
    back_img.alpha_composite(piece, (round(cx - nw / 2), round(cy - nh / 2)))
    return back_img

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    im = Image.open(src); im.load()
    dark = convert(im)
    if dst.endswith('.icns'):
        dark.save(dst, sizes=[(16,16),(32,32),(64,64),(128,128),(256,256)])
    else:
        dark.save(dst)
