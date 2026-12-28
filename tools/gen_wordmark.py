#!/usr/bin/env python3
"""Draw the second MoonWalk wordmark, and a W icon in the same letters, into src/static/.

Usage: gen_wordmark.py [OUT_DIR]

The letters are those of the MOONWALK subtitle drawn for the boot screen (moonwalk-firmware, commit f645674), which
follow Sony's WALKMAN lettering. Each picture is written as SVG and PNG.
"""
import math
import struct
import sys
import zlib
from pathlib import Path

BRANDING = Path(__file__).resolve().parent.parent / "src/static"
NAME_GAP = 2.2                  # between letters, on the letters' own cap height of 20
WHITE = (247, 251, 255)
NAVY = (10, 14, 25)

# The letters follow Sony's WALKMAN lettering, measured on a cap height of 20: wide, with slanted legs,
# flat bars and rounded corners. Each letter is (outlines, holes); each of those is a polygon and a corner radius.
TH, TV, D, RUN = 3.6, 6.2, 6.4, 9.5         # flat bar, upright stem, diagonal (measured across), diagonal's lean
INNER = D + RUN * (20 - TH) / 20


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arch(w):                    # the N
    return [([(0, 20), (RUN, 0), (w - RUN, 0), (w, 20), (w - D, 20), (w - INNER, TH), (INNER, TH), (D, 20)], 1.8)]


def letter_m(w):
    c = w / 2
    return [([(0, 20), (RUN, 0), (w - RUN, 0), (w, 20), (w - D, 20), (w - INNER, TH), (c + TV / 2, TH), (c + TV / 2, 20),
              (c - TV / 2, 20), (c - TV / 2, TH), (INNER, TH), (D, 20)], 1.8)]


def letters():
    """Width, outlines and holes of each letter."""
    foot = [([(0, 0), (TV, 0), (TV, 20 - TH), (23, 20 - TH), (23, 20), (0, 20)], 1.2)]
    k = [([(0, 0), (TV, 0), (TV, 8.1), (12, 8.1), (21, 0), (30, 0), (18.5, 10), (30, 20), (21, 20), (12, 11.9),
           (TV, 11.9), (TV, 20), (0, 20)], 1.2)]
    return {
        "M": (45, letter_m(45), []),
        "O": (31, [(rect(0, 0, 31, 20), 7.5)], [(rect(TV, TH, 31 - TV, 20 - TH), 3.5)]),
        "N": (40, arch(40), []),
        "W": (45, [([(x, 20 - y) for x, y in points], r) for points, r in letter_m(45)], []),
        "A": (33, arch(33) + [(rect(D + 2, 20 - TH, 29, 20), .8)], []),
        "L": (23, foot, []),
        "K": (30, k, []),
    }


def rounded(points, radius):
    """The closed polygon with each corner replaced by an arc."""
    out = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        u, v = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = (u[0] / lu, u[1] / lu), (v[0] / lv, v[1] / lv)
        half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        t = min(radius / math.tan(half), lu * .5, lv * .5)
        r = t * math.tan(half)
        mid = (u[0] + v[0], u[1] + v[1])
        away = r / math.sin(half) / math.hypot(*mid)
        c = (p[0] + mid[0] * away, p[1] + mid[1] * away)
        a0 = math.atan2(p[1] + u[1] * t - c[1], p[0] + u[0] * t - c[0])
        a1 = math.atan2(p[1] + v[1] * t - c[1], p[0] + v[0] * t - c[0])
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c[0] + r * math.cos(a0 + turn * k / 12), c[1] + r * math.sin(a0 + turn * k / 12)) for k in range(13)]
    return out


def word(text):
    """The letters of `text` side by side as (outline, holes) pairs, and the width of the whole."""
    alphabet, shapes, x0 = letters(), [], 0
    for char in text:
        width, outlines, holes = alphabet[char]

        def place(part):
            return [(x + x0, y) for x, y in rounded(*part)]

        shapes += [(place(o), [place(h) for h in holes] if n == 0 else []) for n, o in enumerate(outlines)]
        x0 += width + NAME_GAP
    return shapes, x0 - NAME_GAP


def spans(polygon, y):
    xs = sorted(ax + (y - ay) * (bx - ax) / (by - ay)
                for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]) if (ay > y) != (by > y))
    return list(zip(xs[::2], xs[1::2]))


def coverage(shapes, width, height, scale, left, top, samples=8):
    """How much of each pixel the shapes cover (0 to 1)."""
    rows = [[0.0] * width for _ in range(height)]
    for j in range(height):
        for s in range(samples):
            y = (j + (s + .5) / samples - top) / scale
            pieces = []
            for outline, holes in shapes:
                part = spans(outline, y)
                for hole in holes:
                    for c, d in spans(hole, y):
                        part = [p for a, b in part for p in ((a, min(b, c)), (max(a, d), b)) if p[1] > p[0]]
                pieces += part
            end = -1e9
            for a, b in sorted(pieces):                 # overlapping outlines count once
                a, b = max(a, end), max(b, end)
                end = b
                a, b = a * scale + left, b * scale + left
                for i in range(max(0, int(a)), min(width, math.ceil(b))):
                    rows[j][i] += max(0, min(b, i + 1) - max(a, i)) / samples
    return rows


def path(outline, holes):
    d = "".join("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in p) + "Z" for p in [outline, *holes])
    return f'<path fill-rule="evenodd" d="{d}"/>'


def write_svg(path_, box, body):
    path_.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>\n')
    print(f"wrote {path_.name}")


def write_png(path, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    raw = b"".join(b"\0" + bytes(v for p in row for v in p) for row in rows)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    print(f"wrote {path.name} ({len(rows[0])} x {len(rows)})")


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else BRANDING
    out.mkdir(parents=True, exist_ok=True)
    white, navy = "#%02x%02x%02x" % WHITE, "#%02x%02x%02x" % NAVY

    shapes, width = word("MOONWALK")
    paths = "".join(path(*s) for s in shapes)
    write_svg(out / "moonwalk-wordmark-walkman.svg", f"0 0 {width:.1f} 20", f'<g fill="{white}">{paths}</g>')
    scale = 8
    cover = coverage(shapes, math.ceil(width * scale), 20 * scale, scale, 0, 0)
    write_png(out / "moonwalk-wordmark-walkman.png", [[(*WHITE, round(255 * min(1, c))) for c in row] for row in cover])

    # the icon: the W on a navy square, so that it shows on light and dark tab bars alike
    shapes, width = word("W")
    side, margin = width + 6, 3
    top = (side - 20) / 2
    paths = "".join(path(*s) for s in shapes)
    write_svg(out / "moonwalk-w.svg", f"0 0 {side} {side}",
              f'<rect width="{side}" height="{side}" rx="8" fill="{navy}"/>'
              f'<g fill="{white}" transform="translate({margin} {top})">{paths}</g>')
    size = 192
    scale = size / side
    cover = coverage(shapes, size, size, scale, margin * scale, top * scale)
    radius = 8 * scale

    def tile(i, j):                                     # alpha of the rounded square
        dx = max(radius - (i + .5), (i + .5) - (size - radius), 0)
        dy = max(radius - (j + .5), (j + .5) - (size - radius), 0)
        return max(0, min(1, radius - math.hypot(dx, dy) + .5))

    write_png(out / "moonwalk-w.png", [[(*(round(n + (w - n) * min(1, cover[j][i])) for n, w in zip(NAVY, WHITE)),
                                         round(255 * tile(i, j))) for i in range(size)] for j in range(size)])


if __name__ == "__main__":
    main()
