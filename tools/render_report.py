"""Add the cover, linked TOC and page numbers to a report HTML, then print the PDF.

Usage: python tools/render_report.py --template 2 [--logo path/to/logo.png] [--browser-channel chrome]
Input:  reports/TemplateN/<name>.html created by build_report.py from Markdown.
Output: the same HTML with front matter, and <name>.pdf next to it.
The logo is taken from the HTML cover; --logo is only needed if the cover has none.
Requires beautifulsoup4, playwright (Chromium), and pymupdf.
"""
from pathlib import Path
import argparse, asyncio, base64, html, json, re
from bs4 import BeautifulSoup
import fitz
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]

# One entry per report. Paths are relative to the repository root.
# paged_tables: containers whose tables repeat a closing border when split across pages.
# vector_figures: PNG prefix whose same-name SVG replaces it in HTML/PDF -> figure class.
REPORTS = {
    1: {
        'source': 'reports/Template1/Template1-PhanTich.md',
        'template': 'tools/templates/template1.html',
        'css': 'tools/templates/template1-figures.css',
        'cover_title': 'Phân tích yêu cầu',
        'preview_dir': 'tmp/pdfs/template1-cover-toc',
        'paged_tables': ['.usecase', '#functional-table', '#stakeholder-table'],
        'vector_figures': {'images/usecase/': 'usecase-figure'},
    },
    2: {
        'source': 'reports/Template2/Template2-ThietKe.md',
        'template': 'tools/templates/template2.html',
        'css': 'tools/templates/template2-figures.css',
        'cover_title': 'Tài liệu thiết kế',
        'preview_dir': 'tmp/pdfs/template2',
        'paged_tables': ['.spec-table'],
        'vector_figures': {'images/diagrams/': 'diagram-figure'},
    },
    3: {
        'source': 'reports/Template3/Template3-KiemThu.md',
        'template': 'tools/templates/template3.html',
        'css': 'tools/templates/template3-figures.css',
        'cover_title': 'Tài liệu kiểm thử',
        'preview_dir': 'tmp/pdfs/template3',
        'paged_tables': ['.spec-table'],
        'vector_figures': {},
    },
}

CSS = '''
.report-cover { position:relative; height:257mm; break-after:page; font-family:"Segoe UI",Arial,sans-serif; color:#000; }
.report-cover .cover-heading { position:absolute; top:4mm; width:100%; text-align:center; font-size:20pt; font-weight:700; }
.report-cover .cover-banner { position:absolute; top:31mm; left:-7mm; width:188mm; height:46mm; display:flex; align-items:center; justify-content:center; background:#327eb5; }
.report-cover .cover-banner h1 { margin:0; color:white; font:700 36pt/1.2 "Segoe UI",Arial,sans-serif; white-space:nowrap; }
.report-cover .cover-project { position:absolute; top:91mm; right:0; width:89mm; font:12pt/1.5 "Segoe UI",Arial,sans-serif; }
.report-cover .cover-institution { position:absolute; bottom:8mm; left:-3mm; width:137mm; display:flex; align-items:center; gap:5mm; font:10pt/1.8 "Segoe UI",Arial,sans-serif; }
.report-cover .cover-institution img { width:24mm; height:auto; }
.report-cover .cover-institution div { text-align:right; }
.report-toc { break-after:page; font-family:"Segoe UI",Arial,sans-serif; }
.report-toc h1 { margin:0 0 15pt; font:700 28pt/1.2 "Segoe UI",Arial,sans-serif; color:#0070c0; }
.report-toc ul { list-style:none; margin:0; padding:0; }
.report-toc li { break-inside:avoid; padding:0; }
.report-toc li.toc-main { margin:7pt 0 5pt; padding:5pt 8pt; border-left:3pt solid #0070c0; background:#f2f7fb; color:#005c9e; font-size:11pt; font-weight:700; }
.report-toc li.toc-sub { margin:5pt 0 5pt 14pt; color:#5c6b78; font-size:10pt; }
.report-toc li.toc-detail { margin:3pt 0 3pt 27pt; color:#5c6b78; font-size:9pt; }
.report-toc a { display:flex; align-items:baseline; gap:4pt; color:inherit; text-decoration:none; line-height:1.3; }
.report-toc .toc-leader { flex:1; border-bottom:1px dotted #93a3b1; min-width:10pt; }
.report-toc .toc-page { min-width:16pt; text-align:right; font-weight:400; font-variant-numeric:tabular-nums; }
@media screen { .report-cover,.report-toc { border-bottom:1px solid #cbd9e4; margin-bottom:24pt; } }
'''


def report_html(config):
    return (ROOT / config['source']).with_suffix('.html')


def make_html(original, config, logo=None):
    if '<!-- report-content-start -->' in original:
        body = original.split('<!-- report-content-start -->',1)[1].split('<!-- report-content-end -->',1)[0]
    elif '<main id="report-content">' in original:
        body = original.split('<main id="report-content">',1)[1].rsplit('</main>',1)[0]
    else:
        body = original.split('<body>',1)[1].rsplit('</body>',1)[0]
    head = original.split('<body>',1)[0]
    head = re.sub(r'<style id="report-front-matter">.*?</style>\s*','',head,flags=re.S)
    head = head.replace('</head>',f'<style id="report-front-matter">{CSS}</style></head>')
    soup=BeautifulSoup(body,'html.parser')
    headings=[(h['id'],h.get_text(' ',strip=True),{'h2':'toc-main','h3':'toc-sub','h4':'toc-detail'}[h.name]) for h in soup.find_all(['h2','h3','h4'])]
    assert len({h[0] for h in headings})==len(headings)
    # TOC page numbers and PDF links are matched by heading text.
    duplicated=sorted({t for _,t,_ in headings if [x for _,x,_ in headings].count(t)>1})
    if duplicated:raise ValueError(f'Headings h2-h4 must have unique text: {duplicated}')
    project=soup.find('h1').find_next_sibling('p').get_text(' ',strip=True).removeprefix('Tên đề tài:').strip()
    if logo:
        logo_data='data:image/png;base64,'+base64.b64encode(logo.read_bytes()).decode()
    else:
        existing=BeautifulSoup(original,'html.parser').select_one('.report-cover img')
        if not existing:raise SystemExit('First run requires --logo path/to/logo.png')
        logo_data=existing['src']
    cover=f'''<section class="report-cover" aria-label="Trang bìa">
<div class="cover-heading">NMCNPM - Group 10</div>
<div class="cover-banner"><h1>{html.escape(config['cover_title'])}</h1></div>
<div class="cover-project">{html.escape(project)}</div>
<div class="cover-institution"><img src="{logo_data}" alt="Logo Đại học Khoa học tự nhiên"><div>Bộ môn Công nghệ phần mềm<br>Khoa Công nghệ thông tin<br>Đại học Khoa học tự nhiên TP HCM</div></div>
</section>'''
    def build(numbers):
        entries=[]
        for anchor,title,level in headings:
            entries.append(f'<li class="{level}"><a href="#{html.escape(anchor)}"><span>{html.escape(title)}</span><span class="toc-leader" aria-hidden="true"></span><span class="toc-page">{numbers.get(title,0)}</span></a></li>')
        toc='<nav class="report-toc" aria-label="Mục lục"><h1>Mục lục</h1><ul>'+''.join(entries)+'</ul></nav>'
        return head+'<body>\n'+cover+'\n'+toc+'\n<!-- report-content-start -->'+body+'<!-- report-content-end -->\n</body></html>\n'
    return build,headings,body

async def run(config, logo=None, browser_channel=None):
    report=report_html(config)
    original=report.read_text(encoding='utf-8'); build,headings,body=make_html(original,config,logo)
    output=ROOT/config['preview_dir'];output.mkdir(parents=True,exist_ok=True)
    head=re.sub(r'<style id="report-front-matter">.*?</style>\s*','',original.split('<body>',1)[0],flags=re.S)
    # Temporary rendering files live outside reports/. Resolve images
    # from the report directory while leaving the delivered HTML portable.
    head=head.replace('</head>',f'<base href="{report.parent.as_uri()}/"></head>')
    body_path=output/'body.html';body_path.write_text(head+'<body>'+body+'</body></html>',encoding='utf-8')
    numbers={};pdf_path=report.with_suffix('.pdf')
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True, **({'channel':browser_channel} if browser_channel else {}))
        page=await browser.new_page(viewport={'width':794,'height':1123})
        async def print_html(source,target):
            await page.goto(source.as_uri(),wait_until='networkidle')
            await page.emulate_media(media='print');await page.evaluate('document.fonts.ready')
            missing=await page.evaluate('''() => Array.from(document.images).filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src'))''')
            if missing:raise RuntimeError(f'Images failed to load: {missing}')
            await page.pdf(path=str(target),format='A4',print_background=True,prefer_css_page_size=True,tagged=True,outline=True,display_header_footer=False)
        # Isolate front matter so Chromium cannot change the approved table pagination.
        await print_html(body_path,output/'body.pdf')
        body_pdf=fitz.open(output/'body.pdf')
        body_outline=body_pdf.get_toc()
        prefix=2
        for attempt in range(4):
            numbers={title:next(n+prefix for _,label,n in body_outline if label==title) for _,title,_ in headings}
            report.write_text(build(numbers),encoding='utf-8')
            front_path=output/'front.html'
            front_path.write_text(build(numbers).split('<!-- report-content-start -->',1)[0]+'</body></html>',encoding='utf-8')
            await print_html(front_path,output/'front.pdf')
            front_pdf=fitz.open(output/'front.pdf')
            if prefix==len(front_pdf):break
            prefix=len(front_pdf)
        else:raise RuntimeError('TOC page numbers did not stabilize')
        await browser.close()
    doc=fitz.open();doc.insert_pdf(front_pdf);doc.insert_pdf(body_pdf)
    doc.set_toc([[1,'Trang bìa',1],[1,'Mục lục',2]]+[[level,label,n+prefix] for level,label,n in body_outline])
    link_count=0
    for _,title,_ in headings:
        found=False
        for index in range(1,prefix):
            rectangles=doc[index].search_for(title)
            for rectangle in rectangles:
                doc[index].insert_link({'kind':fitz.LINK_GOTO,'from':rectangle,'page':numbers[title]-1})
            found=found or bool(rectangles)
        assert found,('TOC label missing',title)
        link_count+=1
    final=report.read_text(encoding='utf-8')
    assert final.split('<!-- report-content-start -->',1)[1].split('<!-- report-content-end -->',1)[0]==body
    assert len(BeautifulSoup(final,'html.parser').select('.report-toc a'))==len(headings)
    for i in range(len(body_pdf)):assert body_pdf[i].get_text()==doc[i+prefix].get_text()
    # Add unobtrusive page numbers after validating the unchanged body text.
    for index in range(1,len(doc)):
        page=doc[index]
        page.insert_textbox(fitz.Rect(40,page.rect.height-34,page.rect.width-40,page.rect.height-16),str(index+1),fontsize=9,fontname='helv',align=1,color=(.35,.35,.35))
    # Recompress screenshots without changing pixel dimensions; keep diagrams
    # and report text as vectors. Original PNG assets remain lossless on disk.
    if hasattr(doc,'rewrite_images'):
        doc.rewrite_images(quality=95,bitonal=False)
    # PyMuPDF 1.27: rewrite_images() kết hợp garbage>=2 thay ExtGState/font của trang có hình SVG bằng null
    # (chữ trong sơ đồ có thể mất). garbage=1 vẫn dọn đối tượng thừa nhưng không gộp, sắp lại xref.
    doc.save(pdf_path,garbage=1,deflate=True)
    saved=fitz.open(pdf_path)
    def resources(p):
        kind,value=saved.xref_get_key(p.xref,'Resources')
        return saved.xref_object(int(value.split()[0])) if kind=='xref' else value
    broken=[i+1 for i,p in enumerate(saved) if re.search(r'/\w+ null',resources(p))]
    if broken:raise RuntimeError(f'PDF lost page resources on pages {broken}')
    for i in range(prefix+1):doc[i].get_pixmap(matrix=fitz.Matrix(1.15,1.15),alpha=False).save(output/f'page-{i+1:02}.png')
    for i in sorted({prefix+5,len(doc)-1}):
        if prefix<i<len(doc):doc[i].get_pixmap(matrix=fitz.Matrix(.85,.85),alpha=False).save(output/f'page-{i+1:02}.png')
    (output/'checks.json').write_text(json.dumps({'pages':len(doc),'front_matter_pages':prefix,'toc_entries':len(headings),'pdf_link_entries':link_count,'toc_pages':numbers,'body_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(doc)} pages; {prefix} front matter pages; {len(headings)} linked TOC entries; body preserved.')

def main(default_template=None):
    parser=argparse.ArgumentParser(description=__doc__)
    if default_template is None:parser.add_argument('--template',type=int,choices=sorted(REPORTS),required=True)
    parser.add_argument('--logo',type=Path)
    parser.add_argument('--browser-channel',choices=['chrome','msedge'])
    args=parser.parse_args()
    number=default_template or args.template
    asyncio.run(run(REPORTS[number],args.logo,browser_channel=args.browser_channel))

if __name__=='__main__':
    main()
