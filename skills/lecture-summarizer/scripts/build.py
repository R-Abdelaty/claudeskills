"""Turn WORK/deck.html into one self-contained HTML file, and check it.

Usage:
    python -I build.py WORK OUTFILE          build, check, write WORK/preview.html
    python -I build.py WORK OUTFILE --log    the same, then record the look in history.json

WORK must contain:
    deck.html     the whole document, with <script src="kit.js"></script> and figures as src="img:<name>"
    design.json   the look (see references/design.md)
    crops/        figures cut by crop.py, if any are used
"""
import base64, datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HISTORY = os.path.join(ROOT, "history.json")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def main():
    args = [a for a in sys.argv[1:] if a != "--log"]
    if len(args) != 2:
        sys.exit(__doc__)
    work, out = args
    html, problems = read(work, "deck.html"), []

    # the look
    try:
        d = json.loads(read(work, "design.json"))
    except FileNotFoundError:
        sys.exit("design.json is missing: decide the look first (references/design.md)")
    lacking = [k for k in ("course", "topic", "world", "why", "nav", "layout", "ground", "fonts") if not d.get(k)]
    if lacking:
        sys.exit(f"design.json needs: {', '.join(lacking)}")
    past = json.loads(read(HISTORY)) if os.path.exists(HISTORY) else []
    others = [p for p in past if (p["course"], p["topic"]) != (d["course"], d["topic"])]
    if d["ground"].lower() not in html.lower():
        problems.append(f'ground {d["ground"]} from design.json is not in the deck')
    for f in d["fonts"]:
        if f not in html and f.replace(" ", "+") not in html:
            problems.append(f'font {f} from design.json is not in the deck')

    # the slides
    tags = re.findall(r"<section\b[^>]*>", html)
    ids = [m.group(1) if (m := re.search(r'\bid="([^"]+)"', t)) else None for t in tags]
    if None in ids or any("data-t=" not in t for t in tags):
        problems.append("every <section> needs an id and a data-t")
    dup = sorted({i for i in ids if i and ids.count(i) > 1})
    if dup:
        problems.append(f"duplicate ids: {dup}")
    for t in sorted(set(re.findall(r'data-go="([^"$]+)"', html)) - {"next", "prev", "find"} - set(ids)):
        problems.append(f'data-go="{t}" has no slide')
    for role in ("sheet", "traps", "practice"):
        if f'data-role="{role}"' not in html and role not in d.get("skip", []):
            problems.append(f'no slide with data-role="{role}" (or add it to "skip")')
    if "<title>" not in html or "width=device-width" not in html:
        problems.append("needs a <title> and a viewport meta tag")

    # inline everything
    kit = '<script src="kit.js"></script>'
    if html.count(kit) != 1:
        problems.append(f"include {kit} exactly once, before your own script")
    html = html.replace(kit, "<script>\n" + read(ROOT, "assets", "kit.js") + "</script>")
    used, missing = set(), set()

    def inline(m):
        p = os.path.join(work, "crops", m.group(1) + ".jpg")
        if not os.path.exists(p):
            missing.add(m.group(1))
            return m.group(0)
        used.add(m.group(1))
        with open(p, "rb") as f:
            return 'src="data:image/jpeg;base64,' + base64.b64encode(f.read()).decode() + '"'

    html = re.sub(r'src="img:([\w\-]+)"', inline, html)
    if missing:
        problems.append(f"missing crops: {sorted(missing)}")
    outside = re.findall(r'(?:src=|<link[^>]*href=)"(https?://(?!fonts\.)[^"]+)"', html)
    if outside:
        problems.append(f"won't work offline: {outside}")

    if problems:
        sys.exit("PROBLEMS\n  - " + "\n  - ".join(problems))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    end = html.rindex("</body>")
    preview = html[:end] + "<script>\n" + read(HERE, "check.js") + "</script>\n" + html[end:]
    for path, text in ((out, html), (os.path.join(work, "preview.html"), preview)):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    if "--log" in sys.argv:
        keep = ("course", "topic", "world", "nav", "layout", "ground", "fonts")
        others.append({"date": datetime.date.today().isoformat(), **{k: d[k] for k in keep}})
        with open(HISTORY, "w", encoding="utf-8", newline="\n") as f:
            f.write("[\n" + ",\n".join(" " + json.dumps(p, ensure_ascii=False) for p in others) + "\n]\n")
    print(f"OK: {len(tags)} slides, {len(used)} figures, {os.path.getsize(out) / 1048576:.2f} MB -> {out}"
          + (" (look recorded)" if "--log" in sys.argv else ""))


if __name__ == "__main__":
    main()
