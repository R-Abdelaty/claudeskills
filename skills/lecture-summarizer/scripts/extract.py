"""Extract text, page thumbnails and labelled contact sheets from lecture files.

Usage:
    python -I extract.py WORKDIR L1="path/Lecture 1.pdf" L2="path/Lecture 2.pdf" ...

Writes into WORKDIR:
    manifest.json          {key: {"path": pdf_path, "pages": n}}
    text/<key>.txt         all page text, each page headed "=== <key> p<n> (imgs:<count>) ==="
    pages/<key>_pNN.png    800px-wide thumbnails
    sheets/<key>_<k>.png   contact sheets, 12 slides each, labelled, with 0.1 tick marks on
                           every thumbnail edge so crop fractions can be read off directly

.pptx/.ppt/.docx inputs are converted to PDF with LibreOffice when it is installed.
"""
import json, os, shutil, subprocess, sys

try:
    import pymupdf as fitz
except ImportError:
    import fitz
from PIL import Image, ImageDraw

THUMB_W = 800
PER_SHEET, COLS = 12, 4


def to_pdf(path, workdir):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return path
    if ext not in (".pptx", ".ppt", ".docx", ".doc", ".odp"):
        sys.exit(f"Unsupported file type: {path}")
    soffice = shutil.which("soffice") or next((p for p in [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice"] if os.path.exists(p)), None)
    if not soffice:
        sys.exit(f"{path} is not a PDF and LibreOffice is not installed. Ask the user to export it as PDF.")
    out = os.path.join(workdir, "converted")
    os.makedirs(out, exist_ok=True)
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", out, path], check=True)
    return os.path.join(out, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def ticks(im):
    """Draw 0.1 tick marks + labels along the edges of a thumbnail (does not cover content)."""
    d = ImageDraw.Draw(im)
    w, h = im.size
    for i in range(1, 10):
        x, y = int(w * i / 10), int(h * i / 10)
        d.line([x, 0, x, 9], fill=(220, 40, 40), width=2)
        d.line([x, h - 9, x, h], fill=(220, 40, 40), width=2)
        d.line([0, y, 9, y], fill=(220, 40, 40), width=2)
        d.line([w - 9, y, w, y], fill=(220, 40, 40), width=2)
        d.text((x - 6, 11), f".{i}", fill=(220, 40, 40))
        d.text((12, y - 5), f".{i}", fill=(220, 40, 40))
    return im


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    work = sys.argv[1]
    for sub in ("text", "pages", "sheets"):
        os.makedirs(os.path.join(work, sub), exist_ok=True)
    manifest = {}
    for arg in sys.argv[2:]:
        key, path = arg.split("=", 1)
        pdf = to_pdf(path, work)
        doc = fitz.open(pdf)
        manifest[key] = {"path": os.path.abspath(pdf), "pages": doc.page_count}
        thumbs = []
        with open(os.path.join(work, "text", key + ".txt"), "w", encoding="utf-8") as f:
            for i, pg in enumerate(doc):
                f.write(f"\n=== {key} p{i + 1} (imgs:{len(pg.get_images())}) ===\n")
                f.write(pg.get_text())
                zoom = THUMB_W / pg.rect.width
                pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
                fn = os.path.join(work, "pages", f"{key}_p{i + 1:02d}.png")
                pix.save(fn)
                thumbs.append(Image.open(fn).convert("RGB"))
        w, h = thumbs[0].size
        for c in range(0, len(thumbs), PER_SHEET):
            chunk = thumbs[c:c + PER_SHEET]
            rows = (len(chunk) + COLS - 1) // COLS
            sheet = Image.new("RGB", (COLS * (w + 10), rows * (h + 10)), (90, 90, 90))
            d = ImageDraw.Draw(sheet)
            for j, im in enumerate(chunk):
                x, y = (j % COLS) * (w + 10), (j // COLS) * (h + 10)
                sheet.paste(ticks(im.copy()), (x, y))
                d.rectangle([x + w - 110, y + h - 30, x + w, y + h], fill=(255, 225, 0))
                d.text((x + w - 104, y + h - 24), f"{key} p{c + j + 1}", fill=(0, 0, 0))
            sheet.save(os.path.join(work, "sheets", f"{key}_{c // PER_SHEET}.png"))
        print(f"{key}: {doc.page_count} pages")
    with open(os.path.join(work, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)


if __name__ == "__main__":
    main()
