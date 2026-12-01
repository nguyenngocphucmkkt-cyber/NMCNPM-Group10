"""Regression checks for the generated SVG's embedded fonts."""
import base64
import io
import re
import unittest
import xml.etree.ElementTree as ET

from fontTools.ttLib import TTFont

from diagram_kit import Diagram, Sequence


class SequenceFontTests(unittest.TestCase):
    def test_embedded_fonts_cover_message_labels_and_step_numbers(self):
        diagram = Diagram('01', 'AAA', 'BBB')
        sequence = Sequence(diagram, [('a', 'AAA', 'service'), ('b', 'BBB', 'service')])
        sequence.msg('a', 'b', 'query(ownerId, requestId): ảnh đã chọn…', step=8)
        sequence.msg('b', 'a', 'kết quả ≤ 1.024 ảnh', 'ret')
        sequence.finish()
        svg = diagram.svg()
        fonts = {}
        for weight, style, encoded in re.findall(
            r'font-weight:(\d+);font-style:(\w+);src:url\(data:font/woff;base64,([^)]*)\)', svg
        ):
            with TTFont(io.BytesIO(base64.b64decode(encoded))) as font:
                fonts[(weight, style)] = set(font.getBestCmap())

        for span in ET.fromstring(svg).iter():
            if span.tag.endswith('tspan'):
                key = (span.get('font-weight', '400'), span.get('font-style', 'normal'))
                with self.subTest(text=span.text, font=key):
                    self.assertIn(key, fonts)
                    missing = {ch for ch in span.text or '' if ord(ch) not in fonts[key]}
                    self.assertFalse(missing, f'Font subset misses {missing!r}')


if __name__ == '__main__':
    unittest.main()
