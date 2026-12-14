# Native PDF layout helper

Use `scripts/pdf_layout.py` for reviewed rectangular redactions and 1:1 source-block placement. It is a geometry utility, not an automatic classifier or complete PDF sanitizer. Decide the content and spacing using SKILL.md. Python dependency: `PyMuPDF>=1.24.2,<2`. No network/API account is used by the helper.

## Inspect

```text
python "$HOME/.claude/skills/print/scripts/pdf_layout.py" inspect source.pdf --out work/inspection --dpi 140
```

The output includes one PNG per page and `inventory.json` with text spans (including font/size/color), images, drawing bounds, annotations, form values, and attachments. Inspect the images as well as the JSON. PDF annotations may have separate appearances; OCR can also miss mathematical symbols or image-based answers.

All plan rectangles use **points, measured from the top left**, in the unrotated PyMuPDF page coordinate space. Source page numbers are 1-based. Region editing/composition rejects rotated source pages; normalize rotation on a temporary working copy or handle those pages with an appropriate native workflow. The original file must remain untouched.

## Clear solutions in place

```json
{
  "redactions": [
    {"page": 2, "rect": [536, 150, 549, 169]},
    {"page": 4, "rect": [72, 210, 540, 710], "graphics": "contained"}
  ]
}
```

Coordinates above illustrate the schema, not reliable deletion coordinates for the supplied exam. Review actual page geometry and content before creating the plan. If `pages` is absent, all original pages are retained after redaction.

Each redaction deletes overlapping text and defaults to pixel redaction of intersecting images. `images` may be `pixels` (default), `remove` (whole intersecting image), or `none` (leave images alone). `graphics` may be `none` (default, preserving table rules), `contained` (remove fully contained paths), or `touched` (remove intersecting paths). Choose the policy deliberately: answers can be paths, and the same region can also intersect a table border or essential diagram. Use tight rectangles; repair an affected rule or handle the graphic separately when necessary. By default no background fill is painted, preserving adjacent rules and the original background when text is deleted. Optional `fill` accepts an RGB list such as `[1,1,1]` for white. Pixel redaction inside an image can itself blank template pixels, so inspect and repair image templates separately.

`drop_annotations` is an optional list of page numbers: it deletes **all** annotations and widgets on those pages. Use it only after confirming those objects are not question material. `drop_attachments` is an optional list of attachment names to remove. Review layers, metadata, bookmarks, and other answer-bearing structures separately when present; the helper does not automatically clean them.

## Expand a dense question sheet

```json
{
  "redactions": [],
  "pages": [
    {
      "size": [612, 792],
      "fragments": [
        {"page": 1, "clip": [72, 90, 540, 220], "at": [72, 90]},
        {"page": 1, "clip": [72, 222, 540, 253], "at": [72, 290]},
        {"page": 1, "clip": [72, 255, 540, 280], "at": [72, 395]}
      ],
      "footer": {"text": "1/1", "rect": [260, 740, 352, 760], "size": 9}
    }
  ]
}
```

Fragments keep their source size and internal appearance. `clip` defines the source block and `at` its new top-left position. Preserve source x coordinates for identical horizontal placement. Gaps between target fragments create handwriting space. Retain complete lines/figures and logical groups; do not crop through glyphs or required diagram elements. Include original header fragments where appropriate. Source annotations/widgets are **not** imported by `show_pdf_page`; first bake any prompt-bearing annotations into a working copy's visible content using a suitable workflow. Clear answer annotations and values before doing so.

Optional `footer` supports `text`, `rect`, `size`, `font` (default `helv`), and `fontfile` (an available font path). Match the original footer's typography where practical. Retain the original footer as a fragment if page count/number is unchanged; do not place two footers on top of one another.

**Clipping does not delete hidden source content.** Every solution must be removed from the working source before composition, even if it lies outside the visible fragments. For selected-question output, also remove unselected question content from any source pages embedded as form objects, or use a method that physically isolates the retained blocks. Verify extraction from the final PDF for unintended retained content. Use a fresh save with unused objects removed; the helper does this, but it cannot remove material deliberately retained within a referenced source form.

Run the reviewed plan:

```text
python "$HOME/.claude/skills/print/scripts/pdf_layout.py" build source.pdf work/plan.json "outputs/source - Printable.pdf"
python "$HOME/.claude/skills/print/scripts/pdf_layout.py" inspect "outputs/source - Printable.pdf" --out work/qa --dpi 160
```

The helper refuses to overwrite either the source or an existing output. It validates individual rectangle/page bounds and footer fit; it does **not** detect collisions between fragments, identify missing questions, or assess writing space. Complete the visual/content checks in SKILL.md after building. If a valid fragment is entirely empty, omit it rather than importing an empty page. On a helper error, inspect the plan and source; do not silently fall back to a retyped document.
