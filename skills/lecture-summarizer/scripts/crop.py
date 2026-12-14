"""Crop figures out of lecture slides.

Usage:
    python -I crop.py inspect WORKDIR KEY PAGES     e.g. inspect work L3 17,18
        -> WORKDIR/inspect/<key>_p<n>.png : one slide at 1400px with a 0.05 grid and labels,
           for reading precise crop fractions.

    python -I crop.py cut WORKDIR spec.json
        spec.json = {"name": ["KEY", page, [x0, y0, x1, y1]], ...}
        coordinates are fractions of the page (0..1, origin top-left).
        -> WORKDIR/crops/<name>.jpg (150 dpi, max 1200px, q80)
        -> WORKDIR/sheets/crops_<k>.png review sheets (20 crops each, labelled)

Re-running `cut` overwrites crops in place, so fix the spec and run it again.
"""
import io, json, os, sys

try:
    import pymupdf as fitz
except ImportError:
    import fitz
from PIL import Image, ImageDraw


def load(work):
    with open(os.path.join(work, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def inspect(work, key, pages):
    m = load(work)
    doc = fitz.open(m[key]["path"])
    out = os.path.join(work, "inspect")
    os.makedirs(out, exist_ok=True)
    for p in pages:
        pg = doc[p - 1]
        z = 1400 / pg.rect.width
        im = Image.open(io.BytesIO(pg.get_pixmap(matrix=fitz.Matrix(z, z)).tobytes("png"))).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        w, h = im.size
        for i in range(1, 20):
            major = i % 2 == 0
            col = (220, 40, 40, 150) if major else (40, 120, 220, 70)
            x, y = int(w * i / 20), int(h * i / 20)
            d.line([x, 0, x, h], fill=col, width=1)
            d.line([0, y, w, y], fill=col, width=1)
            if major:
                d.text((x + 2, 2), f".{i // 2}", fill=(220, 40, 40, 255))
                d.text((2, y + 2), f".{i // 2}", fill=(220, 40, 40, 255))
        fn = os.path.join(out, f"{key}_p{p}.png")
        im.save(fn)
        print(fn)


def cut(work, spec_path):
    m = load(work)
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    docs = {k: fitz.open(v["path"]) for k, v in m.items()}
    out = os.path.join(work, "crops")
    os.makedirs(out, exist_ok=True)
    thumbs = []
    for name, (key, page, (x0, y0, x1, y1)) in spec.items():
        pg = docs[key][page - 1]
        r = pg.rect
        clip = fitz.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height, r.x0 + x1 * r.width, r.y0 + y1 * r.height)
        im = Image.open(io.BytesIO(pg.get_pixmap(dpi=150, clip=clip).tobytes("png"))).convert("RGB")
        im.thumbnail((1200, 1200))
        im.save(os.path.join(out, name + ".jpg"), quality=80, optimize=True)
        t = im.copy()
        t.thumbnail((400, 260))
        thumbs.append((name, t))
    cols = 5
    for part in range(0, len(thumbs), 20):
        ch = thumbs[part:part + 20]
        rows = (len(ch) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 410, rows * 290), (120, 120, 120))
        d = ImageDraw.Draw(sh)
        for i, (n, t) in enumerate(ch):
            x, y = (i % cols) * 410 + 5, (i // cols) * 290 + 25
            sh.paste(t, (x, y))
            d.text((x, y - 18), n, fill=(255, 235, 0))
        sh.save(os.path.join(work, "sheets", f"crops_{part // 20}.png"))
    total = sum(os.path.getsize(os.path.join(out, n + ".jpg")) for n in spec)
    print(f"{len(spec)} crops, {total / 1048576:.1f} MB, review sheets in {os.path.join(work, 'sheets')}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    if sys.argv[1] == "inspect":
        inspect(sys.argv[2], sys.argv[3], [int(p) for p in sys.argv[4].split(",")])
    elif sys.argv[1] == "cut":
        cut(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
