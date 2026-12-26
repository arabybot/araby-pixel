"""Turns letters drawn on a grid into TrueType outlines.

A drawing is a list of rows, top row first. '#' is a full cell; the four
triangles ◢ ◣ ◤ ◥ are half cells, for slanted strokes. Neighbouring cells melt
into one outline. A corner can be rounded.
"""
from math import hypot

CELL = {'#': ((0, 0), (0, 1), (1, 1), (1, 0)), '◢': ((0, 0), (1, 1), (1, 0)), '◣': ((0, 0), (0, 1), (1, 0)),
        '◤': ((0, 0), (0, 1), (1, 1)), '◥': ((0, 1), (1, 1), (1, 0))}


def loops(rows, below):
    """The outlines of a drawing, as lists of grid points (clockwise outside)."""
    edges = {}
    height = len(rows)
    for r, row in enumerate(rows):
        y = height - 1 - r - below
        for x, ch in enumerate(row):
            if ch not in CELL:
                continue
            pts = [(x + a, y + b) for a, b in CELL[ch]]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                if (b, a) in edges:
                    del edges[(b, a)]
                else:
                    edges[(a, b)] = True
    start = {}
    for a, b in edges:
        start.setdefault(a, []).append(b)
    out = []
    while start:
        first = min(start)
        path, here, came = [first], first, None
        while True:
            nexts = start[here]
            if len(nexts) == 1 or came is None:
                nxt = nexts.pop(0)
            else:  # two outlines touch in one point: turn right, so that they stay two
                dx, dy = here[0] - came[0], here[1] - came[1]
                nxt = min(nexts, key=lambda n: dx * (n[1] - here[1]) - dy * (n[0] - here[0]))
                nexts.remove(nxt)
            if not nexts:
                del start[here]
            came, here = here, nxt
            if here == first:
                break
            path.append(here)
        keep = []
        n = len(path)
        for i, p in enumerate(path):
            a, b = path[i - 1], path[(i + 1) % n]
            if (p[0] - a[0]) * (b[1] - p[1]) != (p[1] - a[1]) * (b[0] - p[0]):
                keep.append(p)
        out.append(keep)
    return out


def area(path):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(path, path[1:] + path[:1])) / 2


def draw(pen, rows, below, unit, shift=0, outer=0.0, inner=0.0, lift=0):
    """Draw into a TTGlyphPen. outer and inner are corner radii in cells."""
    for path in loops(rows, below):
        n = len(path)
        pts = []
        for i, p in enumerate(path):
            a, b = path[i - 1], path[(i + 1) % n]
            va, vb = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
            la, lb = hypot(*va), hypot(*vb)
            cross = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
            radius = min(outer if cross < 0 else inner, la / 2, lb / 2)
            if radius <= 0:
                pts.append((p, None, None))
            else:
                pts.append((p, (p[0] + va[0] / la * radius, p[1] + va[1] / la * radius),
                            (p[0] + vb[0] / lb * radius, p[1] + vb[1] / lb * radius)))

        def u(q):
            return (round(q[0] * unit) + shift, round(q[1] * unit) + lift)
        begin = pts[0][2] or pts[0][0]
        pen.moveTo(u(begin))
        for p, one, two in pts[1:] + pts[:1]:
            if one is None:
                if u(p) != u(begin) or p is not pts[0][0]:
                    pen.lineTo(u(p))
            else:
                pen.lineTo(u(one))
                pen.qCurveTo(u(p), u(two))
        pen.closePath()
