"""Dunkle Version des BlueJ-Icons: python3 tools/dark_icon.py bluej.icns bluej-dark.icns

- Hintergrund: Theme-Dunkel mit dezentem blauen Licht oben links und violettem
  unten rechts, weiche helle Innenkante (oben am deutlichsten).
- Vogel: Originalfarben, auf 78 % verkleinert und mittig. Wie beim Notion-Icon
  liegt um die schwarze Kontur ein scharfer weißer Rand (6 px). Die schwarze Kontur
  wird dafür rundum geschlossen (im Original ist sie unten am Hals offen).
Erkennung: Hintergrund = vom Rand erreichbare hellgraue Fläche (das Gesicht ist
reinweiß und wird nicht erfasst); Restpixel am Kachelrand werden verworfen.
"""
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

src = Image.open(sys.argv[1]); src.load()
A = np.asarray(src.convert('RGBA')).astype(float)
RGB, AL = A[..., :3], A[..., 3]
H, W = AL.shape
mx, mn = RGB.max(-1), RGB.min(-1)

# Hintergrund (vom Rand erreichbare hellgraue Fläche)
light = (mx / 255 > 0.55) & (mx < 247) & ((mx - mn) / np.maximum(mx, 1) < 0.12) & (AL > 200)
bg = np.zeros_like(light); q = deque()
for y, x in [(int(H*.12), W//2), (int(H*.5), int(W*.14)), (int(H*.84), W//2), (int(H*.88), int(W*.2))]:
    if light[y, x]: bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny, nx = y+dy, x+dx
        if 0<=ny<H and 0<=nx<W and light[ny,nx] and not bg[ny,nx]: bg[ny,nx]=True; q.append((ny,nx))
inside = AL > 0
core = inside.copy()
for _ in range(6):
    c = core.copy()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)): c &= np.roll(np.roll(core,dy,0),dx,1)
    core = c
bird = core & ~bg
# Restpixel weg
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
# Kantenpixel (Mischung alter Hintergrund + Kontur): Anteil Kontur als Deckkraft
L = RGB.mean(-1); lbg = np.median(L[bg])
ring = np.zeros_like(bg)
for dy in range(-2,3):
    for dx in range(-2,3): ring |= np.roll(np.roll(bg,dy,0),dx,1)
ring &= bird & ((mx-mn)/np.maximum(mx,1) < 0.2)
bird_alpha = np.where(bird, 255.0, 0.0)
bird_alpha[ring] = np.clip(1 - L[ring]/lbg, 0, 1) * 255
bird_rgb = RGB.copy(); bird_rgb[ring] = 0
# Kontur-Nähe für Varianten
def near_bg(n):
    g = bg.copy()
    for _ in range(n):
        gg = g.copy()
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)): gg |= np.roll(np.roll(g,dy,0),dx,1)
        g = gg
    return g & bird
darkness = np.clip(1 - mx/190, 0, 1)

def background(kind):
    y, x = np.mgrid[0:H, 0:W].astype(float)
    if kind == 'licht':
        base=np.array([16,21,28.]); blue=np.array([56,110,220.]); vio=np.array([150,90,230.])
        d1=np.clip(1-np.hypot(x/W-.15,y/H-.05)/.85,0,1)**2; d2=np.clip(1-np.hypot(x/W-.95,y/H-1)/.8,0,1)**2
        col=base+d1[...,None]*.30*(blue-base)+d2[...,None]*.22*(vio-base)
    elif kind == 'neutral':
        t=(y/H)[...,None]; col=np.array([26,26,28.])*(1-t)+np.array([19,19,21.])*t
    elif kind == 'navy':
        t=(y/H)[...,None]; col=np.array([22,34,58.])*(1-t)+np.array([10,16,30.])*t
    # weiche Innenkante
    dist=np.zeros((H,W)); cur=inside.copy()
    for d in range(1,10):
        nxt=cur.copy()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)): nxt&=np.roll(np.roll(cur,dy,0),dx,1)
        dist[cur&~nxt]=d; cur=nxt
    dist[cur]=10
    s=(0.07+0.11*np.clip(1-y/H*1.6,0,1))*np.exp(-(dist-1)/2.2)
    col=col+s[...,None]*(255-col)
    return Image.fromarray(np.dstack([np.clip(col,0,255),AL]).astype(np.uint8),'RGBA')

def bird_layer(contour, tint):
    rgb = bird_rgb.copy(); a = bird_alpha.copy()
    if contour == 'weiss':
        n = near_bg(6); rgb[n] = rgb[n] + darkness[n][:,None]*(np.array([235,241,247.])-rgb[n])*0.95
        rgb[ring] = 235
    elif contour == 'duenn':
        n = near_bg(2); rgb[n] = rgb[n] + darkness[n][:,None]*(np.array([225,232,240.])-rgb[n])*0.9
        rgb[ring] = 225
    if tint == 'hell':        # einfarbig hell (wie getönte macOS-Icons)
        lum = rgb.mean(-1, keepdims=True)/255
        rgb = 70 + lum*(np.array([236,240,246.])-70)
    elif tint == 'blau':
        lum = rgb.mean(-1, keepdims=True)/255
        rgb = np.array([20,40,80.]) + lum*(np.array([190,215,255.])-np.array([20,40,80.]))
    return Image.fromarray(np.dstack([np.clip(rgb,0,255), a]).astype(np.uint8),'RGBA')

ys, xs = np.nonzero(bird); BOX=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
def compose(bgkind, contour='schwarz', tint=None, scale=0.82, glow=0.0, sticker=0):
    back = background(bgkind)
    piece = bird_layer(contour, tint).crop(BOX)
    nw, nh = round(piece.width*scale), round(piece.height*scale)
    piece = piece.resize((nw,nh), Image.LANCZOS)
    cy=(BOX[1]+BOX[3])/2; cy=cy+(H/2-cy)*.5
    pos=(round(W/2-nw/2), round(cy-nh/2))
    m = Image.new('L',(W,H),0); m.paste(piece.getchannel('A'),pos)
    if sticker:
        st = m.filter(ImageFilter.MaxFilter(sticker*2+1)).filter(ImageFilter.GaussianBlur(0.8))
        w_ = Image.new('RGBA',(W,H),(232,238,245,255)); w_.putalpha(st); back.alpha_composite(w_)
    if glow:
        g = np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype(float)/255*glow
        b = np.asarray(back).astype(float); b[...,:3]+=g[...,None]*(255-b[...,:3])
        back = Image.fromarray(b.astype(np.uint8),'RGBA')
    back.alpha_composite(piece, pos)
    return back

def notion2(band=4, line=3, scale=0.78):
    back = background('licht')
    piece = bird_layer('schwarz', None).crop(BOX)
    nw, nh = round(piece.width*scale), round(piece.height*scale)
    piece = piece.resize((nw,nh), Image.LANCZOS)
    cy=(BOX[1]+BOX[3])/2; cy=cy+(H/2-cy)*.5
    pos=(round(W/2-nw/2), round(cy-nh/2))
    m = Image.new('L',(W,H),0); m.paste(piece.getchannel('A'),pos)
    big = m.resize((W*4,H*4), Image.LANCZOS).point(lambda v: 255 if v>110 else 0)
    # weißer Rand außen
    outer = big.filter(ImageFilter.MaxFilter(band*4*2+1)).filter(ImageFilter.GaussianBlur(2)).resize((W,H), Image.LANCZOS)
    # geschlossene schwarze Kontur innen entlang der ganzen Form
    inner = big.filter(ImageFilter.MinFilter(line*4*2+1))
    ring = Image.fromarray(((np.asarray(big)>0)&~(np.asarray(inner)>0)).astype(np.uint8)*255,'L')
    ring = ring.filter(ImageFilter.GaussianBlur(1.5)).resize((W,H), Image.LANCZOS)
    wb = Image.new('RGBA',(W,H),(238,241,245,255)); wb.putalpha(outer); back.alpha_composite(wb)
    back.alpha_composite(piece, pos)
    bl = Image.new('RGBA',(W,H),(0,0,0,255)); bl.putalpha(ring); back.alpha_composite(bl)
    return back


if __name__ == '__main__':
    icon = notion2(band=6, line=3, scale=0.78)
    dst = sys.argv[2]
    if dst.endswith('.icns'):
        icon.save(dst, sizes=[(16,16),(32,32),(64,64),(128,128),(256,256)])
    else:
        icon.save(dst)
