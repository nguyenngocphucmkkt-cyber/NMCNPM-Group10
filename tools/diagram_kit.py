"""Bộ dựng SVG nhỏ cho sơ đồ lớp trong báo cáo.

Mỗi sơ đồ được mô tả bằng mã Python (xem diagrams_template2.py): hộp lớp, khung nhóm, đường nối.
Chữ được đo bằng chính font Inter đi kèm (tools/fonts/inter) nên hộp vừa khít nội dung; các ký tự đã
dùng được cắt gọn và nhúng vào SVG dưới dạng WOFF, để HTML/PDF hiển thị giống nhau trên mọi máy.
"""
from __future__ import annotations

import base64
import io
import math
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent / 'fonts' / 'inter'
FONT_FILES = {
    (400, 'normal'): 'Inter-Regular.ttf',
    (600, 'normal'): 'Inter-SemiBold.ttf',
    (400, 'italic'): 'Inter-Italic.ttf',
    (600, 'italic'): 'Inter-SemiBoldItalic.ttf',
}
FAMILY = 'InterDiagram'

# Bảng màu: đen trắng như Template1, một màu nhấn lấy từ tiêu đề bảng của báo cáo (#548dd0).
INK = '#1f2328'
MUTED = '#5b636e'
FAINT = '#8c959f'
HAIR = '#d0d7de'
ACCENT = '#548dd0'
FILL = {
    'entity': '#e4edf8',   # thực thể được lưu trữ
    'value': '#f1f3f5',    # đối tượng giá trị
    'enum': '#f1f3f5',
}
PACKAGE_FILL = '#fafbfc'

# Cỡ chữ (đơn vị SVG). Hình rộng 1500 hiển thị 160 mm nên 1 đơn vị ≈ 0,3 pt.
SIZE = {
    'title': 38, 'number': 38, 'subtitle': 22,
    'name': 25, 'stereo': 18, 'sub': 18, 'member': 21.5,
    'label': 19, 'legend': 19, 'package': 18, 'note': 20,
    'lifeline': 19, 'msg': 19, 'step': 15,
}
LINE_H = 28          # chiều cao một dòng thành phần lớp
PAD_X = 16           # lề trái/phải trong hộp
VIS_W = 17           # cột ký hiệu phạm vi (+, −, #)
STROKE = 1.6


class FontBook:
    """Đo độ rộng chữ và ghi lại ký tự đã dùng để nhúng font."""

    def __init__(self):
        self._metrics = {}
        self.used = {key: set() for key in FONT_FILES}

    def _load(self, key):
        if key not in self._metrics:
            font = TTFont(FONT_DIR / FONT_FILES[key])
            self._metrics[key] = (font.getBestCmap(), font['hmtx'].metrics, font['head'].unitsPerEm)
        return self._metrics[key]

    def width(self, text, size, weight=400, style='normal', spacing=0.0):
        cmap, hmtx, upem = self._load((weight, style))
        fallback = cmap[ord('?')]
        units = sum(hmtx[cmap.get(ord(ch), fallback)][0] for ch in text)
        return units / upem * size + spacing * max(len(text) - 1, 0)

    def use(self, text, weight=400, style='normal'):
        self.used[(weight, style)].update(text)

    def css(self):
        rules = []
        for key, chars in self.used.items():
            if not chars:
                continue
            font = TTFont(FONT_DIR / FONT_FILES[key])
            options = subset.Options()
            options.layout_features = ['kern']
            options.flavor = 'woff'
            options.notdef_outline = True
            subsetter = subset.Subsetter(options)
            subsetter.populate(text=''.join(sorted(chars)))
            subsetter.subset(font)
            buffer = io.BytesIO()
            font.flavor = 'woff'
            font.save(buffer)
            data = base64.b64encode(buffer.getvalue()).decode('ascii')
            rules.append(f"@font-face{{font-family:'{FAMILY}';font-weight:{key[0]};font-style:{key[1]};"
                         f"src:url(data:font/woff;base64,{data}) format('woff');}}")
        return ''.join(rules)


FONTS = FontBook()


@dataclass
class Seg:
    """Một đoạn chữ cùng kiểu trong một dòng."""
    text: str
    fill: str = INK
    weight: int = 400
    style: str = 'normal'
    underline: bool = False


def seg_width(segs, size):
    return sum(FONTS.width(s.text, size, s.weight, s.style) for s in segs)


def text_svg(x, y, segs, size, anchor='start', halo=False, spacing=0.0):
    """Trả về phần tử <text>; y là đường chân chữ (baseline)."""
    attrs = f'x="{x:.1f}" y="{y:.1f}" font-size="{size}"'
    if anchor != 'start':
        attrs += f' text-anchor="{anchor}"'
    if spacing:
        attrs += f' letter-spacing="{spacing}"'
    if halo:
        attrs += ' paint-order="stroke" stroke="#ffffff" stroke-width="7" stroke-linejoin="round"'
    spans = []
    for s in segs:
        FONTS.use(s.text, s.weight, s.style)
        span = f'fill="{s.fill}"'
        if s.weight != 400:
            span += f' font-weight="{s.weight}"'
        if s.style != 'normal':
            span += f' font-style="{s.style}"'
        if s.underline:
            span += ' text-decoration="underline"'
        spans.append(f'<tspan {span}>{escape(s.text)}</tspan>')
    return f'<text {attrs}>{"".join(spans)}</text>'


def baseline(top, height, size):
    """Đường chân chữ để căn giữa theo chiều dọc một dòng cao `height`."""
    return top + height / 2 + size * 0.36


# ----------------------------------------------------------------------------- thành phần lớp

VIS_SYMBOL = {'+': '+', '-': '−', '#': '#', '~': '~'}


def parse_member(spec):
    """'+ search(ownerId, criteria): SearchResult' -> (ký hiệu phạm vi, các dòng Seg).

    Đuôi ' {static}' gạch chân, ' {abstract}' in nghiêng. Dấu '\\n' ngắt dòng cho thành phần dài.
    """
    vis = ''
    if spec[:1] in VIS_SYMBOL and spec[1:2] == ' ':
        vis, spec = VIS_SYMBOL[spec[0]], spec[2:]
    static = spec.endswith(' {static}')
    abstract = spec.endswith(' {abstract}')
    if static or abstract:
        spec = spec.rsplit(' {', 1)[0]
    style = 'italic' if abstract else 'normal'
    paren, colon = spec.find('('), spec.find(':')
    segs = []
    if paren != -1 and (colon == -1 or paren < colon):
        close = spec.rfind(')')
        segs += [Seg(spec[:paren + 1]), Seg(spec[paren + 1:close], MUTED), Seg(spec[close:close + 1]),
                 Seg(spec[close + 1:], MUTED)]
    elif colon != -1:
        segs += [Seg(spec[:colon]), Seg(spec[colon:], MUTED)]
    else:
        segs += [Seg(spec)]
    for s in segs:
        s.style, s.underline = style, static
    lines, current = [], []
    for s in segs:
        parts = s.text.split('\n')
        for i, part in enumerate(parts):
            if i:
                lines.append(current)
                current = []
                part = part.lstrip()
            if part:
                current.append(Seg(part, s.fill, s.weight, s.style, s.underline))
    lines.append(current)
    return vis, lines


class Box:
    """Hộp lớp UML. kind: entity, value, service, interface, enum, ghost."""

    def __init__(self, name, x, y, kind='service', stereo=None, attrs=(), methods=(), sub=None,
                 width=None, abstract=False, values=None, compact=False, name_size=None):
        self.name, self.x, self.y, self.kind = name, x, y, kind
        self.name_size = name_size or SIZE['name']
        self.abstract, self.sub, self.compact = abstract, sub, compact
        default = {'entity': '«entity»', 'value': '«value»', 'interface': '«interface»',
                   'enum': '«enumeration»', 'service': None, 'ghost': None}
        self.stereo = stereo if stereo is not None else default[kind]
        if abstract and stereo is None:
            self.stereo = '{abstract}'
        self.compartments = []
        if values:
            self.compartments.append([('', [[Seg(v)]]) for v in values])
        # Ngăn trống được ẩn (UML cho phép) để hộp gọn, không có dải trắng thừa.
        if not compact and kind != 'ghost' and not values:
            if attrs:
                self.compartments.append([parse_member(a) for a in attrs])
            if methods:
                self.compartments.append([parse_member(m) for m in methods])
        self._measure(width)

    # Kích thước
    def _header_rows(self):
        rows = []
        if self.stereo:
            rows.append(('stereo', 22))
        rows.append(('name', round(self.name_size * 1.3)))
        if self.sub:
            rows.append(('sub', 22))
        return rows

    def _measure(self, width):
        name_style = 'italic' if self.abstract else 'normal'
        needed = FONTS.width(self.name, self.name_size, 600, name_style) + 2 * PAD_X + 8
        if self.stereo:
            needed = max(needed, FONTS.width(self.stereo, SIZE['stereo'], 400, 'italic') + 2 * PAD_X)
        if self.sub:
            needed = max(needed, FONTS.width(self.sub, SIZE['sub']) + 2 * PAD_X)
        for comp in self.compartments:
            for vis, lines in comp:
                for i, line in enumerate(lines):
                    indent = VIS_W + (14 if i else 0)
                    needed = max(needed, seg_width(line, SIZE['member']) + indent + 2 * PAD_X)
        self.needed = math.ceil(needed)
        self.w = max(width or 0, self.needed, 150)
        self.header_h = 24 + sum(h for _, h in self._header_rows())
        self.comp_h = []
        for comp in self.compartments:
            n = sum(len(lines) for _, lines in comp)
            self.comp_h.append(14 + n * LINE_H if n else 14)
        self.h = self.header_h + sum(self.comp_h)

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def at(self, side, t=0.5):
        """Điểm neo trên một cạnh; t là tỉ lệ dọc theo cạnh (0 → 1, trái→phải hoặc trên→dưới)."""
        if side == 'top':
            return (self.x + self.w * t, self.y)
        if side == 'bottom':
            return (self.x + self.w * t, self.bottom)
        if side == 'left':
            return (self.x, self.y + self.h * t)
        return (self.right, self.y + self.h * t)

    def svg(self):
        out = []
        ghost = self.kind == 'ghost'
        stroke = FAINT if ghost else INK
        dash = ' stroke-dasharray="7 5"' if ghost else ''
        out.append(f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" rx="8" fill="#ffffff"/>')
        fill = FILL.get(self.kind)
        if fill:
            out.append(f'<path d="M{self.x},{self.y + self.header_h} V{self.y + 8} Q{self.x},{self.y} '
                       f'{self.x + 8},{self.y} H{self.right - 8} Q{self.right},{self.y} {self.right},{self.y + 8} '
                       f'V{self.y + self.header_h} Z" fill="{fill}"/>')
        # Tiêu đề lớp
        top = self.y + 12
        name_style = 'italic' if self.abstract else 'normal'
        for row, h in self._header_rows():
            if row == 'stereo':
                out.append(text_svg(self.cx, baseline(top, h, SIZE['stereo']),
                                    [Seg(self.stereo, MUTED, 400, 'italic')], SIZE['stereo'], 'middle'))
            elif row == 'name':
                out.append(text_svg(self.cx, baseline(top, h, self.name_size),
                                    [Seg(self.name, MUTED if ghost else INK, 600, name_style)], self.name_size, 'middle'))
            else:
                out.append(text_svg(self.cx, baseline(top, h, SIZE['sub']), [Seg(self.sub, FAINT)], SIZE['sub'], 'middle'))
            top += h
        # Các ngăn thuộc tính, phương thức
        y = self.y + self.header_h
        for comp, h in zip(self.compartments, self.comp_h):
            out.append(f'<line x1="{self.x}" y1="{y}" x2="{self.right}" y2="{y}" stroke="{INK}" stroke-width="1.1"/>')
            row_top = y + 7
            for vis, lines in comp:
                for i, line in enumerate(lines):
                    base = baseline(row_top, LINE_H, SIZE['member'])
                    if vis and i == 0:
                        out.append(text_svg(self.x + PAD_X, base, [Seg(vis, MUTED)], SIZE['member']))
                    indent = VIS_W + (14 if i else 0) if vis else (0 if not i else 14)
                    out.append(text_svg(self.x + PAD_X + indent, base, line, SIZE['member']))
                    row_top += LINE_H
            y += h
        out.append(f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" rx="8" fill="none" '
                   f'stroke="{stroke}" stroke-width="{STROKE}"{dash}/>')
        return '\n'.join(out)


# ----------------------------------------------------------------------------- đường nối

def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy) or 1.0
    return dx / length, dy / length


def _dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def rounded_path(points, radius=12):
    pts = [points[0]]
    for p in points[1:]:          # bỏ điểm trùng liên tiếp
        if _dist(p, pts[-1]) > 0.01:
            pts.append(p)
    d = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for i in range(1, len(pts) - 1):
        a, v, b = pts[i - 1], pts[i], pts[i + 1]
        r = min(radius, _dist(a, v) / 2, _dist(v, b) / 2)
        u1, u2 = _unit(a, v), _unit(v, b)
        if abs(u1[0] * u2[1] - u1[1] * u2[0]) < 1e-6:   # thẳng hàng
            d += f' L{v[0]:.1f},{v[1]:.1f}'
            continue
        p1 = (v[0] - u1[0] * r, v[1] - u1[1] * r)
        p2 = (v[0] + u2[0] * r, v[1] + u2[1] * r)
        d += f' L{p1[0]:.1f},{p1[1]:.1f} Q{v[0]:.1f},{v[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
    d += f' L{pts[-1][0]:.1f},{pts[-1][1]:.1f}'
    return d


OUT = {'top': (0, -1), 'bottom': (0, 1), 'left': (-1, 0), 'right': (1, 0)}


def route(p0, s0, p1, s1, mid=None):
    """Đường vuông góc từ p0 (ra khỏi cạnh s0) tới p1 (đi vào cạnh s1)."""
    h0, h1 = s0 in ('left', 'right'), s1 in ('left', 'right')
    if h0 and h1:
        if abs(p0[1] - p1[1]) < 0.5:
            return [p0, p1]
        mx = mid if mid is not None else (p0[0] + p1[0]) / 2
        return [p0, (mx, p0[1]), (mx, p1[1]), p1]
    if not h0 and not h1:
        if abs(p0[0] - p1[0]) < 0.5:
            return [p0, p1]
        my = mid if mid is not None else (p0[1] + p1[1]) / 2
        return [p0, (p0[0], my), (p1[0], my), p1]
    if h0:
        return [p0, (p1[0], p0[1]), p1]
    return [p0, (p0[0], p1[1]), p1]


HEADS = {
    #   nét,      đầu,          đuôi
    'assoc': ('solid', None, None),
    'nav': ('solid', 'open', None),
    'dep': ('dash', 'open', None),
    'gen': ('solid', 'triangle', None),
    'real': ('dash', 'triangle', None),
    'comp': ('solid', None, 'diamond'),
    'comp_nav': ('solid', 'open', 'diamond'),
    'aggr': ('solid', None, 'hollow_diamond'),
    'link': ('dash', None, None),
    'call': ('solid', 'filled', None),
    'ret': ('dash', 'open', None),
}


def head_svg(kind, tip, direction):
    """Vẽ đầu mũi tên tại `tip`; direction là hướng đi của đường khi tới tip."""
    ux, uy = direction
    nx, ny = -uy, ux
    if kind == 'open':
        L, W = 15, 7.5
        a = (tip[0] - ux * L + nx * W, tip[1] - uy * L + ny * W)
        b = (tip[0] - ux * L - nx * W, tip[1] - uy * L - ny * W)
        return (f'<path d="M{a[0]:.1f},{a[1]:.1f} L{tip[0]:.1f},{tip[1]:.1f} L{b[0]:.1f},{b[1]:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="{STROKE}" stroke-linejoin="round" stroke-linecap="round"/>'), 0
    if kind == 'filled':
        L, W = 15, 6.5
        a = (tip[0] - ux * L + nx * W, tip[1] - uy * L + ny * W)
        b = (tip[0] - ux * L - nx * W, tip[1] - uy * L - ny * W)
        return (f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} Z" '
                f'fill="{INK}" stroke="{INK}" stroke-width="1" stroke-linejoin="round"/>'), L - 2
    if kind == 'triangle':
        L, W = 19, 10.5
        a = (tip[0] - ux * L + nx * W, tip[1] - uy * L + ny * W)
        b = (tip[0] - ux * L - nx * W, tip[1] - uy * L - ny * W)
        return (f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} Z" '
                f'fill="#ffffff" stroke="{INK}" stroke-width="{STROKE}" stroke-linejoin="round"/>'), L
    if kind in ('diamond', 'hollow_diamond'):
        L, W = 24, 8.5
        mid = (tip[0] - ux * L / 2, tip[1] - uy * L / 2)
        a = (mid[0] + nx * W, mid[1] + ny * W)
        b = (tip[0] - ux * L, tip[1] - uy * L)
        c = (mid[0] - nx * W, mid[1] - ny * W)
        fill = INK if kind == 'diamond' else '#ffffff'
        return (f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} '
                f'L{c[0]:.1f},{c[1]:.1f} Z" fill="{fill}" stroke="{INK}" stroke-width="{STROKE}" '
                f'stroke-linejoin="round"/>'), L
    return '', 0


def _trim(points, at_end, length):
    pts = list(points)
    if not length:
        return pts
    if at_end:
        a, b = pts[-2], pts[-1]
        u = _unit(a, b)
        pts[-1] = (b[0] - u[0] * length, b[1] - u[1] * length)
    else:
        a, b = pts[0], pts[1]
        u = _unit(a, b)
        pts[0] = (a[0] + u[0] * length, a[1] + u[1] * length)
    return pts


@dataclass
class Edge:
    """Đường nối giữa hai hộp. Dùng `points` để tự đặt toàn bộ đường đi khi cần."""
    a: Box
    b: Box
    kind: str = 'nav'
    sa: str = 'right'
    sb: str = 'left'
    ta: float = 0.5
    tb: float = 0.5
    mid: float | None = None
    points: list | None = None
    label: str | None = None
    label_at: tuple | None = None       # (x, y, anchor)
    ma: str | None = None               # bản số đầu a
    mb: str | None = None               # bản số đầu b
    ma_at: tuple | None = None
    mb_at: tuple | None = None

    def path_points(self):
        if self.points:
            return self.points
        return route(self.a.at(self.sa, self.ta), self.sa, self.b.at(self.sb, self.tb), self.sb, self.mid)

    def svg(self):
        line, end, start = HEADS[self.kind]
        pts = self.path_points()
        out = []
        end_svg, end_len = head_svg(end, pts[-1], _unit(pts[-2], pts[-1])) if end else ('', 0)
        start_svg, start_len = head_svg(start, pts[0], _unit(pts[1], pts[0])) if start else ('', 0)
        body = _trim(_trim(pts, True, end_len), False, start_len)
        dash = ' stroke-dasharray="8 6"' if line == 'dash' else ''
        out.append(f'<path d="{rounded_path(body)}" fill="none" stroke="{INK}" stroke-width="{STROKE}" '
                   f'stroke-linejoin="round"{dash}/>')
        out += [s for s in (end_svg, start_svg) if s]
        return '\n'.join(out)

    def labels_svg(self):
        out = []
        if self.label and self.label_at:
            x, y, anchor = self.label_at
            out.append(text_svg(x, y, [Seg(self.label, MUTED, 400, 'italic')], SIZE['label'], anchor, halo=True))
        for text, at in ((self.ma, self.ma_at), (self.mb, self.mb_at)):
            if text and at:
                x, y, anchor = at
                out.append(text_svg(x, y, [Seg(text, MUTED)], SIZE['label'], anchor, halo=True))
        return '\n'.join(out)


@dataclass
class Tree:
    """Cây kế thừa: nhiều lớp con nối chung một tam giác vào lớp cha."""
    parent: Box
    children: list
    bus_y: float
    kind: str = 'gen'
    parent_x: float | None = None

    def svg(self):
        px = self.parent_x if self.parent_x is not None else self.parent.cx
        top = (px, self.parent.bottom)
        dash = ' stroke-dasharray="8 6"' if self.kind == 'real' else ''
        out = []
        head, length = head_svg('triangle', top, (0, -1))
        xs = [c.cx for c in self.children] + [px]
        out.append(f'<path d="M{px:.1f},{top[1] + length:.1f} V{self.bus_y:.1f}" fill="none" stroke="{INK}" '
                   f'stroke-width="{STROKE}"{dash}/>')
        out.append(f'<path d="M{min(xs):.1f},{self.bus_y:.1f} H{max(xs):.1f}" fill="none" stroke="{INK}" '
                   f'stroke-width="{STROKE}"{dash}/>')
        for c in self.children:
            out.append(f'<path d="M{c.cx:.1f},{self.bus_y:.1f} V{c.y:.1f}" fill="none" stroke="{INK}" '
                       f'stroke-width="{STROKE}"{dash}/>')
        out.append(head)
        return '\n'.join(out)

    def labels_svg(self):
        return ''


# ----------------------------------------------------------------------------- khung, ghi chú, chú giải

@dataclass
class Package:
    title: str
    x: float
    y: float
    w: float
    h: float
    tag: str | None = None

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def at(self, side, t=0.5):
        return Box.at(self, side, t)

    def svg(self):
        out = [f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" rx="16" fill="{PACKAGE_FILL}" '
               f'stroke="{HAIR}" stroke-width="1.6"/>']
        out.append(text_svg(self.x + 22, self.y + 34, [Seg(self.title.upper(), MUTED, 600)], SIZE['package'],
                            spacing=1.4))
        if self.tag:
            out.append(text_svg(self.x + self.w - 22, self.y + 34, [Seg(self.tag, FAINT)], SIZE['package'], 'end'))
        return '\n'.join(out)


@dataclass
class Note:
    """Ghi chú dạng chữ xám có vạch nhấn bên trái, tương tự ghi chú trong sơ đồ Template1."""
    x: float
    y: float
    lines: list

    def svg(self):
        h = len(self.lines) * 30
        out = [f'<line x1="{self.x}" y1="{self.y}" x2="{self.x}" y2="{self.y + h - 4}" stroke="{ACCENT}" '
               f'stroke-width="3" stroke-linecap="round"/>']
        for i, line in enumerate(self.lines):
            segs = line if isinstance(line, list) else [Seg(line, MUTED)]
            out.append(text_svg(self.x + 16, self.y + 21 + i * 30, segs, SIZE['note']))
        return '\n'.join(out)


LEGEND_LABEL = {
    'gen': 'Kế thừa', 'real': 'Hiện thực giao diện', 'comp': 'Hợp thành', 'nav': 'Kết hợp có hướng',
    'assoc': 'Kết hợp', 'dep': 'Phụ thuộc', 'link': 'Lớp kết hợp',
    'entity': 'Thực thể được lưu trữ', 'value': 'Đối tượng giá trị', 'service': 'Dịch vụ, điều khiển',
    'ghost': 'Lớp thuộc nhóm khác',
    'call': 'Gọi phương thức', 'ret': 'Trả về', 'act': 'Đang xử lý', 'step': 'Bước ở mục 3.2.5–3.2.7',
}


def legend_svg(x, y, width, items):
    """Chú giải một dòng (tự xuống dòng khi hết chỗ)."""
    out = [f'<line x1="{x}" y1="{y}" x2="{x + width}" y2="{y}" stroke="{HAIR}" stroke-width="1.4"/>']
    cx, cy = x, y + 40
    for item in items:
        label = LEGEND_LABEL[item]
        w = 56 + 12 + FONTS.width(label, SIZE['legend']) + 34
        if cx + w > x + width:
            cx, cy = x, cy + 40
        if item == 'act':
            out.append(f'<rect x="{cx + 21}" y="{cy - 22}" width="14" height="30" fill="#ffffff" '
                       f'stroke="{INK}" stroke-width="1.4"/>')
        elif item == 'step':
            out += step_badge(cx + 28, cy - 6, '1')
        elif item in HEADS:
            line, end, start = HEADS[item]
            p0, p1 = (cx, cy - 6), (cx + 56, cy - 6)
            pts = [p0, p1]
            end_svg, end_len = head_svg(end, p1, (1, 0)) if end else ('', 0)
            start_svg, start_len = head_svg(start, p0, (-1, 0)) if start else ('', 0)
            body = _trim(_trim(pts, True, end_len), False, start_len)
            dash = ' stroke-dasharray="8 6"' if line == 'dash' else ''
            out.append(f'<path d="{rounded_path(body)}" stroke="{INK}" stroke-width="{STROKE}" fill="none"{dash}/>')
            out += [s for s in (end_svg, start_svg) if s]
        else:
            fill = FILL.get(item, '#ffffff')
            stroke = FAINT if item == 'ghost' else INK
            dash = ' stroke-dasharray="6 4"' if item == 'ghost' else ''
            out.append(f'<rect x="{cx + 8}" y="{cy - 19}" width="40" height="26" rx="5" fill="{fill}" '
                       f'stroke="{stroke}" stroke-width="1.4"{dash}/>')
        out.append(text_svg(cx + 68, cy, [Seg(label, MUTED)], SIZE['legend']))
        cx += w
    return '\n'.join(out), cy + 20


# ----------------------------------------------------------------------------- trang sơ đồ

@dataclass
class Diagram:
    number: str
    title: str
    subtitle: str
    width: int = 1500
    height: int = 1500
    items: list = field(default_factory=list)

    def add(self, *items):
        self.items.extend(items)
        return items[0] if len(items) == 1 else items

    def header_svg(self):
        tw = FONTS.width(self.title, SIZE['title'], 600)
        return '\n'.join([
            text_svg(60, 96, [Seg(self.number, FAINT)], SIZE['number']),
            text_svg(136, 96, [Seg(self.title, INK, 600)], SIZE['title']),
            f'<line x1="136" y1="116" x2="{136 + min(tw, 96):.0f}" y2="116" stroke="{ACCENT}" stroke-width="3" '
            f'stroke-linecap="round"/>',
            text_svg(136, 152, [Seg(self.subtitle, MUTED)], SIZE['subtitle']),
        ])

    def check(self):
        """Cảnh báo hộp chồng nhau, tràn khung hoặc đường nối cắt qua hộp khác."""
        boxes = [i for i in self.items if isinstance(i, Box)]
        warnings = []
        for i, a in enumerate(boxes):
            if a.x < 20 or a.y < 20 or a.right > self.width - 20 or a.bottom > self.height - 20:
                warnings.append(f'{a.name}: ra ngoài khung')
            for b in boxes[i + 1:]:
                if a.x < b.right + 12 and b.x < a.right + 12 and a.y < b.bottom + 12 and b.y < a.bottom + 12:
                    warnings.append(f'{a.name} chồng/sát {b.name}')
        for e in (i for i in self.items if isinstance(i, Edge)):
            pts = e.path_points()
            for p, q in zip(pts, pts[1:]):
                for bx in boxes:
                    if bx in (e.a, e.b):
                        continue
                    x0, x1 = sorted((p[0], q[0]))
                    y0, y1 = sorted((p[1], q[1]))
                    if x0 < bx.right - 2 and x1 > bx.x + 2 and y0 < bx.bottom - 2 and y1 > bx.y + 2:
                        warnings.append(f'Đường {e.a.name}→{e.b.name} cắt qua {bx.name}')
        return warnings

    def svg(self):
        FONTS.used = {key: set() for key in FONT_FILES}   # mỗi sơ đồ chỉ nhúng ký tự của chính nó
        layers = {'frame': [], 'edge': [], 'box': [], 'label': [], 'top': []}
        for item in self.items:
            if isinstance(item, Package):
                layers['frame'].append(item.svg())
            elif isinstance(item, (Edge, Tree)):
                layers['edge'].append(item.svg())
                layers['label'].append(item.labels_svg())
            elif isinstance(item, Box):
                layers['box'].append(item.svg())
            elif isinstance(item, tuple) and item[0] == 'legend':
                layers['top'].append(legend_svg(*item[1:])[0])
            else:
                layers['top'].append(item.svg())
        body = '\n'.join([self.header_svg()] + [s for k in layers for s in layers[k] if s])
        css = FONTS.css()
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
                f'width="{self.width}" height="{self.height}">\n'
                f'<!-- Sinh tự động bởi tools/build_diagrams.py; sửa nội dung trong tools/diagrams_template2.py -->\n'
                f'<style>{css} text{{font-family:\'{FAMILY}\',Inter,Arial,sans-serif;}}</style>\n'
                f'<rect width="100%" height="100%" fill="#ffffff"/>\n{body}\n</svg>\n')


# ----------------------------------------------------------------------------- sơ đồ tuần tự

SEQ_ROW = 44          # khoảng cách dọc giữa hai thông điệp
ACT_W = 14            # độ rộng thanh kích hoạt


def step_badge(cx, cy, number):
    """Vòng tròn số bước, khớp với danh sách bước trong báo cáo."""
    return [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" fill="{ACCENT}"/>',
            text_svg(cx, cy + SIZE['step'] * 0.36, [Seg(str(number), '#ffffff', 600)], SIZE['step'], 'middle')]


def wrap_name(name, max_w, size, weight=600):
    """Ngắt tên lớp tại ranh giới chữ hoa (CamelCase) hoặc khoảng trắng để vừa max_w."""
    words = []                       # (phần chữ, có khoảng trắng đứng trước)
    for n, token in enumerate(name.split(' ')):
        start = 0
        for i in range(1, len(token)):
            if token[i].isupper() and token[i - 1].islower():
                words.append((token[start:i], start == 0 and n > 0)); start = i
        words.append((token[start:], start == 0 and n > 0))
    lines, current = [], ''
    for w, spaced in words:
        candidate = current + (' ' if spaced else '') + w if current else w
        if current and FONTS.width(candidate, size, weight) > max_w:
            lines.append(current); current = w
        else:
            current = candidate
    lines.append(current)
    return lines


def msg_segs(text, kind):
    """Nhãn thông điệp: tên phương thức đậm màu chữ, tham số và giá trị trả về màu xám."""
    if kind == 'ret':
        return [Seg(text, MUTED, 400, 'italic')]
    paren = text.find('(')
    if paren > 0 and text.endswith(')') and ' ' not in text[:paren]:
        return [Seg(text[:paren + 1]), Seg(text[paren + 1:-1], MUTED), Seg(')')]
    return [Seg(text)]


class Sequence:
    """Sơ đồ tuần tự trên một Diagram: đường đời, thông điệp, thanh kích hoạt, khung alt/opt/loop/break/ref.

    Dùng theo thứ tự thời gian: msg(), act()/end(), frame()/branch()/close(), rồi finish().
    """

    def __init__(self, d, parts, top=210, max_w=124, row=SEQ_ROW):
        self.d, self.row = d, row
        heads = []
        for key, name, kind in parts:
            lines = wrap_name(name, max_w, SIZE['lifeline'])
            w = max(FONTS.width(l, SIZE['lifeline'], 600) for l in lines) + 26
            heads.append((key, lines, kind, max(w, 96)))
        gap = (d.width - 120 - sum(h[3] for h in heads)) / (len(heads) - 1)
        rows = max(len(h[1]) for h in heads)
        self.head_h = 22 + rows * 24
        self.top = top
        self.parts, x = {}, 60
        for key, lines, kind, w in heads:
            self.parts[key] = dict(x=x, w=w, cx=x + w / 2, lines=lines, kind=kind)
            x += w + gap
        self.y = top + self.head_h + 46
        self.open = {k: [] for k in self.parts}
        self.bars, self.out, self.frames = [], [], []
        d.add(self)

    # Vị trí
    def cx(self, key):
        return self.parts[key]['cx']

    def edge_x(self, key, toward):
        """Điểm chạm vào thanh kích hoạt đang mở (nếu có) ở phía hướng tới."""
        depth = len(self.open[key])
        if not depth:
            return self.cx(key)
        shift = (depth - 1) * 6      # thanh lồng nhau lệch phải 6 đơn vị mỗi tầng
        side = ACT_W / 2 if toward > self.cx(key) else -ACT_W / 2
        return self.cx(key) + shift + side

    # Kích hoạt
    def act(self, key):
        self.open[key].append(self.y - 14)

    def end(self, key, pad=10):
        y0 = self.open[key].pop()
        self.bars.append((key, len(self.open[key]), y0, self.y - self.row + pad))

    # Thông điệp
    def msg(self, a, b, text, kind='call', step=None):
        y = self.y
        if a == b:
            x = self.cx(a) + ACT_W / 2 + max(len(self.open[a]) - 1, 0) * 6
            pts = [(x, y - 8), (x + 46, y - 8), (x + 46, y + 18), (x + 2, y + 18)]
            line, head, _ = HEADS[kind]
            dash = ' stroke-dasharray="8 6"' if line == 'dash' else ''
            h_svg, h_len = head_svg(head, pts[-1], (-1, 0))
            body = _trim(pts, True, h_len)
            self.out.append(f'<path d="{rounded_path(body, 8)}" fill="none" stroke="{INK}" stroke-width="{STROKE}"{dash}/>')
            self.out.append(h_svg)
            width = seg_width(msg_segs(text, kind), SIZE['msg']) + (32 if step else 0)
            if x + 58 + width > self.d.width - 40:           # sắp tràn lề phải: đặt nhãn bên trái đường đời
                lx = self.cx(a) - ACT_W - 12
                if step:
                    self.out += step_badge(lx - 12, y + 5, step); lx -= 32
                self.out.append(text_svg(lx, y + 11, msg_segs(text, kind), SIZE['msg'], 'end', halo=True))
            else:
                lx = x + 58
                if step:
                    self.out += step_badge(lx + 12, y + 5, step); lx += 32
                self.out.append(text_svg(lx, y + 11, msg_segs(text, kind), SIZE['msg'], halo=True))
            self.y += self.row + 22
            return
        xa = self.edge_x(a, self.cx(b))
        xb = self.edge_x(b, self.cx(a))
        line, head, _ = HEADS[kind]
        direction = 1 if xb > xa else -1
        h_svg, h_len = head_svg(head, (xb, y), (direction, 0))
        body = _trim([(xa, y), (xb, y)], True, h_len)
        dash = ' stroke-dasharray="8 6"' if line == 'dash' else ''
        self.out.append(f'<path d="M{body[0][0]:.1f},{y} L{body[1][0]:.1f},{y}" stroke="{INK}" stroke-width="{STROKE}"{dash}/>')
        self.out.append(h_svg)
        lx, anchor = (xa + 12, 'start') if direction > 0 else (xa - 12, 'end')
        width = seg_width(msg_segs(text, kind), SIZE['msg']) + (30 if step else 0)
        if direction < 0 and lx - width < 50:              # sắp tràn lề trái: đặt nhãn phía đích
            lx, anchor, direction = xb + 12, 'start', 1
        elif direction > 0 and lx + width > self.d.width - 50:
            lx, anchor, direction = xb - 12, 'end', -1
        if step:
            bx = lx + 12 if direction > 0 else lx - 12
            self.out += step_badge(bx, y - 18, step)
            lx += 30 * direction
        self.out.append(text_svg(lx, y - 11, msg_segs(text, kind), SIZE['msg'], anchor, halo=True))
        self.y += self.row

    def gap(self, dy=16):
        self.y += dy

    def note(self, key, lines, dx=24):
        """Ghi chú xám bên phải đường đời."""
        self.out.append(Note(self.cx(key) + dx, self.y - 26, lines).svg())
        self.y += len(lines) * 30 + 14

    # Khung tương tác
    def frame(self, kind, cond, keys, pad=86):
        xs = [self.cx(k) for k in keys]
        f = dict(kind=kind, cond=cond, x0=max(40, min(xs) - pad), x1=min(self.d.width - 40, max(xs) + pad),
                 y0=self.y - 26, branches=[])
        self.frames.append(f)
        self.y += 36
        return f

    def branch(self, f, cond):
        f['branches'].append((self.y - 22, cond))
        self.y += 40

    def close(self, f):
        f['y1'] = self.y - 16
        self.y += 24

    def ref(self, text, keys, pad=86):
        f = self.frame('ref', None, keys, pad)
        f['text'] = text
        self.y += 18
        self.close(f)

    def finish(self, bottom_pad=150):
        self.bottom = self.y
        self.d.height = int(self.y + bottom_pad)

    # Vẽ
    def _frame_svg(self, f, part):
        """part='box': khung và vạch nhánh; part='text': nhãn, vẽ sau thanh kích hoạt để không bị che."""
        if part == 'box':
            out = [f'<rect x="{f["x0"]:.1f}" y="{f["y0"]:.1f}" width="{f["x1"] - f["x0"]:.1f}" '
                   f'height="{f["y1"] - f["y0"]:.1f}" rx="10" fill="none" stroke="{FAINT}" stroke-width="1.5"/>']
            out += [f'<line x1="{f["x0"]}" y1="{y:.1f}" x2="{f["x1"]}" y2="{y:.1f}" stroke="{FAINT}" '
                    f'stroke-width="1.4" stroke-dasharray="7 5"/>' for y, _ in f['branches']]
            return '\n'.join(out)
        return self._frame_text(f)

    def _frame_text(self, f):
        out = []
        tag_w = FONTS.width(f['kind'], SIZE['msg'], 600) + 26
        x0, y0 = f['x0'], f['y0']
        out.append(f'<path d="M{x0 + 10},{y0} H{x0 + tag_w} V{y0 + 20} L{x0 + tag_w - 10},{y0 + 30} H{x0} V{y0 + 10} '
                   f'Q{x0},{y0} {x0 + 10},{y0} Z" fill="{FILL["value"]}" stroke="{FAINT}" stroke-width="1.5"/>')
        out.append(text_svg(x0 + 11, y0 + 21, [Seg(f['kind'], INK, 600)], SIZE['msg']))
        if f.get('text'):
            out.append(text_svg((f['x0'] + f['x1']) / 2, (f['y0'] + f['y1']) / 2 + 12,
                                [Seg(f['text'], INK)], SIZE['msg'], 'middle'))
        if f['cond']:
            out.append(text_svg(x0 + tag_w + 12, y0 + 21, [Seg(f'[{f["cond"]}]', MUTED, 400, 'italic')],
                                SIZE['msg'], halo=True))
        for y, cond in f['branches']:
            out.append(text_svg(x0 + 14, y + 21, [Seg(f'[{cond}]', MUTED, 400, 'italic')], SIZE['msg'], halo=True))
        return '\n'.join(out)

    def _head_svg(self, key):
        part = self.parts[key]
        x, w, y, h = part['x'], part['w'], self.top, self.head_h
        ghost = part['kind'] == 'ghost'
        fill = FILL.get(part['kind'], '#ffffff')
        dash = ' stroke-dasharray="7 5"' if ghost else ''
        out = [f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="8" fill="{fill}" '
               f'stroke="{FAINT if ghost else INK}" stroke-width="{STROKE}"{dash}/>']
        style = 'italic' if part['kind'] == 'interface' else 'normal'
        n = len(part['lines'])
        first = y + h / 2 - (n - 1) * 12
        for i, line in enumerate(part['lines']):
            out.append(text_svg(part['cx'], first + i * 24 + SIZE['lifeline'] * 0.36,
                                [Seg(line, MUTED if ghost else INK, 600, style)], SIZE['lifeline'], 'middle'))
        return '\n'.join(out)

    def svg(self):
        out = [self._frame_svg(f, 'box') for f in self.frames]
        for key, part in self.parts.items():
            out.append(f'<line x1="{part["cx"]:.1f}" y1="{self.top + self.head_h}" x2="{part["cx"]:.1f}" '
                       f'y2="{self.bottom:.1f}" stroke="{FAINT}" stroke-width="1.3" stroke-dasharray="6 6"/>')
        for key, depth, y0, y1 in self.bars:
            x = self.cx(key) - ACT_W / 2 + depth * 6
            out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{ACT_W}" height="{max(y1 - y0, 16):.1f}" '
                       f'fill="#ffffff" stroke="{INK}" stroke-width="1.4"/>')
        out += [self._frame_svg(f, 'text') for f in self.frames]
        out += self.out
        out += [self._head_svg(k) for k in self.parts]
        return '\n'.join(out)
