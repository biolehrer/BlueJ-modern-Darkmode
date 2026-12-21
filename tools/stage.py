"""Put a screenshot or a demo GIF on the README "stage": a rounded card with the
theme's blue-violet gradient, even padding and a soft shadow under the window.

    python3 tools/stage.py png  capture.png  screenshots/editor.png
    python3 tools/stage.py gif  capture.gif  screenshots/demo.gif

Input: a macOS window capture (transparent corners are fine) or a GIF of one,
for example from Gifski. The GIF mode needs numpy and ffmpeg. It also removes the
colour noise that GIF tools add to every frame, which makes the result much smaller.
Requires Pillow.
"""
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

PAD = 0.075        # padding as a share of the window width
RADIUS = 28        # corner radius of the stage
WIN_RADIUS = 12    # corner radius of the window (shape of the shadow)
KEY = (255, 0, 255)


def backdrop(w, h):
    """Gradient with faint blue and violet light, drawn at quarter size."""
    qw, qh = max(w // 4, 1), max(h // 4, 1)
    top, bottom = (24, 33, 58), (27, 20, 44)
    base = Image.new("RGB", (1, qh))
    for y in range(qh):
        t = y / max(qh - 1, 1)
        base.putpixel((0, y), tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    base = base.resize((qw, qh))
    glow = Image.new("RGB", (qw, qh), (0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((-qw * 0.15, -qh * 0.35, qw * 0.45, qh * 0.45), fill=(30, 58, 110))
    d.ellipse((qw * 0.6, qh * 0.55, qw * 1.2, qh * 1.35), fill=(62, 38, 104))
    glow = glow.filter(ImageFilter.GaussianBlur(qw * 0.09))
    base = ImageChops.screen(base, glow.point(lambda v: round(v * 0.7)))
    return base.resize((w, h), Image.BICUBIC)


def stage_for(win_w, win_h):
    """Background with shadow, the stage's rounded mask and the window offset."""
    pad = round(win_w * PAD)
    W, H = win_w + 2 * pad, win_h + 2 * pad
    bg = backdrop(W, H).convert("RGBA")

    sh = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(sh).rounded_rectangle(
        (pad // 4, (pad + win_h * 0.025) // 4, (pad + win_w) // 4, (pad + win_h * 1.03) // 4),
        radius=WIN_RADIUS // 4, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(win_w * 0.012)).resize((W, H), Image.BICUBIC)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    shadow.putalpha(sh)
    bg = Image.alpha_composite(bg, shadow)

    mask = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * 2 - 1, H * 2 - 1), radius=RADIUS * 2, fill=255)
    return bg, mask.resize((W, H), Image.LANCZOS), pad


def stage_png(src, dst):
    win = Image.open(src).convert("RGBA")
    bg, mask, pad = stage_for(*win.size)
    bg.alpha_composite(win, (pad, pad))
    bg.putalpha(mask)
    bg.save(dst)
    print(dst, bg.size)


def stage_gif(src, dst):
    import numpy as np

    gif = Image.open(src)
    bg, mask, pad = stage_for(*gif.size)
    hard = mask.point(lambda v: 255 if v >= 128 else 0)
    key = Image.new("RGBA", bg.size, KEY + (255,))
    durations = set()
    tmp = tempfile.mkdtemp()
    try:
        ref = None
        for i in range(gif.n_frames):
            gif.seek(i)
            durations.add(gif.info.get("duration", 50))
            cur = np.asarray(gif.convert("RGBA"), dtype=np.int16)
            if ref is None:
                ref = cur.copy()
            else:
                # keep the previous pixel unless it really changed (removes dithering noise)
                changed = np.abs(cur - ref).max(axis=2) > 24
                grown = changed.copy()
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        grown |= np.roll(np.roll(changed, dy, 0), dx, 1)
                ref[grown] = cur[grown]
            out = bg.copy()
            out.alpha_composite(Image.fromarray(ref.astype(np.uint8), "RGBA"), (pad, pad))
            Image.composite(out, key, hard).convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"))

        fps = 1000 / (sorted(durations)[len(durations) // 2] or 50)
        keyed = os.path.join(tmp, "keyed.gif")
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-framerate", f"{fps:g}", "-i", os.path.join(tmp, "f%04d.png"),
            "-vf", "split[a][b];[a]palettegen=stats_mode=diff:reserve_transparent=0[p];"
                   "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
            "-loop", "0", keyed], check=True)
        make_key_transparent(keyed, dst)
    finally:
        shutil.rmtree(tmp)
    print(dst, bg.size, gif.n_frames, "frames")


def make_key_transparent(src, dst):
    """Turn the magenta corners of the first frame transparent. Later frames from
    ffmpeg only redraw small rectangles and keep the canvas, so the corners stay clear."""
    data = bytearray(open(src, "rb").read())
    packed = data[10]
    gct_size = 3 * 2 ** ((packed & 7) + 1) if packed & 0x80 else 0
    pos = 13 + gct_size

    def key_of(table):
        return min(range(len(table) // 3),
                   key=lambda i: sum((table[3 * i + c] - KEY[c]) ** 2 for c in range(3)))

    def skip(p):
        while data[p]:
            p += data[p] + 1
        return p + 1

    gce = None
    while data[pos] != 0x3B:
        if data[pos] == 0x21:
            if data[pos + 1] == 0xF9:
                gce = pos
            pos = skip(pos + 2)
        elif data[pos] == 0x2C:
            flags = data[pos + 9]
            pos += 10
            table = data[13:13 + gct_size]
            if flags & 0x80:
                size = 3 * 2 ** ((flags & 7) + 1)
                table = data[pos:pos + size]
                pos += size
            # first frame: disposal 1 (keep), transparency on, key colour transparent
            data[gce + 3] = (data[gce + 3] & ~0x1C) | (1 << 2) | 0x01
            data[gce + 6] = key_of(table)
            break
        else:
            raise SystemExit(f"unexpected GIF block {data[pos]:#x}")
    open(dst, "wb").write(data)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("png", "gif"):
        raise SystemExit(__doc__)
    (stage_png if sys.argv[1] == "png" else stage_gif)(sys.argv[2], sys.argv[3])
