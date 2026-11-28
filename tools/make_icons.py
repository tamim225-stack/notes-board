"""Draws the Notes app icons from the board's own pictures: a yellow sticky note
with its pin on a square of cork.

Run from the project folder:   python tools/make_icons.py      (needs Pillow)
Writes icons/icon-192.png, icons/icon-512.png (rounded corners),
icons/maskable-512.png (full square with a safe margin, for Android's round/squircle
masks) and icons/apple-touch-icon.png (180 px square; iPhone rounds it itself).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
cork = Image.open(ROOT / "assets" / "cork.jpg").convert("RGBA")
note = Image.open(ROOT / "assets" / "note-butter-0.webp").convert("RGBA")


def cork_square(size):
    """A square of cork, cropped from the middle of the photo."""
    side = min(cork.size)
    left, top = (cork.width - side) // 2, (cork.height - side) // 2
    return cork.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)


def icon(size, note_share, rounded):
    img = cork_square(size)
    # the note, centred, with a soft shadow so it lifts off the cork
    w = int(size * note_share)
    h = int(w * note.height / note.width)
    n = note.resize((w, h), Image.LANCZOS)
    x, y = (size - w) // 2, (size - h) // 2 + int(size * 0.02)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    alpha = n.split()[3].point(lambda a: int(a * 0.45))
    shadow.paste((40, 20, 0, 255), (x + size // 64, y + size // 40), alpha)
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(size / 60)))
    img.alpha_composite(n, (x, y))
    if rounded:
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.22), fill=255)
        img.putalpha(mask)
    return img


out = ROOT / "icons"
out.mkdir(exist_ok=True)
def save(img, name):
    # 256 colours is plenty for an icon and makes the cork-textured PNG several times smaller
    img.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(out / name, optimize=True)


save(icon(192, 0.70, True), "icon-192.png")
save(icon(512, 0.70, True), "icon-512.png")
save(icon(512, 0.56, False), "maskable-512.png")   # stays inside the 80% safe zone
save(icon(180, 0.70, False), "apple-touch-icon.png")
for p in sorted(out.iterdir()):
    print(p.name, p.stat().st_size)
