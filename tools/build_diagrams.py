"""Dựng các sơ đồ của báo cáo thành SVG (dùng cho HTML/PDF) và PNG (xem trên GitHub).

Usage: python tools/build_diagrams.py [--only 03-so-do-lop-tim-kiem] [--no-png]
Input:  các hàm sơ đồ trong tools/diagrams_template2.py.
Output: reports/Template2/images/diagrams/<tên>.svg và <tên>.png.
Requires fonttools, playwright (Chromium).
"""
from pathlib import Path
import argparse
import asyncio
import sys

from playwright.async_api import async_playwright

from diagrams_template2 import DIAGRAMS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'Template2' / 'images' / 'diagrams'


async def render_png(jobs):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for svg, png, width, height in jobs:
            page = await browser.new_page(viewport={'width': width, 'height': height}, device_scale_factor=2)
            await page.goto(svg.as_uri())
            await page.wait_for_timeout(150)   # chờ font nhúng được nạp
            await page.screenshot(path=str(png), clip={'x': 0, 'y': 0, 'width': width, 'height': height})
            await page.close()
        await browser.close()


def main():
    sys.stdout.reconfigure(encoding='utf-8')   # cảnh báo có tiếng Việt; console Windows mặc định cp1252
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', help='Chỉ dựng sơ đồ có tên này')
    parser.add_argument('--no-png', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for name, build in DIAGRAMS.items():
        if args.only and name != args.only:
            continue
        diagram = build()
        for warning in diagram.check():
            print(f'  ! {name}: {warning}')
        svg = OUT / f'{name}.svg'
        svg.write_text(diagram.svg(), encoding='utf-8')
        jobs.append((svg, svg.with_suffix('.png'), diagram.width, diagram.height))
        print(f'{name}: {diagram.width}x{diagram.height}, {svg.stat().st_size // 1024} KB')
    if jobs and not args.no_png:
        asyncio.run(render_png(jobs))


if __name__ == '__main__':
    main()
