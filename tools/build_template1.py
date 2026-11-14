"""Build Template1 HTML and PDF from the Markdown source.

Usage: python tools/build_template1.py [--html-only] [--browser-channel chrome]
Requires Pandoc (on PATH or pypandoc_binary), beautifulsoup4, playwright, pymupdf.
"""
from pathlib import Path
import argparse
import asyncio
import json
import shutil
import subprocess
from bs4 import BeautifulSoup
from render_template1 import run as render_pdf

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports/Template1/Template1-PhanTich.md'
TEMPLATE = ROOT / 'tools/templates/template1.html'
CSS = ROOT / 'tools/templates/template1-figures.css'


def pandoc_path():
    executable = shutil.which('pandoc')
    if executable:
        return executable
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except (ImportError, OSError) as error:
        raise SystemExit('Install Pandoc or run: python -m pip install pypandoc_binary') from error


def build_html():
    result = subprocess.run(
        [pandoc_path(), str(REPORT), '-f', 'markdown', '-t', 'html5', '--wrap=none'],
        capture_output=True, text=True, encoding='utf-8', check=True,
    )
    soup = BeautifulSoup(result.stdout, 'html.parser')
    sections=soup.select('.prototype-section')
    if sections:
        sections[0]['class']=sections[0].get('class',[])+['prototype-first']
    for table in soup.find_all('table'):
        for cell in table.find_all(['td', 'th']):
            wrapper = soup.new_tag('div', attrs={'class': 'table-cell-content'})
            for child in list(cell.contents):
                wrapper.append(child.extract())
            cell.append(wrapper)
        if table.find_parent(class_='usecase') or table.find_parent(id='functional-table') or table.find_parent(id='stakeholder-table'):
            footer = soup.new_tag('tfoot', attrs={'class': 'print-fragment-footer', 'aria-hidden': 'true'})
            row = soup.new_tag('tr')
            first = table.find('tr')
            columns = sum(int(c.get('colspan', 1)) for c in first.find_all(['th','td'], recursive=False))
            row.append(soup.new_tag('td', colspan=str(columns)))
            footer.append(row)
            table.append(footer)
    for image in soup.find_all('img'):
        source = image.get('src', '')
        if source.startswith(('http:', 'https:', 'data:')):
            continue
        local = REPORT.parent / source
        if not local.is_file():
            raise FileNotFoundError(f'Missing report image: {local}')
        if source.startswith('images/usecase/'):
            # Markdown uses PNG for repository preview; HTML/PDF uses vector artwork.
            vector = local.with_suffix('.svg')
            if vector.is_file():
                image['src'] = vector.relative_to(REPORT.parent).as_posix()
            parent = image.find_parent('figure')
            if parent:
                parent['class'] = ['usecase-figure']
    # Pandoc may place the first heading's ID on its enclosing fenced div.
    for h in soup.find_all(['h2','h3','h4']):
        if not h.get('id') and h.parent.get('id'):
            h['id'] = h.parent['id']
            del h.parent['id']
    headings = [h.get('id') for h in soup.find_all(['h2','h3','h4'])]
    if not all(headings) or len(headings) != len(set(headings)):
        raise ValueError('Missing or duplicated report heading IDs')
    template = TEMPLATE.read_text(encoding='utf-8')
    template = template.replace('</head>', '<style id="report-figures">'+CSS.read_text(encoding='utf-8')+'</style></head>')
    target = REPORT.with_suffix('.html')
    target.write_text(template.replace('{{REPORT_BODY}}', str(soup)), encoding='utf-8')
    checks = {'markdown': str(REPORT.relative_to(ROOT)), 'headings': len(headings),
              'tables': len(soup.find_all('table')), 'usecases': len(soup.select('.usecase')),
              'images': len(soup.find_all('img'))}
    out = ROOT / 'tmp/pdfs/template1-cover-toc'
    out.mkdir(parents=True, exist_ok=True)
    (out/'source-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'HTML synchronized from Markdown: {checks}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html-only', action='store_true')
    parser.add_argument('--browser-channel', choices=['chrome','msedge'])
    args = parser.parse_args()
    build_html()
    if not args.html_only:
        asyncio.run(render_pdf(None, browser_channel=args.browser_channel))


if __name__ == '__main__':
    main()
