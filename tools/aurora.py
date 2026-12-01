"""Shared design system for the profile images: minimal line art.

Monochrome type and hairlines with one teal accent, on a transparent ground so
every image sits directly on GitHub's page. Text is shaped with HarfBuzz and
emitted as outlined paths, so it renders identically on every OS.
"""

from __future__ import annotations

from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "faint": "#6e7681", "rule": "#3d444d", "accent": "#2dd4bf"},
    "light": {"fg": "#1f2328", "muted": "#59636e", "faint": "#818b98", "rule": "#d1d9e0", "accent": "#0f766e"},
}

BASE_CSS = (
    ".f{animation:in .8s cubic-bezier(.2,.7,.2,1) both}"
    "@keyframes in{from{opacity:0;transform:translateY(8px)}}"
    ".dr{stroke-dasharray:1;animation:draw 1.2s cubic-bezier(.45,0,.2,1) both}"
    "@keyframes draw{from{stroke-dashoffset:1}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


class Font:
    def __init__(self, file: str, key: str) -> None:
        path = TOOLS / "fonts" / file
        self.key = key
        tt = TTFont(path)
        self.hb = hb.Font(hb.Face(path.read_bytes()))
        self.upem = tt["head"].unitsPerEm
        self.cap = tt["OS/2"].sCapHeight / self.upem
        self.glyphs = tt.getGlyphSet()
        self.order = tt.getGlyphOrder()

    def shape(self, s: str) -> list[tuple[int, int]]:
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True})
        return [(i.codepoint, p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def path(self, gid: int) -> str:
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
        self.glyphs[self.order[gid]].draw(pen)
        return pen.getCommands()


LIGHT = Font("InterDisplay-Light.ttf", "l")
MEDIUM = Font("Inter-Medium.ttf", "m")
REGULAR = Font("Inter-Regular.ttf", "r")


def width(f: Font, size: float, s: str, track: float = 0) -> float:
    return (sum(a for _, a in f.shape(s)) + track * f.upem * len(s)) * size / f.upem


def wrap(f: Font, size: float, s: str, maxw: float) -> list[str]:
    lines, cur = [], ""
    for w in s.split():
        trial = f"{cur} {w}".strip()
        if cur and width(f, size, trial) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return lines


class Svg:
    def __init__(self, W: float) -> None:
        self.W = W
        self.defs: dict[str, str] = {}
        self.parts: list[str] = []
        self.css = BASE_CSS

    def text(self, f: Font, size: float, x: float, top: float, s: str, fill: str,
             track: float = 0, cls: str = "", style: str = "") -> float:
        """Draw s with its cap-height top at `top`; return its width."""
        k = size / f.upem
        pen, uses = 0.0, []
        for gid, adv in f.shape(s):
            d = f.path(gid)
            if d:
                ref = f"{f.key}{gid}"
                self.defs[ref] = d
                uses.append(f'<use href="#{ref}" x="{round(pen)}"/>')
            pen += adv + track * f.upem
        base = top + f.cap * size
        c = f' class="{cls}"' if cls else ""
        st = f' style="{style}"' if style else ""
        self.parts.append(
            f'<g{c}{st} fill="{fill}"><g transform="translate({x:.1f} {base:.1f}) scale({k:.5f} {-k:.5f})">'
            f'{"".join(uses)}</g></g>'
        )
        return pen * k

    def line(self, d: str, stroke: str, w: float = 1.5, cls: str = "", delay: float | None = None,
             opacity: float = 1) -> None:
        c = f' class="{cls}"' if cls else ""
        st = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
        op = f' stroke-opacity="{opacity}"' if opacity != 1 else ""
        pl = ' pathLength="1"' if "dr" in cls else ""
        self.parts.append(f'<path{c}{st}{pl} d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}"{op} '
                          'stroke-linecap="round" stroke-linejoin="round"/>')

    def render(self, H: float, title: str) -> str:
        H = round(H)
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.defs.items()))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{H}" viewBox="0 0 {self.W} {H}" '
            f'role="img"><title>{title}</title><style>{self.css}</style><defs>{defs}</defs>'
            f'{"".join(self.parts)}</svg>\n'
        )


def section_head(s: Svg, T: dict, variant: str, num: str, label: str, title: str, top: float = 32,
                 note: str | None = None) -> float:
    """Hairline, '01 — LABEL' eyebrow and a light display title; returns the y below them."""
    wide = variant == "wide"
    lsz, tsz = (15, 44) if wide else (21, 52)
    if top:
        s.line(f"M0 {top}H{s.W}", T["rule"], 1)
    y = top + (48 if top else 8)
    w = s.text(MEDIUM, lsz, 0, y, num, T["accent"], track=0.14)
    s.text(MEDIUM, lsz, w + 14, y, f"—  {label.upper()}", T["muted"], track=0.14)
    y += MEDIUM.cap * lsz + 22
    s.text(LIGHT, tsz, -tsz * 0.03, y, title, T["fg"], track=-0.01)
    base = y + LIGHT.cap * tsz
    if note and wide:
        nsz = 17
        s.text(REGULAR, nsz, s.W - width(REGULAR, nsz, note), base - REGULAR.cap * nsz, note, T["faint"])
    return base + (44 if wide else 48)
