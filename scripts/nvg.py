"""Shared brand tokens and helpers for the profile README assets (nvg/labs)."""
from functools import lru_cache
from xml.sax.saxutils import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

INK, ORANGE, CREAM, GREEN = "#15140F", "#FF7A2F", "#F5EDDA", "#0F4A37"
TAN, BROWN, BURNT, PEACH = "#C68B5E", "#A66C45", "#D9601E", "#FFB27A"

MONO = "ui-monospace,'SF Mono','JetBrains Mono','DejaVu Sans Mono',Menlo,Consolas,monospace"
BODY = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


@lru_cache(maxsize=1)
def _anton():
    return TTFont(ROOT / "fonts" / "Anton-Regular.ttf")


def display(text, x, y, size, fill, width=None, anchor="start", extra=""):
    """Anton text converted to an SVG path, so it renders identically everywhere.

    width stretches/condenses the run horizontally (like textLength).
    """
    font = _anton()
    cmap, gs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
    upm = font["head"].unitsPerEm
    s = size / upm
    missing = [ch for ch in text if ord(ch) not in cmap]
    if missing:
        raise ValueError(f"Anton has no glyph for {missing!r}")
    names = [cmap[ord(ch)] for ch in text]
    natural = sum(hmtx[n][0] for n in names) * s
    sx = (width / natural) if width else 1.0
    run = natural * sx
    x0 = x - run if anchor == "end" else x - run / 2 if anchor == "middle" else x
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    adv = 0
    for n in names:
        gs[n].draw(TransformPen(pen, (s * sx, 0, 0, -s, x0 + adv * s * sx, y)))
        adv += hmtx[n][0]
    return f'<path d="{pen.getCommands()}" fill="{fill}"{extra}/>'


def svg(name, w, h, title, body, css=""):
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">'
           f'<title id="t">{escape(title)}</title><style>{css}{REDUCED}</style>{body}</svg>\n')
    (ASSETS / name).write_text(out, encoding="utf-8")
    return out
