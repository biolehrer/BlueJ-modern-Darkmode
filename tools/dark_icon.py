"""Dark version of the BlueJ icon.

    python3 tools/dark_icon.py bluej.icns theme/icon/bluej-dark.icns
    python3 tools/dark_icon.py bluej.icns theme/icon/bluej-dark.ico

- Background: the theme's dark tone with a subtle blue light at the top left,
  a violet light at the bottom right and a soft bright inner edge (strongest
  at the top).
- Bird: original colors, scaled to 78 % and centered. Like the Notion icon, a
  crisp white band (6 px) runs around the black outline, and the outline is
  closed all the way around (the original leaves it open at the neck).
Everything is computed at 1024 px from a smoothed silhouette with a signed
distance field, so the outline and band have clean, round edges, even at the
tip of the beak.
Detection: background = light gray area reachable from the tile edge (the face
is pure white and is not included); small leftover specks are discarded.
"""
import sys
from collections import deque
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter

src = Image.open(sys.argv[1]); src.load()
A = np.asarray(src.convert('RGBA')).astype(float)
RGB, AL = A[..., :3], A[..., 3]
H, W = AL.shape
mx, mn = RGB.max(-1), RGB.min(-1)

# --- find the background: light gray area reachable from the tile edge ------
light = (mx / 255 > 0.55) & (mx < 247) & ((mx - mn) / np.maximum(mx, 1) < 0.12) & (AL > 200)
bg = np.zeros_like(light); q = deque()
for y, x in [(int(H*.12), W//2), (int(H*.5), int(W*.14)), (int(H*.84), W//2), (int(H*.88), int(W*.2))]:
    if light[y, x]: bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny, nx = y+dy, x+dx
        if 0<=ny<H and 0<=nx<W and light[ny,nx] and not bg[ny,nx]: bg[ny,nx]=True; q.append((ny,nx))
core = AL > 0
for _ in range(6):                      # shrink away the tile's outer edge
    c = core.copy()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)): c &= np.roll(np.roll(core,dy,0),dx,1)
    core = c
bird = core & ~bg

# --- drop small leftover specks ----------------------------------------------
lab = np.zeros(bird.shape, bool); keep = np.zeros_like(bird)
for sy, sx in zip(*np.nonzero(bird)):
    if lab[sy,sx]: continue
    comp=[(sy,sx)]; lab[sy,sx]=True; q=deque(comp)
    while q:
        y,x=q.popleft()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                ny,nx=y+dy,x+dx
                if 0<=ny<H and 0<=nx<W and bird[ny,nx] and not lab[ny,nx]: lab[ny,nx]=True; q.append((ny,nx)); comp.append((ny,nx))
    if len(comp)>200:
        for y,x in comp: keep[y,x]=True
bird = keep

# --- edge pixels (old background mixed with outline): outline share as alpha --
L = RGB.mean(-1); lbg = np.median(L[bg])
ring = np.zeros_like(bg)
for dy in range(-2,3):
    for dx in range(-2,3): ring |= np.roll(np.roll(bg,dy,0),dx,1)
ring &= bird & ((mx-mn)/np.maximum(mx,1) < 0.2)
bird_alpha = np.where(bird, 255.0, 0.0)
bird_alpha[ring] = np.clip(1 - L[ring]/lbg, 0, 1) * 255
bird_rgb = RGB.copy(); bird_rgb[ring] = 0
BIRD = Image.fromarray(np.dstack([np.clip(bird_rgb,0,255), bird_alpha]).astype(np.uint8),'RGBA')
ys, xs = np.nonzero(bird); BOX = (xs.min(), ys.min(), xs.max()+1, ys.max()+1)


def background(S):
    """Dark tile with blue and violet light and a soft inner edge, S x S."""
    al = np.asarray(Image.fromarray(AL.astype(np.uint8), 'L').resize((S, S), Image.LANCZOS)).astype(float)
    y, x = np.mgrid[0:S, 0:S].astype(float)
    base=np.array([16,21,28.]); blue=np.array([56,110,220.]); vio=np.array([150,90,230.])
    d1=np.clip(1-np.hypot(x/S-.15,y/S-.05)/.85,0,1)**2; d2=np.clip(1-np.hypot(x/S-.95,y/S-1)/.8,0,1)**2
    col=base+d1[...,None]*.30*(blue-base)+d2[...,None]*.22*(vio-base)
    dist = edt(al > 127) / (S / 256)                 # distance to the tile edge, in 256 px units
    s = (0.07 + 0.11 * np.clip(1 - y / S * 1.6, 0, 1)) * np.exp(-np.maximum(dist - 1, 0) / 2.2)
    s = np.where(al > 127, s, 0)                     # only inside the tile
    col = col + s[..., None] * (255 - col)
    # outside the tile there is only the original's drop shadow: make it black, not light
    col = np.where((al > 127)[..., None], col, 0)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), al]).astype(np.uint8), 'RGBA')


def dark_icon(band=6, line=3, scale=0.78, S=1024):
    f = S / 256
    back = background(S)
    piece = BIRD.crop(BOX)
    nw, nh = round(piece.width * scale * f), round(piece.height * scale * f)
    piece = piece.resize((nw, nh), Image.LANCZOS)
    cy = (BOX[1] + BOX[3]) / 2; cy = cy + (H / 2 - cy) * .5
    pos = (round(S / 2 - nw / 2), round(cy * f - nh / 2))
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0)); canvas.alpha_composite(piece, pos)
    # smoothed silhouette (low threshold keeps the thin tip of the beak)
    a = gaussian_filter(np.asarray(canvas.getchannel('A')).astype(float) / 255, 1.4 * f)
    M = a > 0.35
    d_in = edt(M); d_out = edt(~M)                  # distances in pixels (at S)
    sd = np.where(M, -d_in, d_out)                  # signed: negative inside
    lw, bw = line * f * scale / 0.78, band * f
    ring = np.clip(0.5 - (np.abs(sd + lw / 2) - lw / 2), 0, 1)        # black outline inside
    outer = np.clip(0.5 - (sd - bw), 0, 1)                            # silhouette + white band
    wb = Image.new('RGBA', (S, S), (238, 241, 245, 255)); wb.putalpha(Image.fromarray((outer * 255).astype(np.uint8), 'L'))
    back.alpha_composite(wb)
    # bird only inside the smooth silhouette
    fill = np.clip(0.5 - sd, 0, 1)
    c = np.asarray(canvas).astype(float); c[..., 3] = fill * 255
    back.alpha_composite(Image.fromarray(c.astype(np.uint8), 'RGBA'))
    bl = Image.new('RGBA', (S, S), (0, 0, 0, 255)); bl.putalpha(Image.fromarray((ring * 255).astype(np.uint8), 'L'))
    back.alpha_composite(bl)
    return back


if __name__ == '__main__':
    icon = dark_icon()
    dst = sys.argv[2]
    if dst.endswith('.icns'):       # macOS
        icon.save(dst, sizes=[(16,16),(32,32),(64,64),(128,128),(256,256),(512,512),(1024,1024)])
    elif dst.endswith('.ico'):      # Windows
        icon.save(dst, sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
    else:
        icon.save(dst)
