"""Dunkle Version des BlueJ-Icons: python3 tools/dark_icon.py bluej.icns bluej-dark.icns

Nur der hellgraue Hintergrund wird ersetzt (Fläche, die vom Rand aus erreichbar
ist, ohne die schwarze Kontur des Vogels zu überschreiten). Die äußere Kontur
des Vogels wird zu einer sanften hellgrauen Kante mit zartem Schein, damit sie
auf Dunkel sichtbar bleibt; sonst bleibt der
Vogel unverändert. Neuer Hintergrund: Theme-Dunkel mit dezentem blauen Licht oben
links und violettem unten rechts, feine Lichtkante oben.
Kantenpixel (Hintergrund gemischt mit schwarzer Kontur) werden neu gemischt,
damit kein heller Saum bleibt.
"""
import sys
GROW = 6     # so weit (px bei 256) wird die schwarze Kontur vom Rand her weiß
SCALE = 0.82 # Größe des Vogels gegenüber dem Original
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

def dark_background(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    base = np.array([16, 21, 28], float)
    blue = np.array([56, 110, 220], float); violet = np.array([150, 90, 230], float)
    d1 = np.clip(1 - np.hypot(x / w - 0.15, y / h - 0.05) / 0.85, 0, 1) ** 2
    d2 = np.clip(1 - np.hypot(x / w - 0.95, y / h - 1.0) / 0.80, 0, 1) ** 2
    col = base + d1[..., None] * 0.30 * (blue - base) + d2[..., None] * 0.22 * (violet - base)
    return col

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
    # sanfte Kante: hellgrau statt reinweiß, Übergang leicht weichgezeichnet
    soft = np.array([206, 214, 224], float)
    dark = np.clip(1 - rgb.max(-1) / 190, 0, 1)        # 1 = schwarz, 0 = blau/weiß
    k = np.where(near, dark, 0.0)
    k_img = Image.fromarray((k * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.9))
    k = np.maximum(np.asarray(k_img).astype(float) / 255, k * 0.6) * near
    out[near] = out[near] + (k[near] * 0.85)[:, None] * (soft - out[near])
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
    back[top] = back[top] * 0.72 + np.array([200, 215, 255]) * 0.28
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
    pos = (round(cx - nw / 2), round(cy - nh / 2))
    # zarter heller Schein um den Vogel (weiche Kante nach außen)
    glow = Image.new('L', (w, h), 0)
    glow.paste(piece.getchannel('A'), pos)
    glow = glow.filter(ImageFilter.GaussianBlur(3))
    g = np.asarray(glow).astype(float) / 255 * 0.10
    b = np.asarray(back_img).astype(float)
    b[..., :3] = b[..., :3] + g[..., None] * (255 - b[..., :3])
    back_img = Image.fromarray(b.astype(np.uint8), 'RGBA')
    back_img.alpha_composite(piece, pos)
    return back_img

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    im = Image.open(src); im.load()
    dark = convert(im)
    if dst.endswith('.icns'):
        dark.save(dst, sizes=[(16,16),(32,32),(64,64),(128,128),(256,256)])
    else:
        dark.save(dst)
