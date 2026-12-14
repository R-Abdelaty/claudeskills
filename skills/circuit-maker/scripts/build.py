"""Build a circuit-maker page.

    python build.py OUT.html circuit1.js [circuit2.js ...] [--shot]

Puts the circuit files (in the order given) into assets/shell.html, sets the
<title> from PAGE.title, checks the JavaScript with node if it is installed, and
with --shot saves OUT-desktop.png next to OUT.html using headless Edge or Chrome.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.join(HERE, '..', 'assets', 'shell.html')
MARK = '/*__CIRCUIT__*/'


def browser():
    for p in [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
              r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']:
        if os.path.exists(p):
            return p
    return shutil.which('chromium') or shutil.which('google-chrome') or shutil.which('msedge')


def main():
    args = [a for a in sys.argv[1:] if a != '--shot']
    shot = '--shot' in sys.argv
    if len(args) < 2:
        sys.exit(__doc__)
    out, parts = os.path.abspath(args[0]), args[1:]

    circuit = '\n'.join(open(p, encoding='utf-8').read() for p in parts)
    shell = open(SHELL, encoding='utf-8').read()
    page = shell.replace(MARK, circuit)
    m = re.search(r"title:\s*['\"`](.+?)['\"`]", circuit)
    if m:
        page = re.sub(r'<title>.*?</title>', '<title>' + m.group(1) + '</title>', page, count=1)
    open(out, 'w', encoding='utf-8', newline='').write(page)
    print('built', out, f'({len(page) // 1024} KB)')

    script = page[page.index('<script>') + 8: page.rindex('</script>')]
    node = shutil.which('node')
    if node:
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
            f.write(script)
        r = subprocess.run([node, '--check', f.name], capture_output=True, text=True)
        os.unlink(f.name)
        print('javascript: ok' if r.returncode == 0 else 'JAVASCRIPT ERROR:\n' + r.stderr)
        if r.returncode:
            sys.exit(1)
    else:
        print('javascript: not checked (node not found)')

    if shot:
        exe = browser()
        if not exe:
            print('screenshot: skipped (no Edge or Chrome found)')
            return
        tmp = tempfile.mkdtemp()
        preview = os.path.join(tmp, 'preview.html')
        open(preview, 'w', encoding='utf-8').write(
            '<!doctype html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + page + '</body></html>')
        png = os.path.splitext(out)[0] + '-desktop.png'
        if os.path.exists(png):
            os.remove(png)
        height = 900 + 1500 * max(1, page.count("id: '") )
        subprocess.Popen([exe, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                          '--user-data-dir=' + os.path.join(tmp, 'profile'), f'--window-size=1200,{min(height, 9000)}',
                          '--virtual-time-budget=5000', '--screenshot=' + png, 'file:///' + preview.replace('\\', '/')],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(30):
            if os.path.exists(png) and os.path.getsize(png) > 0:
                time.sleep(1)
                print('screenshot:', png)
                return
            time.sleep(1)
        print('screenshot: timed out')


if __name__ == '__main__':
    main()
