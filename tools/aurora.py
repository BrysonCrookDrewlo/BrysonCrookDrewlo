"""Shared design system for the profile images: fonts, theme tokens, text engine.

Text is shaped with HarfBuzz and emitted as outlined paths, so every image
looks identical on every OS (GitHub serves SVGs as images: no web fonts).
"""

from __future__ import annotations

import base64
import itertools
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "bg": "#0a0d14", "edge": "#ffffff", "edge_op": 0.12,
        "eyebrow": "#9fb0c8", "name": "#ffffff", "tag": "#c9d4e3",
        "chip_fill": "#ffffff", "chip_fill_op": 0.07, "chip_edge_op": 0.18, "chip_text": "#e6edf3",
        "title": "#f0f6fc", "muted": "#9fb0c8", "accent": "#5eead4",
        "card": "#131a26", "card2": "#0d121a", "card_edge_op": 0.10, "glow_op": 0.16, "icon": "#ffffff",
        "grad": ("#14b8a6", "#7c3aed"),
        "heat": ["#161b22", "#0d3d3a", "#0f766e", "#14b8a6", "#5eead4"],
    },
    "light": {
        "bg": "#f8fafc", "edge": "#0b1220", "edge_op": 0.10,
        "eyebrow": "#475569", "name": "#0b1220", "tag": "#334155",
        "chip_fill": "#ffffff", "chip_fill_op": 0.65, "chip_edge_op": 0.14, "chip_text": "#1e293b",
        "title": "#0b1220", "muted": "#475569", "accent": "#0f766e",
        "card": "#ffffff", "card2": "#ffffff", "card_edge_op": 0.10, "glow_op": 0.10, "icon": "#ffffff",
        "grad": ("#14b8a6", "#7c3aed"),
        "heat": ["#eef1f5", "#c7f0ea", "#7fdccf", "#2fb3a3", "#0f766e"],
    },
}

HUES = ["#14b8a6", "#3b82f6", "#7c3aed", "#5eead4"]

BASE_CSS = (
    ".f{animation:in .7s cubic-bezier(.2,.7,.2,1) both}"
    "@keyframes in{from{opacity:0;transform:translateY(10px)}}"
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


DISPLAY = Font("InterDisplay-Bold.ttf", "d")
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
        self.extra_defs: list[str] = []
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

    def render(self, H: float, title: str) -> str:
        H = round(H)
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.defs.items()))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{H}" viewBox="0 0 {self.W} {H}" '
            f'role="img"><title>{title}</title><style>{self.css}</style><defs>{defs}{"".join(self.extra_defs)}</defs>'
            f'{"".join(self.parts)}</svg>\n'
        )


def section_head(s: Svg, T: dict, variant: str, num: str, label: str, title: str, top: float = 8,
                 note: str | None = None) -> float:
    """'01 / LABEL' eyebrow, a display title and an optional right note; returns the y below."""
    lsz, tsz = (15, 40) if variant == "wide" else (20, 48)
    s.text(MEDIUM, lsz, 0, top, f"{num} / {label.upper()}", T["accent"], track=0.12)
    y = top + lsz + (18 if variant == "wide" else 22)
    s.text(DISPLAY, tsz, -tsz * 0.03, y, title, T["title"], track=-0.02)
    if note and variant == "wide":
        nsz = 16
        s.text(REGULAR, nsz, s.W - width(REGULAR, nsz, note), y + DISPLAY.cap * tsz - MEDIUM.cap * nsz,
               note, T["muted"])
    return y + DISPLAY.cap * tsz + (36 if variant == "wide" else 40)


def embed(name: str) -> str:
    """data: URI for a file in tools/art."""
    path = TOOLS / "art" / name
    mime = {"jpg": "image/jpeg", "webp": "image/webp", "png": "image/png"}[path.suffix[1:]]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


_ids = itertools.count()


def glass_card(s: Svg, T: dict, x: float, y: float, w: float, h: float, hue: str | None = None,
               rx: float = 18, glow_at: tuple[float, float] | None = None) -> None:
    """A frosted card: gradient fill, hairline edge, top highlight, optional corner glow."""
    i = next(_ids)
    dark = T["card"] != "#ffffff"
    s.extra_defs.append(
        f'<linearGradient id="cf{i}" x2="0" y2="1"><stop offset="0" stop-color="{T["card"]}"/>'
        f'<stop offset="1" stop-color="{T["card2"]}"/></linearGradient>'
        f'<clipPath id="cc{i}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="ch{i}" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity="{.28 if dark else .9}"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    if not dark:
        s.parts.append(f'<rect x="{x:.1f}" y="{y + 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                       f'fill="#0b1220" fill-opacity=".04"/>')
    s.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="url(#cf{i})"/>')
    if hue:
        gx, gy = glow_at or (x + 90, y + 70)
        s.extra_defs.append(f'<radialGradient id="cg{i}" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" '
                            f'r="220"><stop offset="0" stop-color="{hue}" stop-opacity="{T["glow_op"]}"/>'
                            f'<stop offset="1" stop-color="{hue}" stop-opacity="0"/></radialGradient>')
        s.parts.append(f'<rect clip-path="url(#cc{i})" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                       f'fill="url(#cg{i})"/>')
    s.parts.append(f'<path clip-path="url(#cc{i})" d="M{x + 24:.1f} {y + .75:.1f}H{x + w - 24:.1f}" '
                   f'stroke="url(#ch{i})" stroke-width="1.5"/>')
    s.parts.append(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="{rx}" '
                   f'fill="none" stroke="{T["edge"]}" stroke-opacity="{T["card_edge_op"]}"/>')
