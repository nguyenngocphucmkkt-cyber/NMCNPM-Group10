"""Build a report's HTML and PDF from its Markdown source.

Usage: python tools/build_report.py --template 2 [--html-only] [--browser-channel chrome]
Input:  the Markdown file configured in render_report.REPORTS.
Output: HTML and PDF with the same name, next to the Markdown file.
Requires Pandoc (on PATH or pypandoc_binary), beautifulsoup4, playwright, pymupdf.
"""
from pathlib import Path
import argparse
import asyncio
import json
import shutil
import subprocess
from bs4 import BeautifulSoup
from render_report import REPORTS, ROOT, run as render_pdf


def pandoc_path():
    executable = shutil.which('pandoc')
    if executable:
        return executable
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except (ImportError, OSError) as error:
        raise SystemExit('Install Pandoc or run: python -m pip install pypandoc_binary') from error


def build_html(config):
    report = ROOT / config['source']
    result = subprocess.run(
        [pandoc_path(), str(report), '-f', 'markdown', '-t', 'html5', '--wrap=none'],
        capture_output=True, text=True, encoding='utf-8', check=True,
    )
    soup = BeautifulSoup(result.stdout, 'html.parser')
    sections=soup.select('.prototype-section')
    if sections:
        sections[0]['class']=sections[0].get('class',[])+['prototype-first']
    paged = {id(table) for selector in config['paged_tables']
             for container in soup.select(selector) for table in container.find_all('table')}
    for table in soup.find_all('table'):
        for cell in table.find_all(['td', 'th']):
            wrapper = soup.new_tag('div', attrs={'class': 'table-cell-content'})
            for child in list(cell.contents):
                wrapper.append(child.extract())
            cell.append(wrapper)
        if id(table) in paged:
            # Closes the table border on every page the table is split across.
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
        local = report.parent / source
        if not local.is_file():
            raise FileNotFoundError(f'Missing report image: {local}')
        for prefix, figure_class in config['vector_figures'].items():
            if source.startswith(prefix):
                # Markdown uses PNG for repository preview; HTML/PDF uses vector artwork.
                vector = local.with_suffix('.svg')
                if vector.is_file():
                    image['src'] = vector.relative_to(report.parent).as_posix()
                parent = image.find_parent('figure')
                if parent:
                    parent['class'] = [figure_class]
    # Pandoc may place the first heading's ID on its enclosing fenced div.
    for h in soup.find_all(['h2','h3','h4']):
        if not h.get('id') and h.parent.get('id'):
            h['id'] = h.parent['id']
            del h.parent['id']
    headings = [h.get('id') for h in soup.find_all(['h2','h3','h4'])]
    if not all(headings) or len(headings) != len(set(headings)):
        raise ValueError('Missing or duplicated report heading IDs')
    template = (ROOT / config['template']).read_text(encoding='utf-8')
    css = (ROOT / config['css']).read_text(encoding='utf-8')
    template = template.replace('</head>', '<style id="report-figures">'+css+'</style></head>')
    target = report.with_suffix('.html')
    target.write_text(template.replace('{{REPORT_BODY}}', str(soup)), encoding='utf-8')
    checks = {'markdown': str(report.relative_to(ROOT)), 'headings': len(headings),
              'tables': len(soup.find_all('table')), 'paged_tables': len(paged),
              'images': len(soup.find_all('img'))}
    out = ROOT / config['preview_dir']
    out.mkdir(parents=True, exist_ok=True)
    (out/'source-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'HTML synchronized from Markdown: {checks}')


def main(default_template=None):
    parser = argparse.ArgumentParser(description=__doc__)
    if default_template is None:
        parser.add_argument('--template', type=int, choices=sorted(REPORTS), required=True)
    parser.add_argument('--html-only', action='store_true')
    parser.add_argument('--browser-channel', choices=['chrome','msedge'])
    args = parser.parse_args()
    config = REPORTS[default_template or args.template]
    build_html(config)
    if not args.html_only:
        asyncio.run(render_pdf(config, browser_channel=args.browser_channel))


if __name__ == '__main__':
    main()
