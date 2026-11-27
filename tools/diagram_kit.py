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
            out.append(f'<rect x="{cx + 21}" y="{cy - 22}" width="14" height="30" fill="{BAR_FILL}" '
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

SEQ_ROW = 44          # khoảng cách giữa hai mũi tên liên tiếp có nhãn một dòng
ACT_W = 14            # độ rộng thanh kích hoạt
SEQ_MARGIN = 40       # lề trái/phải của hàng đường đời
LABEL_LINE = 23       # chiều cao một dòng nhãn thông điệp
LABEL_PAD = 14        # khoảng cách từ đầu mũi tên tới nhãn
BADGE_W = 30          # vòng tròn số bước và khoảng trống sau nó
LOOP_W = 40           # độ rộng vòng tự gọi
LIFELINE = '#aab3be'
BAR_FILL = '#eef3fa'
RET_INK = MUTED       # mũi tên trả về nhạt hơn mũi tên gọi
LONG_WORD = 240       # cụm chữ dài hơn mức này được ngắt dòng sau dấu '('


def step_badge(cx, cy, number):
    """Vòng tròn số bước, khớp với danh sách bước trong báo cáo."""
    return [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="11.5" fill="{ACCENT}"/>',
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


def wrap_segs(segs, max_w, size):
    """Ngắt nhãn thành ít dòng nhất vừa max_w, rồi thu hẹp bề rộng ngắt để các dòng dài gần bằng nhau."""
    lines = _wrap_greedy(segs, max_w, size)
    if len(lines) > 1:
        lo, hi = max(seg_width(l, size) for l in _wrap_greedy(segs, 1, size)), max_w
        for _ in range(20):
            mid = (lo + hi) / 2
            if len(_wrap_greedy(segs, mid, size)) > len(lines):
                lo = mid
            else:
                hi = mid
        lines = _wrap_greedy(segs, hi, size)
    return lines


def _wrap_greedy(segs, max_w, size):
    """Ngắt nhãn nhiều kiểu chữ thành các dòng không rộng quá max_w, giữ kiểu chữ của từng ký tự."""
    chars = [(ch, (s.fill, s.weight, s.style)) for s in segs for ch in s.text]

    def to_segs(cs):
        out = []
        for ch, st in cs:
            if out and (out[-1].fill, out[-1].weight, out[-1].style) == st:
                out[-1].text += ch
            else:
                out.append(Seg(ch, *st))
        return out

    words, cur = [], []                              # tách theo khoảng trắng
    for ch, st in chars:
        if ch == ' ':
            if cur:
                words.append(cur); cur = []
        else:
            cur.append((ch, st))
    if cur:
        words.append(cur)
    tokens = []                                      # (ký tự, có khoảng trắng đứng trước)
    for n, word in enumerate(words):
        cut = next((i + 1 for i, (ch, _) in enumerate(word) if ch == '('), None)
        if cut and cut < len(word) and seg_width(to_segs(word), size) > LONG_WORD:   # cụm quá dài: ngắt sau '('
            tokens += [(word[:cut], n > 0), (word[cut:], False)]
        else:
            tokens.append((word, n > 0))
    lines, line = [], []
    for tok, spaced in tokens:
        gap = [(' ', line[-1][1])] if line and spaced else []
        cand = line + gap + tok if line else tok
        if line and seg_width(to_segs(cand), size) > max_w:
            lines.append(line); line = tok
        else:
            line = cand
    lines.append(line)
    return [to_segs(l) for l in lines]


class Sequence:
    """Sơ đồ tuần tự trên một Diagram: đường đời, thông điệp, thanh kích hoạt, khung alt/opt/loop/break/ref.

    Gọi theo thứ tự thời gian: msg(), act()/end(), frame()/branch()/close(), ref(), rồi finish().
    Các lệnh chỉ được ghi lại; finish() mới dàn trang: giãn cột theo độ dài nhãn, ngắt dòng nhãn khi
    thiếu chỗ, tính chiều cao và cho mỗi khung ôm vừa nội dung của nó.
    """

    def __init__(self, d, parts, top=210, max_w=104, row=SEQ_ROW):
        self.d, self.row, self.top = d, row, top
        self.keys = [p[0] for p in parts]
        self.parts = {}
        for key, name, kind in parts:
            lines = wrap_name(name, max_w, SIZE['lifeline'])
            w = max(max(FONTS.width(l, SIZE['lifeline'], 600) for l in lines) + 24, 92)
            self.parts[key] = dict(w=w, lines=lines, kind=kind)
        self.head_h = 22 + max(len(p['lines']) for p in self.parts.values()) * 24
        self.ops = []
        d.add(self)

    # Ghi lệnh
    def msg(self, a, b, text, kind='call', step=None):
        self.ops.append(('msg', a, b, text, kind, step))

    def act(self, key):
        self.ops.append(('act', key))

    def end(self, key):
        self.ops.append(('end', key))

    def gap(self, dy=16):
        self.ops.append(('gap', dy))

    def frame(self, kind, cond, keys, pad=None):
        """pad giữ để tương thích; lề khung nay tự tính theo nội dung."""
        f = dict(kind=kind, cond=cond, keys=keys, branches=[], text=None)
        self.ops.append(('frame', f))
        return f

    def branch(self, f, cond):
        self.ops.append(('branch', f, cond))

    def close(self, f):
        self.ops.append(('close', f))

    def ref(self, text, keys, pad=None):
        f = self.frame('ref', None, keys)
        f['text'] = text
        self.close(f)

    # Dàn trang
    def cx(self, key):
        return self.parts[key]['cx']

    def _room_for(self, text, kind, step, most=6):
        """Bề rộng tối thiểu để nhãn vừa trong 1, 2, … most dòng (kể cả số bước)."""
        segs, size = msg_segs(text, kind), SIZE['msg']
        full = seg_width(segs, size)
        widest = max(seg_width(l, size) for l in _wrap_greedy(segs, 1, size))   # cụm không ngắt được
        out = []
        for m in range(1, most + 1):
            lo, hi = widest, full + 1
            for _ in range(18):
                mid = (lo + hi) / 2
                if len(_wrap_greedy(segs, mid, size)) > m:
                    lo = mid
                else:
                    hi = mid
            out.append(hi + (BADGE_W if step else 0))
        return out

    def _layout_x(self):
        """Đặt tâm đường đời: khoảng cách đủ cho nhãn dài nhất giữa hai cột, phần dư chia cho cột hẹp."""
        keys, idx = self.keys, {k: i for i, k in enumerate(self.keys)}
        w = [self.parts[k]['w'] for k in keys]
        base = [(w[i] + w[i + 1]) / 2 + 16 for i in range(len(keys) - 1)]
        reqs = []                                   # (cột đầu, cột cuối, độ rộng nhãn, phần cộng thêm)
        for op in self.ops:
            if op[0] != 'msg':
                continue
            _, a, b, text, kind, step = op
            if a != b:                              # nhãn tự gọi tự chọn bên còn chỗ, không cần giãn cột
                i, j = sorted((idx[a], idx[b]))
                reqs.append((i, j, self._room_for(text, kind, step), 2 * LABEL_PAD + ACT_W))
        reqs.sort(key=lambda r: r[1] - r[0])
        avail = self.d.width - 2 * SEQ_MARGIN - w[0] / 2 - w[-1] / 2

        g = list(base)
        if sum(g) > avail:                          # quá nhiều đường đời: co đều khoảng tối thiểu
            g = [x * avail / sum(g) for x in g]

        def lines(i, j, need, extra):               # số dòng của nhãn với khoảng cột hiện tại
            room = sum(g[i:j]) - extra
            return next((m + 1 for m, r in enumerate(need) if r <= room), len(need) + 1)

        while True:                                 # bớt từng dòng, ưu tiên nhãn nhiều dòng và tốn ít chỗ
            spare = avail - sum(g)
            options = []
            for i, j, need, extra in reqs:
                n = lines(i, j, need, extra)
                if n > 1:
                    cost = need[n - 2] + extra - sum(g[i:j]) + 0.5
                    if cost <= spare:
                        options.append((cost / n, cost, i, j))
            if not options:
                break
            _, cost, i, j = min(options)
            for k in range(i, j):
                g[k] += cost / (j - i)
        lo, hi = 0, avail                           # nâng các khoảng hẹp lên cùng một mức cho đều
        for _ in range(60):
            mid = (lo + hi) / 2
            if sum(max(x, mid) for x in g) > avail:
                hi = mid
            else:
                lo = mid
        g = [max(x, lo) for x in g]
        x = SEQ_MARGIN + w[0] / 2 + max(0, avail - sum(g)) / 2
        for i, k in enumerate(keys):
            self.parts[k]['cx'] = x
            self.parts[k]['x'] = x - w[i] / 2
            if i < len(g):
                x += g[i]

    def _edge_x(self, key, toward):
        """Điểm chạm vào thanh kích hoạt đang mở (nếu có) ở phía hướng tới."""
        depth = len(self.open[key])
        if not depth:
            return self.cx(key)
        side = ACT_W / 2 if toward > self.cx(key) else -ACT_W / 2
        return self.cx(key) + (depth - 1) * 6 + side

    def _extend(self, x0, x1):
        for f in self.stack:
            f['cmin'] = min(f['cmin'], x0)
            f['cmax'] = max(f['cmax'], x1)

    def _label(self, lx, top, lines, anchor, step):
        """Nhãn nhiều dòng có nền trắng; lx là mép trái (anchor='start') hoặc mép phải ('end')."""
        size = SIZE['msg']
        width = max(seg_width(l, size) for l in lines) + (BADGE_W if step else 0)
        x0 = lx if anchor == 'start' else lx - width
        self.masks.append((x0 - 5, top - 1, width + 10, len(lines) * LABEL_LINE + 2))
        tx = x0 + (BADGE_W if step else 0)
        if step:
            self.texts.append(('step', x0 + 11.5, top + LABEL_LINE / 2, step))
        for i, l in enumerate(lines):
            self.texts.append(('text', tx, top + 16 + i * LABEL_LINE, l))
        self._extend(x0, x0 + width)

    def _msg(self, a, b, text, kind, step, opens_target):
        y, size = self.y, SIZE['msg']
        line, head, _ = HEADS[kind]
        ink = RET_INK if kind == 'ret' else INK
        dash = ' stroke-dasharray="7 5"' if line == 'dash' else ''
        if a == b:
            self._self_msg(a, text, kind, step, ink, head, dash)
            return
        xa = self._edge_x(a, self.cx(b))
        if opens_target:                       # thanh của đích bắt đầu ngay tại mũi tên gọi
            self.open[b].append(None)
        xb = self._edge_x(b, self.cx(a))
        if opens_target:
            self.open[b].pop()
        direction = 1 if xb > xa else -1
        lines = wrap_segs(msg_segs(text, kind), abs(xb - xa) - 2 * LABEL_PAD - (BADGE_W if step else 0), size)
        arrow_y = y + len(lines) * LABEL_LINE + 6
        h_svg, h_len = head_svg(head, (xb, arrow_y), (direction, 0))
        body = _trim([(xa, arrow_y), (xb, arrow_y)], True, h_len)
        self.arrows.append(f'<path d="M{body[0][0]:.1f},{arrow_y:.1f} L{body[1][0]:.1f},{arrow_y:.1f}" '
                           f'stroke="{ink}" stroke-width="{STROKE}"{dash}/>')
        self.arrows.append(h_svg.replace(INK, ink))
        if direction > 0:
            self._label(xa + LABEL_PAD, y, lines, 'start', step)
        else:
            self._label(xa - LABEL_PAD, y, lines, 'end', step)
        self._extend(min(xa, xb), max(xa, xb))
        self.last_y = arrow_y
        self.y = arrow_y + self.row - LABEL_LINE - 6

    def _self_msg(self, a, text, kind, step, ink, head, dash):
        """Vòng tự gọi bên phải thanh kích hoạt; lật sang trái khi bên phải không đủ chỗ cho nhãn."""
        y, size = self.y, SIZE['msg']
        segs, badge = msg_segs(text, kind), (BADGE_W if step else 0)
        shift = max(len(self.open[a]) - 1, 0) * 6
        pos = self.keys.index(a)
        right_x = self.cx(a) + ACT_W / 2 + shift
        right_lim = next((self.cx(k) - ACT_W / 2 - 10 for k in self.keys[pos + 1:] if self.open[k]),
                         self.d.width - 30)
        left_x = self.cx(a) - ACT_W / 2 + shift if self.open[a] else self.cx(a)
        left_lim = next((self.cx(k) + ACT_W / 2 + 10 for k in reversed(self.keys[:pos]) if self.open[k]), 30)
        right = wrap_segs(segs, right_lim - (right_x + LOOP_W + 12) - badge, size)
        left = wrap_segs(segs, (left_x - LOOP_W - 12) - left_lim - badge, size)
        side = -1 if len(left) < len(right) else 1
        lines = left if side < 0 else right
        x = left_x if side < 0 else right_x
        y0 = y + 12
        y1 = y0 + max(24, len(lines) * LABEL_LINE - 4)
        pts = [(x, y0), (x + side * LOOP_W, y0), (x + side * LOOP_W, y1), (x + side * 2, y1)]
        h_svg, h_len = head_svg(head, pts[-1], (-side, 0))
        self.arrows.append(f'<path d="{rounded_path(_trim(pts, True, h_len), 8)}" fill="none" '
                           f'stroke="{ink}" stroke-width="{STROKE}"{dash}/>')
        self.arrows.append(h_svg.replace(INK, ink))
        if side > 0:
            self._label(x + LOOP_W + 12, y, lines, 'start', step)
        else:
            self._label(x - LOOP_W - 12, y, lines, 'end', step)
        self._extend(min(x, x + side * LOOP_W), max(x, x + side * LOOP_W))
        self.last_y = y1
        self.y = max(y1, y + len(lines) * LABEL_LINE) + self.row - LABEL_LINE - 6

    def _close_frame(self, f):
        """Khung ôm các đường đời đã nêu, toàn bộ nội dung bên trong và dòng tiêu đề của nó."""
        xs = [self.cx(k) for k in f['keys']]
        x0 = min(min(xs) - 30, f['cmin'] - 16)
        x1 = max(max(xs) + 30, f['cmax'] + 16)
        tag_w = FONTS.width(f['kind'], SIZE['msg'], 600) + 26
        head_w = tag_w + (FONTS.width(f'[{f["cond"]}]', SIZE['msg'], 400, 'italic') + 26 if f['cond'] else 0)
        for _, cond in f['branches']:
            head_w = max(head_w, FONTS.width(f'[{cond}]', SIZE['msg'], 400, 'italic') + 30)
        if f['text']:
            head_w = max(head_w, 2 * tag_w + FONTS.width(f['text'], SIZE['msg']) + 30)
        x1 = max(x1, x0 + head_w)
        lim0, lim1 = 22, self.d.width - 22
        if x1 > lim1:
            x0, x1 = max(lim0, x0 - (x1 - lim1)), lim1
        f['x0'], f['x1'] = max(lim0, x0), x1
        f['tag_w'] = tag_w

    def finish(self, legend=None):
        """Dàn trang; legend là danh sách ký hiệu chú giải đặt ngay dưới đường đời."""
        self._layout_x()
        self.open = {k: [] for k in self.keys}
        self.bars, self.arrows, self.masks, self.texts, self.frames, self.stack = [], [], [], [], [], []
        self.y = self.top + self.head_h + 22
        self.last_y = self.y
        ops = self.ops
        for n, op in enumerate(ops):
            kind = op[0]
            if kind == 'msg':
                nxt = ops[n + 1] if n + 1 < len(ops) else None
                opens = nxt is not None and nxt[0] == 'act' and nxt[1] == op[2] and op[1] != op[2]
                self._msg(*op[1:], opens_target=opens)
            elif kind == 'act':
                self.open[op[1]].append(self.last_y)
            elif kind == 'end':
                y0 = self.open[op[1]].pop()
                self.bars.append((op[1], len(self.open[op[1]]), y0, self.last_y))
            elif kind == 'gap':
                self.y += op[1]
            elif kind == 'frame':
                f = op[1]
                f.update(y0=self.y, cmin=float('inf'), cmax=float('-inf'))
                self.frames.append(f)
                self.stack.append(f)
                self.y += 30 + (32 if f['text'] else 12)
            elif kind == 'branch':
                f = op[1]
                f['branches'].append((self.y - 4, op[2]))
                self.y += 36
            elif kind == 'close':
                f = op[1]
                f['y1'] = self.y - (6 if f['text'] else 0)
                self.stack.remove(f)
                if f['text']:
                    f['cmin'] = min(f['cmin'], min(self.cx(k) for k in f['keys']))
                    f['cmax'] = max(f['cmax'], max(self.cx(k) for k in f['keys']))
                self._close_frame(f)
                self._extend(f['x0'] - 12, f['x1'] + 12)     # khung ngoài ôm khung trong
                self.y = f['y1'] + 14
        for key, stack in self.open.items():                 # thanh chưa end(): kéo tới thông điệp cuối
            while stack:
                y0 = stack.pop()
                self.bars.append((key, len(stack), y0, self.last_y))
        self.bottom = self.y + 6
        self.d.height = int(self.bottom + 40)
        if legend:
            y = self.bottom + 34
            self.d.add(('legend', 60, y, self.d.width - 120, legend))
            self.d.height = int(legend_svg(60, y, self.d.width - 120, legend)[1] + 26)

    # Vẽ
    def _frame_box(self, f):
        out = [f'<rect x="{f["x0"]:.1f}" y="{f["y0"]:.1f}" width="{f["x1"] - f["x0"]:.1f}" '
               f'height="{f["y1"] - f["y0"]:.1f}" rx="6" fill="none" stroke="{FAINT}" stroke-width="1.5"/>']
        out += [f'<line x1="{f["x0"]:.1f}" y1="{y:.1f}" x2="{f["x1"]:.1f}" y2="{y:.1f}" stroke="{FAINT}" '
                f'stroke-width="1.4" stroke-dasharray="7 5"/>' for y, _ in f['branches']]
        return '\n'.join(out)

    def _frame_text(self, f):
        size, out = SIZE['msg'], []
        x0, y0, tag_w = f['x0'], f['y0'], f['tag_w']
        out.append(f'<path d="M{x0 + 6:.1f},{y0:.1f} H{x0 + tag_w:.1f} V{y0 + 20:.1f} L{x0 + tag_w - 10:.1f},{y0 + 30:.1f} '
                   f'H{x0:.1f} V{y0 + 6:.1f} Q{x0:.1f},{y0:.1f} {x0 + 6:.1f},{y0:.1f} Z" fill="{FILL["value"]}" '
                   f'stroke="{FAINT}" stroke-width="1.5"/>')
        out.append(text_svg(x0 + 11, y0 + 21, [Seg(f['kind'], INK, 600)], size))
        labels = []
        if f['cond']:
            labels.append((x0 + tag_w + 12, y0 + 21, f'[{f["cond"]}]'))
        labels += [(x0 + 14, y + 23, f'[{cond}]') for y, cond in f['branches']]
        for x, y, text in labels:
            w = FONTS.width(text, size, 400, 'italic')
            out.append(f'<rect x="{x - 5:.1f}" y="{y - 17:.1f}" width="{w + 10:.1f}" height="23" fill="#ffffff"/>')
            out.append(text_svg(x, y, [Seg(text, MUTED, 400, 'italic')], size))
        if f['text']:
            cx, cy = (f['x0'] + f['x1']) / 2, (f['y0'] + f['y1']) / 2 + 7
            w = FONTS.width(f['text'], size)
            out.append(f'<rect x="{cx - w / 2 - 6:.1f}" y="{cy - 18:.1f}" width="{w + 12:.1f}" height="25" fill="#ffffff"/>')
            out.append(text_svg(cx, cy, [Seg(f['text'], INK)], size, 'middle'))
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
        out = [self._frame_box(f) for f in self.frames]
        for key in self.keys:
            x = self.cx(key)
            out.append(f'<line x1="{x:.1f}" y1="{self.top + self.head_h}" x2="{x:.1f}" y2="{self.bottom:.1f}" '
                       f'stroke="{LIFELINE}" stroke-width="1.2" stroke-dasharray="5 6"/>')
        out += [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="#ffffff"/>'
                for x, y, w, h in self.masks]
        for key, depth, y0, y1 in self.bars:
            x = self.cx(key) - ACT_W / 2 + depth * 6
            out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{ACT_W}" height="{max(y1 - y0, 16):.1f}" '
                       f'fill="{BAR_FILL}" stroke="{INK}" stroke-width="1.4"/>')
        out += self.arrows
        out += [self._frame_text(f) for f in self.frames]
        # Diagram.svg() resets the font subset before rendering each diagram.
        # Render cached labels here so their glyphs enter that diagram's subset.
        for kind, x, y, content in self.texts:
            if kind == 'step':
                out += step_badge(x, y, content)
            else:
                out.append(text_svg(x, y, content, SIZE['msg']))
        out += [self._head_svg(k) for k in self.keys]
        return '\n'.join(out)
