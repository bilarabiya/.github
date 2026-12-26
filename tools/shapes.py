from pathlib import Path

import uharfbuzz as hb

FONT = Path(__file__).with_name("ArefRuqaa-Regular.ttf")
FACE = hb.Face(hb.Blob.from_file_path(str(FONT)))
COLORS = {
    "light": {"ink": "#1d2b2f", "gold": "#a8742a"},
    "dark": {"ink": "#efe7d8", "gold": "#d3a55c"},
}


class Word:
    def __init__(self, text, size):
        font = hb.Font(FACE)
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer)
        self.scale = size / FACE.upem
        self.parts = []
        self.points = []
        funcs = hb.DrawFuncs()
        funcs.set_move_to_func(lambda x, y, _: self.add("M", x, y))
        funcs.set_line_to_func(lambda x, y, _: self.add("L", x, y))
        funcs.set_quadratic_to_func(lambda a, b, x, y, _: self.add("Q", a, b, x, y))
        funcs.set_cubic_to_func(lambda a, b, c, d, x, y, _: self.add("C", a, b, c, d, x, y))
        funcs.set_close_path_func(lambda _: self.parts.append("Z"))
        self.pen = 0
        for info, place in zip(buffer.glyph_infos, buffer.glyph_positions):
            if info.codepoint == 0:
                raise ValueError(f"the font has no letter for part of {text}")
            self.shift = (self.pen + place.x_offset, place.y_offset)
            font.draw_glyph(info.codepoint, funcs, None)
            self.pen += place.x_advance
        xs = [x for x, _ in self.points]
        ys = [y for _, y in self.points]
        self.left, self.right = min(xs), max(xs)
        self.top, self.bottom = min(ys), max(ys)
        self.width = self.right - self.left

    def add(self, kind, *numbers):
        pairs = []
        for x, y in zip(numbers[::2], numbers[1::2]):
            point = ((x + self.shift[0]) * self.scale, -(y + self.shift[1]) * self.scale)
            pairs.append(f"{point[0]:.2f} {point[1]:.2f}")
            self.points.append(point)
        self.parts.append(kind + " ".join(pairs))

    def draw(self, left, baseline, color):
        return (
            f'<path transform="translate({left - self.left:.2f} {baseline:.2f})" '
            f'fill="{color}" d="{"".join(self.parts)}"/>'
        )


def star(x, y, half, stroke, color):
    side = 2 * half
    square = f'<rect x="{-half}" y="{-half}" width="{side}" height="{side}"'
    return (
        f'<g transform="translate({x:.2f} {y:.2f})" fill="none" stroke="{color}" stroke-width="{stroke}">'
        f'{square}/>{square} transform="rotate(45)"/>'
        f'<circle r="{half * 0.29:.2f}" fill="{color}" stroke="none"/></g>'
    )


def page(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
        f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{body}</svg>\n"
    )
