"""Build the Aurora header SVGs (wide/narrow x dark/light).

Run from the repository root:  python tools/build_header.py
Needs: fonttools, uharfbuzz. Text is shaped with HarfBuzz and emitted as
outlined paths so the header looks identical on every OS.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"

EYEBROW = "Software Engineer  ·  Drewlo Holdings"
NAME = "Bryson Crook"
TAGLINE = "AI, automation and software for property management and construction."
CHIPS = ["Applied AI", "Automation", "Data and reporting", "Internal tools"]

THEMES = {
    "dark": {
        "bg": "#0a0d14", "edge": "#ffffff", "edge_op": 0.12,
        "eyebrow": "#9fb0c8", "name": "#ffffff", "tag": "#c9d4e3",
        "chip_fill": "#ffffff", "chip_fill_op": 0.07, "chip_edge_op": 0.18, "chip_text": "#e6edf3",
        "glows": ["#1fb5a3", "#6b5cff", "#2b7fff"], "glow_op": 0.9,
    },
    "light": {
        "bg": "#f8fafc", "edge": "#0b1220", "edge_op": 0.10,
        "eyebrow": "#475569", "name": "#0b1220", "tag": "#334155",
        "chip_fill": "#ffffff", "chip_fill_op": 0.65, "chip_edge_op": 0.14, "chip_text": "#1e293b",
        "glows": ["#5fd6c6", "#a99cff", "#8ab8ff"], "glow_op": 0.75,
    },
}

LAYOUT = {
    "wide": {"W": 1280, "H": 440, "x": 72, "eyebrow": (18, 120), "name": (104, 150), "tag": (22, 262),
             "chip": (16, 316), "chip_h": 38, "max_chip_w": 1280 - 144},
    "narrow": {"W": 640, "H": 540, "x": 40, "eyebrow": (22, 88), "name": (78, 118), "tag": (26, 230),
               "chip": (20, 320), "chip_h": 46, "max_chip_w": 640 - 80},
}


class Font:
    def __init__(self, file: str, key: str) -> None:
        path = FONTS / file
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


class Svg:
    def __init__(self) -> None:
        self.defs: dict[str, str] = {}
        self.parts: list[str] = []

    def width(self, f: Font, size: float, s: str, track: float = 0) -> float:
        return (sum(a for _, a in f.shape(s)) + track * f.upem * len(s)) * size / f.upem

    def text(self, f: Font, size: float, x: float, top: float, s: str, fill: str,
             track: float = 0, cls: str = "") -> None:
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
        self.parts.append(
            f'<g{c} fill="{fill}"><g transform="translate({x:.1f} {base:.1f}) scale({k:.5f} {-k:.5f})">'
            f'{"".join(uses)}</g></g>'
        )


def build(variant: str, theme: str) -> str:
    L, T = LAYOUT[variant], THEMES[theme]
    W, H, x = L["W"], L["H"], L["x"]
    s = Svg()
    sz, top = L["eyebrow"]
    s.text(MEDIUM, sz, x, top, EYEBROW, T["eyebrow"], track=0.02, cls="f f1")
    sz, top = L["name"]
    s.text(DISPLAY, sz, x - sz * 0.04, top, NAME, T["name"], track=-0.03, cls="f f2")
    sz, top = L["tag"]
    if variant == "narrow":
        words, lines, cur = TAGLINE.split(), [], ""
        for w in words:
            trial = f"{cur} {w}".strip()
            if cur and s.width(REGULAR, sz, trial) > W - 2 * x:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        lines.append(cur)
    else:
        lines = [TAGLINE]
    for i, line in enumerate(lines):
        s.text(REGULAR, sz, x, top + i * sz * 1.4, line, T["tag"], cls="f f3")

    # chips, wrapping into rows
    csz, ctop = L["chip"]
    if variant == "narrow":
        ctop += (len(lines) - 1) * L["tag"][0] * 1.4
    ch, padx, gap = L["chip_h"], csz * 1.1, csz * 0.75
    cx, cy = x, ctop
    chips: list[str] = []
    for label in CHIPS:
        w = s.width(MEDIUM, csz, label) + 2 * padx
        if cx > x and cx + w - x > L["max_chip_w"]:
            cx, cy = x, cy + ch + gap
        chips.append(
            f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{w:.1f}" height="{ch}" rx="{ch / 2}" '
            f'fill="{T["chip_fill"]}" fill-opacity="{T["chip_fill_op"]}" stroke="{T["edge"]}" '
            f'stroke-opacity="{T["chip_edge_op"]}"/>'
        )
        mark = len(s.parts)
        s.text(MEDIUM, csz, cx + padx, cy + (ch - MEDIUM.cap * csz) / 2, label, T["chip_text"])
        chips.append(s.parts.pop(mark))
        cx += w + gap
    s.parts.append(f'<g class="f f4">{"".join(chips)}</g>')
    if cy + ch + 56 > H:
        raise SystemExit(f"{variant}: chips overflow ({cy + ch} > {H - 56})")

    g = T["glows"]
    if variant == "wide":
        blobs = [(980, 90, 200, g[0]), (1190, 340, 180, g[1]), (760, 400, 160, g[2])]
    else:
        blobs = [(520, 40, 170, g[0]), (640, 560, 170, g[1]), (300, 640, 150, g[2])]
    glow = "".join(
        f'<g class="d d{i + 1}"><circle cx="{bx}" cy="{by}" r="{r}" fill="{c}"/></g>'
        for i, (bx, by, r, c) in enumerate(blobs)
    )
    style = (
        ".d{transform-box:view-box;animation:20s ease-in-out infinite alternate}"
        ".d1{animation-name:m1}.d2{animation-name:m2;animation-duration:24s}.d3{animation-name:m3;animation-duration:18s}"
        "@keyframes m1{to{transform:translate(-90px,50px)}}"
        "@keyframes m2{to{transform:translate(-70px,-60px)}}"
        "@keyframes m3{to{transform:translate(110px,-30px)}}"
        ".f{animation:in .7s cubic-bezier(.2,.7,.2,1) both}"
        ".f1{animation-delay:.05s}.f2{animation-delay:.15s}.f3{animation-delay:.3s}.f4{animation-delay:.45s}"
        "@keyframes in{from{opacity:0;transform:translateY(10px)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(s.defs.items()))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
        f"<title>{NAME}</title><style>{style}</style><defs>{defs}"
        f'<filter id="b" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{70 if variant == "wide" else 60}"/></filter>'
        f'<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
        '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
        '<feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 1 0"/></filter>'
        f'<linearGradient id="h" x2="1"><stop offset="0" stop-color="{T["edge"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{T["edge"]}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{T["edge"]}" stop-opacity="0"/></linearGradient></defs>'
        f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{T["bg"]}"/>'
        f'<g filter="url(#b)" opacity="{T["glow_op"]}">{glow}</g>'
        f'<rect width="{W}" height="{H}" filter="url(#n)" opacity="{0.07 if theme == "dark" else 0.05}"/>'
        f'<path d="M80 1H{W - 80}" stroke="url(#h)" stroke-width="1.5"/></g>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{T["edge"]}" '
        f'stroke-opacity="{T["edge_op"]}"/>{"".join(s.parts)}</svg>\n'
    )


def main() -> None:
    for v in ("wide", "narrow"):
        for t in ("dark", "light"):
            name = f"header{'-narrow' if v == 'narrow' else ''}-{t}.svg"
            svg = build(v, t)
            (ROOT / "assets" / name).write_text(svg, encoding="utf-8", newline="\n")
            print(f"{name:26} {len(svg.encode()) / 1024:5.1f} KB  v={hashlib.sha256(svg.encode()).hexdigest()[:8]}")


if __name__ == "__main__":
    main()
