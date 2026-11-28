"""One-time helper: takes the single-file notes board and moves its built-in pictures
(cork board, wood board, the six sticky-note photos) out into assets/ as WebP files.

Why: pictures stored inside the HTML as base64 are ~33% bigger, can't be cached on their
own and make the page slower to open. Separate files load in parallel and are kept by the
offline service worker.

Run from the project folder:   python tools/extract_assets.py <path to single-file index.html>
Writes index.html (with links to the files) and assets/*.webp. Needs Pillow.
"""
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]).read_text(encoding="utf-8")
DATA = r"data:image/(?:jpeg|webp|png);base64,([A-Za-z0-9+/=]+)"


def save_raw(b64, name):
    """Keep the original file as is (used when WebP would come out bigger)."""
    (ROOT / "assets" / name).write_bytes(base64.b64decode(b64))
    return "assets/" + name


def save_webp(b64, name, quality=82):
    im = Image.open(io.BytesIO(base64.b64decode(b64)))
    im.save(ROOT / "assets" / name, "WEBP", quality=quality, method=6)
    return "assets/" + name


# 1) cork background on <body>
m = re.search(r"background-image:url\(" + DATA + r"\)", src)
src = src.replace(m.group(0), "background-image:url(" + save_raw(m.group(1), "cork.jpg") + ")")  # WebP was larger here

# 2) the six sticky-note photos: .sticky[data-c="mint"].v0::before{...}
for c, v, b64 in re.findall(r'\.sticky\[data-c="(\w+)"\]\.v(\d)::before\{background-image:url\(' + DATA + r"\)\}", src):
    src = src.replace(b64, "@@")  # placeholder, replaced below
    src = src.replace("data:image/webp;base64,@@", save_raw(b64, f"note-{c}-{v}.webp"), 1)  # already WebP: keep as is

# 3) wood board picture used from the Customize menu
m = re.search(r"const WOOD_IMG = '" + DATA + "';", src)
src = src.replace(m.group(0), "const WOOD_IMG = '" + save_webp(m.group(1), "wood.webp") + "';")

assert "base64," not in src, "a picture was left inside the HTML"
(ROOT / "index.html").write_text(src, encoding="utf-8", newline="\n")
for p in sorted((ROOT / "assets").iterdir()):
    print(p.name, p.stat().st_size)
print("index.html", (ROOT / "index.html").stat().st_size)
