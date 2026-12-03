"""ASCII STL of the nvg/labs logo: a slab with raised pixel letters.

GitHub renders a ```stl block as an interactive 3D viewer (rotate, zoom).
"""

# Pixel glyphs on a 9-row grid: rows 0-1 ascender, 2-6 x-height, 7-8 descender.
GLYPHS = {
    "n": {2: "####.", 3: "#...#", 4: "#...#", 5: "#...#", 6: "#...#"},
    "v": {2: "#...#", 3: "#...#", 4: "#...#", 5: ".#.#.", 6: "..#.."},
    "g": {2: ".####", 3: "#...#", 4: "#...#", 5: ".####", 6: "....#", 7: "....#", 8: "####."},
    "/": {0: "...#", 1: "...#", 2: "..#.", 3: "..#.", 4: ".#..", 5: ".#..", 6: "#...", 7: "#..."},
    "l": {r: "#" for r in range(7)},
    "a": {2: ".###.", 3: "....#", 4: ".####", 5: "#...#", 6: ".####"},
    "b": {0: "#....", 1: "#....", 2: "####.", 3: "#...#", 4: "#...#", 5: "#...#", 6: "####."},
    "s": {2: ".####", 3: "#....", 4: ".###.", 5: "....#", 6: "####."},
}

PX, LETTER_H, SLAB_H, MARGIN = 4, 3, 3, 3  # mm


def _rects(glyph):
    """Greedy merge of a glyph's pixels into rectangles (col, row, w, h)."""
    cells = {(c, r) for r, line in glyph.items() for c, ch in enumerate(line) if ch == "#"}
    out = []
    while cells:
        c, r = min(cells, key=lambda p: (p[1], p[0]))
        w = 1
        while (c + w, r) in cells:
            w += 1
        h = 1
        while all((c + i, r + h) in cells for i in range(w)):
            h += 1
        for i in range(w):
            for j in range(h):
                cells.discard((c + i, r + j))
        out.append((c, r, w, h))
    return out


def _box(x0, y0, z0, x1, y1, z1, bottom=True):
    faces = [  # normal, two triangles
        ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1)], [(x0, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
        ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1)], [(x0, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
        ((0, 1, 0), [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1)], [(x1, y1, z0), (x0, y1, z1), (x1, y1, z1)]),
        ((-1, 0, 0), [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], [(x0, y1, z0), (x0, y0, z1), (x0, y1, z1)]),
        ((1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x1, y0, z0), (x1, y1, z1), (x1, y0, z1)]),
    ]
    if bottom:
        faces.append(((0, 0, -1), [(x0, y0, z0), (x1, y1, z0), (x1, y0, z0)], [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]))
    out = []
    for n, *tris in faces:
        for t in tris:
            v = "\n".join("vertex %g %g %g" % p for p in t)
            out.append(f"facet normal {n[0]} {n[1]} {n[2]}\nouter loop\n{v}\nendloop\nendfacet")
    return out


def stl_logo(text="nvg/labs"):
    facets, x = [], MARGIN * PX
    rows = 9
    for ch in text:
        g = GLYPHS[ch]
        for c, r, w, h in _rects(g):
            y_top = (MARGIN + rows - r) * PX  # flip rows so text reads upright
            facets += _box(x + c * PX, y_top - h * PX, SLAB_H, x + (c + w) * PX, y_top, SLAB_H + LETTER_H, bottom=False)
        x += (max(len(line) for line in g.values()) + 1) * PX
    width, height = x + (MARGIN - 1) * PX, (rows + 2 * MARGIN) * PX
    facets = _box(0, 0, 0, width, height, SLAB_H) + facets
    return "solid nvglabs\n" + "\n".join(facets) + "\nendsolid nvglabs\n"


if __name__ == "__main__":
    s = stl_logo()
    print(len(s), "bytes,", s.count("facet normal"), "facets")
