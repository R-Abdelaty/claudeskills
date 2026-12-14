#!/usr/bin/env python3
"""Inspect PDFs and apply agent-reviewed redactions / native block placement.

No automatic answer detection. Coordinates are PDF points from top left.
Requires PyMuPDF >= 1.24.2, < 2. See references/layout-helper.md.
"""
import argparse
import json
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:
    raise SystemExit('Requires PyMuPDF >=1.24.2,<2 in the selected Python runtime.')


def open_pdf(path):
    doc = fitz.open(path)
    if doc.needs_pass:
        doc.close()
        raise ValueError('Encrypted input: obtain an authorized unlocked copy first.')
    if not doc.is_pdf:
        doc.close()
        raise ValueError('Input must be a PDF.')
    return doc


def page_at(doc, number):
    if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= len(doc):
        raise ValueError(f'Invalid 1-based source page: {number!r}')
    return doc[number - 1]


def rect_in(values, bounds):
    if not isinstance(values, list) or len(values) != 4:
        raise ValueError(f'Expected [x0,y0,x1,y1], got {values!r}')
    rect = fitz.Rect(values)
    if rect.is_empty or rect.is_infinite or not bounds.contains(rect):
        raise ValueError(f'Rectangle {values!r} is empty or outside page {list(bounds)}')
    return rect


def inspect(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open_pdf(args.input) as doc:
        inventory = []
        for i, page in enumerate(doc):
            spans = []
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    spans.extend({k:s[k] for k in ('text', 'bbox', 'font', 'size', 'color')}
                                 for s in line['spans'])
            inventory.append({
                'page':i+1, 'size':[page.rect.width,page.rect.height],
                'rotation':page.rotation, 'text':page.get_text(), 'spans':spans,
                'images':[list(info['bbox']) for info in page.get_image_info()],
                'drawings':[{'rect':list(d['rect']), 'type':d['type']}
                            for d in page.get_drawings()],
                'annotations':[{'type':a.type[1], 'rect':list(a.rect), 'info':a.info}
                               for a in (page.annots() or [])],
                'widgets':[{'name':w.field_name, 'value':w.field_value, 'rect':list(w.rect)}
                           for w in (page.widgets() or [])],
            })
            if args.dpi:
                page.get_pixmap(dpi=args.dpi, alpha=False).save(out/f'page-{i+1:03}.png')
        report = {'source':str(Path(args.input).resolve()),
                  'attachments':doc.embfile_names(), 'pages':inventory}
        (out/'inventory.json').write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                         encoding='utf-8')
    print(f'Inspected {len(inventory)} pages: {out.resolve()}')


def build(args):
    source = Path(args.input).resolve()
    output = Path(args.output).resolve()
    if source == output:
        raise ValueError('Output must not overwrite the source PDF.')
    if output.exists():
        raise ValueError('Output already exists; choose a new filename.')
    plan = json.loads(Path(args.plan).read_text(encoding='utf-8-sig'))
    if not isinstance(plan, dict):
        raise ValueError('Plan must be a JSON object.')
    allowed = {'redactions','drop_annotations','drop_attachments','pages'}
    if set(plan) - allowed:
        raise ValueError(f'Unknown plan keys: {sorted(set(plan)-allowed)}')
    with open_pdf(source) as src:
        for number in plan.get('drop_annotations', []):
            page = page_at(src, number)
            for annot in list(page.annots() or []):
                page.delete_annot(annot)
            for widget in list(page.widgets() or []):
                page.delete_widget(widget)
        for name in plan.get('drop_attachments', []):
            src.embfile_del(name)
        # Apply all answer removal before importing any source page as a form.
        # A form can otherwise retain content outside its visible clip.
        for item in plan.get('redactions', []):
            page = page_at(src, item['page'])
            if page.rotation:
                raise ValueError('Normalize working-copy page rotation before region editing.')
            rect = rect_in(item['rect'], page.rect)
            graphics = {'none':0, 'contained':1, 'touched':2}[item.get('graphics','none')]
            images = {'none':0, 'remove':1, 'pixels':2}[item.get('images','pixels')]
            # No background paint by default: filling a tight text rectangle can
            # cover adjacent table rules even when graphics deletion is disabled.
            fill = item.get('fill', False)
            if fill is not False and (not isinstance(fill,list) or len(fill)!=3
                                      or not all(isinstance(c,(int,float)) and 0<=c<=1 for c in fill)):
                raise ValueError('Redaction fill must be false or an RGB list in [0,1].')
            page.add_redact_annot(rect, fill=fill, cross_out=False)
            page.apply_redactions(images=images, graphics=graphics, text=0)
        composed = 'pages' in plan
        result = fitz.open() if composed else src
        try:
            if composed:
                if not plan['pages']:
                    raise ValueError('A composed output must contain at least one page.')
                for spec in plan['pages']:
                    width, height = spec['size']
                    if not (0 < width < 14400 and 0 < height < 14400):
                        raise ValueError('Invalid output page dimensions.')
                    page = result.new_page(width=width, height=height)
                    for fragment in spec.get('fragments', []):
                        original = page_at(src, fragment['page'])
                        if original.rotation:
                            raise ValueError('Normalize working-copy page rotation before block placement.')
                        clip = rect_in(fragment['clip'], original.rect)
                        x, y = fragment['at']
                        target = rect_in([x,y,x+clip.width,y+clip.height], page.rect)
                        # at + clip dimensions enforce 1:1 placement (no reflow/scaling).
                        page.show_pdf_page(target, src, original.number, clip=clip,
                                           keep_proportion=True)
                    if 'footer' in spec:
                        footer = spec['footer']
                        rect = rect_in(footer['rect'], page.rect)
                        options = {'fontsize':footer.get('size',9),
                                   'fontname':footer.get('font','helv'), 'align':1}
                        if footer.get('fontfile'):
                            options['fontfile'] = footer['fontfile']
                        spare = page.insert_textbox(rect, footer['text'], **options)
                        if spare < 0:
                            raise ValueError('Footer text does not fit its rectangle.')
            output.parent.mkdir(parents=True, exist_ok=True)
            result.save(output, garbage=4, deflate=True, clean=True)
        finally:
            if composed:
                result.close()
    with open_pdf(output) as check:
        print(f'Wrote {len(check)} pages: {output}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    inspection = commands.add_parser('inspect', help='Extract geometry and render all pages.')
    inspection.add_argument('input')
    inspection.add_argument('--out', required=True)
    inspection.add_argument('--dpi', type=int, default=110, help='0 disables rendering.')
    inspection.set_defaults(run=inspect)
    construction = commands.add_parser('build', help='Apply a reviewed JSON layout plan.')
    construction.add_argument('input')
    construction.add_argument('plan')
    construction.add_argument('output')
    construction.set_defaults(run=build)
    args = parser.parse_args()
    if getattr(args,'dpi',0) < 0:
        parser.error('dpi cannot be negative')
    try:
        args.run(args)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
