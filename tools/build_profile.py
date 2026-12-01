"""Build every profile image (except activity) and README.md.

Run from the repository root:  python tools/build_profile.py
Needs: fonttools, uharfbuzz.  Activity is built separately by
tools/build_activity.py (a daily GitHub Action).
"""

from __future__ import annotations

import base64
import hashlib
import re

from aurora import (ASSETS, DISPLAY, MEDIUM, REGULAR, ROOT, THEMES, TOOLS, Svg, section_head,
                    width, wrap)

EMAIL = "bcrook@drewloholdings.com"
NAME = "Bryson Crook"
EYEBROW = "Software Engineer  ·  Drewlo Holdings"
TAGLINE = "AI, automation and software for property management and construction."
CHIPS = ["Applied AI", "Automation", "Data and reporting", "Internal tools"]
NOW = "Bringing self-hosted AI into everyday operations"
INTRO = ("I build software for **Drewlo Holdings**, a property management and construction company: "
         "AI, automation and the internal tools our teams rely on. Most of my work lives in private "
         "repositories.")

# 24-unit line icons, drawn with a 1.8 stroke
ICONS = {
    "ai": "M12 3l1.8 4.9 4.9 1.8-4.9 1.8L12 16.4l-1.8-4.9-4.9-1.8 4.9-1.8z"
          "M18.5 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z",
    "auto": "M4.5 12a7.5 7.5 0 0 1 12.8-5.3L19.5 9M19.5 4.5V9H15"
            "M19.5 12a7.5 7.5 0 0 1-12.8 5.3L4.5 15M4.5 19.5V15H9",
    "data": "M4 20h16M6.5 20v-7M11.5 20V6M16.5 20v-10",
    "tools": "M3.5 5.5h17v13h-17zM3.5 9.5h17M6.5 7.5h.01M9 7.5h.01",
}
CARDS = [
    ("ai", "Applied AI", "Bringing AI into everyday work, running on our own infrastructure wherever possible."),
    ("auto", "Automation", "Taking repetitive tasks off people's plates so teams can focus on what matters."),
    ("data", "Data and reporting", "Turning business data into clear, useful information for better decisions."),
    ("tools", "Internal tools", "Software built around how our teams actually work, on the desktop and the web."),
]
EXPERIENCE = [
    ("Software Engineer", "Drewlo Holdings  ·  Property management and construction", "2025 – Present"),
    ("Bachelor of Engineering", "Western University", "2025"),
]
TOOLS_ROW = [("python", "Python"), ("typescript", "TypeScript"), ("react", "React"), ("nextdotjs", "Next.js"),
             ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"), ("docker", "Docker"), ("nvidia", "CUDA"),
             ("linux", "Linux"), ("anthropic", "Claude")]

# --------------------------------------------------------------------------- shared bits


def art_layer(W: float, H: float, theme: str, variant: str, sid: str) -> tuple[str, str]:
    """Generated aurora art with a slow drift and a legibility scrim; returns (defs, body)."""
    T = THEMES[theme]
    art = base64.b64encode((TOOLS / "art" / f"aurora-{theme}.jpg").read_bytes()).decode()
    wide = variant == "wide"
    defs = (
        f'<clipPath id="c{sid}"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
        f'<linearGradient id="s{sid}" x2="1" y2="{0 if wide else 1}">'
        f'<stop offset="0" stop-color="{T["bg"]}" stop-opacity="{.6 if wide else .9}"/>'
        f'<stop offset="{.45 if wide else .6}" stop-color="{T["bg"]}" stop-opacity="{.25 if wide else .55}"/>'
        f'<stop offset="1" stop-color="{T["bg"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="h{sid}" x2="1"><stop offset="0" stop-color="{T["edge"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{T["edge"]}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{T["edge"]}" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<g clip-path="url(#c{sid})"><rect width="{W}" height="{H}" fill="{T["bg"]}"/>'
        f'<g class="d"><image width="{W}" height="{H}" preserveAspectRatio="xMaxYMid slice" '
        f'href="data:image/jpeg;base64,{art}"/></g><rect width="{W}" height="{H}" fill="url(#s{sid})"/>'
        f'<path d="M80 1H{W - 80}" stroke="url(#h{sid})" stroke-width="1.5"/></g>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{T["edge"]}" '
        f'stroke-opacity="{T["edge_op"]}"/>'
    )
    return defs, body


DRIFT_CSS = (".d{transform-box:view-box;transform-origin:70% 50%;animation:dr 28s ease-in-out infinite alternate}"
             "@keyframes dr{to{transform:scale(1.07) translate(-18px,6px)}}")


def pill(s: Svg, T: dict, x: float, y: float, h: float, size: float, label: str) -> float:
    padx = size * 1.1
    w = width(MEDIUM, size, label) + 2 * padx
    s.parts.append(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{T["chip_fill"]}" '
        f'fill-opacity="{T["chip_fill_op"]}" stroke="{T["edge"]}" stroke-opacity="{T["chip_edge_op"]}"/>'
    )
    s.text(MEDIUM, size, x + padx, y + (h - MEDIUM.cap * size) / 2, label, T["chip_text"])
    return w


def group(s: Svg, mark: int, attrs: str) -> None:
    s.parts[mark:] = [f"<g {attrs}>{''.join(s.parts[mark:])}</g>"]


# --------------------------------------------------------------------------- panels


def header(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W, x = (1280, 72) if wide else (640, 40)
    s = Svg(W)
    s.css += DRIFT_CSS
    eb, nm, tg, cp, ch, now = (18, 104, 22, 16, 38, 16) if wide else (22, 78, 26, 20, 46, 20)
    y = 112 if wide else 84
    s.text(MEDIUM, eb, x, y, EYEBROW, T["eyebrow"], track=0.02, cls="f", style="animation-delay:.05s")
    y += 30 if wide else 30
    s.text(DISPLAY, nm, x - nm * 0.04, y, NAME, T["name"], track=-0.03, cls="f", style="animation-delay:.15s")
    y += DISPLAY.cap * nm + (36 if wide else 36)
    lines = [TAGLINE] if wide else wrap(REGULAR, tg, TAGLINE, W - 2 * x)
    for line in lines:
        s.text(REGULAR, tg, x, y, line, T["tag"], cls="f", style="animation-delay:.3s")
        y += tg * 1.4
    y += 20 if wide else 26
    mark = len(s.parts)
    cx = x
    for label in CHIPS:
        w = width(MEDIUM, cp, label) + 2.2 * cp
        if cx > x and cx + w - x > W - 2 * x:
            cx, y = x, y + ch + cp * 0.75
        cx += pill(s, T, cx, y, ch, cp, label) + cp * 0.75
    group(s, mark, 'class="f" style="animation-delay:.45s"')
    y += ch + (26 if wide else 32)
    # NOW status line: pulsing dot + label + text
    mark = len(s.parts)
    r = 5 if wide else 6
    s.parts.append(f'<circle class="p" cx="{x + r}" cy="{y + MEDIUM.cap * now / 2:.1f}" r="{r}" fill="{T["accent"]}"/>')
    lw = s.text(MEDIUM, now, x + 2 * r + 12, y, "NOW", T["accent"], track=0.12)
    nl = wrap(REGULAR, now, NOW, W - 2 * x - (2 * r + 24 + lw))
    for i, line in enumerate(nl):
        s.text(REGULAR, now, x + 2 * r + 24 + lw, y + i * now * 1.4, line, T["eyebrow"])
    group(s, mark, 'class="f" style="animation-delay:.6s"')
    s.css += ".p{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}"
    H = y + now * 1.4 * len(nl) + (48 if wide else 44)
    d, b = art_layer(W, H, theme, variant, "h")
    s.extra_defs.append(d)
    s.parts.insert(0, b)
    return s.render(H, NAME)


def card_frame(T: dict, x: float, y: float, w: float, h: float) -> str:
    return (f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="18" '
            f'fill="{T["card"]}" stroke="{T["edge"]}" stroke-opacity="{T["card_edge_op"]}"/>')


def what_i_do(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    s.extra_defs.append(f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" '
                        f'stop-color="{T["grad"][0]}"/><stop offset="1" stop-color="{T["grad"][1]}"/></linearGradient>')
    y = section_head(s, T, variant, "01", "What I do", "What I do")
    cols, gap = (2, 24) if wide else (1, 20)
    cw = (W - gap * (cols - 1)) / cols
    pad, tile = (32, 52) if wide else (32, 64)
    tsz, dsz = (24, 18) if wide else (30, 24)
    tx = pad + tile + 24
    texts = [wrap(REGULAR, dsz, d, cw - tx - pad) for _, _, d in CARDS]
    body_h = max(MEDIUM.cap * tsz + 18 + len(t) * dsz * 1.45 for t in texts)
    ch = pad * 2 + max(tile, body_h)
    for i, (icon, title, _) in enumerate(CARDS):
        cx = (i % cols) * (cw + gap)
        cy = y + (i // cols) * (ch + gap)
        mark = len(s.parts)
        s.parts.append(card_frame(T, cx, cy, cw, ch))
        k = tile / 24 * 0.55
        o = (tile - 24 * k) / 2
        s.parts.append(
            f'<rect x="{cx + pad}" y="{cy + pad}" width="{tile}" height="{tile}" rx="14" fill="url(#g)"/>'
            f'<path d="{ICONS[icon]}" transform="translate({cx + pad + o:.1f} {cy + pad + o:.1f}) scale({k:.3f})" '
            f'fill="none" stroke="{T["icon"]}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        s.text(MEDIUM, tsz, cx + tx, cy + pad + 2, title, T["title"])
        ty = cy + pad + 2 + MEDIUM.cap * tsz + 18
        for line in texts[i]:
            s.text(REGULAR, dsz, cx + tx, ty, line, T["muted"])
            ty += dsz * 1.45
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .08:.2f}s"')
    rows = -(-len(CARDS) // cols)
    return s.render(y + rows * ch + (rows - 1) * gap + 4, "What I do")


def experience(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "02", "Experience", "Experience")
    pad = 40 if wide else 32
    rsz, osz, dsz = (24, 18, 17) if wide else (30, 24, 22)
    row_h = (MEDIUM.cap * rsz + 16 + osz * 1.3) if wide else (MEDIUM.cap * rsz + 16 + osz * 1.3 * 2 + dsz * 1.3 + 10)
    gap = 40
    H = pad * 2 + len(EXPERIENCE) * row_h + (len(EXPERIENCE) - 1) * gap
    s.parts.append(card_frame(T, 0, y, W, H))
    lx = pad + 8
    first = y + pad + MEDIUM.cap * rsz / 2
    last = first + (len(EXPERIENCE) - 1) * (row_h + gap)
    s.parts.append(f'<path d="M{lx} {first:.1f}V{last:.1f}" stroke="{T["edge"]}" stroke-opacity=".18" stroke-width="2"/>')
    tx = lx + 32
    for i, (role, org, when) in enumerate(EXPERIENCE):
        ry = y + pad + i * (row_h + gap)
        cy = ry + MEDIUM.cap * rsz / 2
        fill = T["accent"] if i == 0 else T["card"]
        s.parts.append(f'<circle cx="{lx}" cy="{cy:.1f}" r="8" fill="{fill}" stroke="{T["accent"]}" stroke-width="2.5"/>')
        s.text(MEDIUM, rsz, tx, ry, role, T["title"])
        oy = ry + MEDIUM.cap * rsz + 16
        if wide:
            s.text(REGULAR, osz, tx, oy, org, T["muted"])
            dw = width(MEDIUM, dsz, when, 0.04)
            s.text(MEDIUM, dsz, W - pad - dw, ry + 4, when, T["accent"], track=0.04)
        else:
            for line in wrap(REGULAR, osz, org.replace("  ·  ", " · "), W - tx - pad):
                s.text(REGULAR, osz, tx, oy, line, T["muted"])
                oy += osz * 1.3
            s.text(MEDIUM, dsz, tx, oy + 10, when, T["accent"], track=0.04)
    return s.render(y + H + 4, "Experience")


def icon_path(name: str) -> str:
    svg = (TOOLS / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def tools(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "03", "Tools", "Tools I build with")
    per_row = 10 if wide else 5
    gap = 16 if wide else 20
    tw = (W - gap * (per_row - 1)) / per_row
    th = tw * (1.08 if wide else 1.12)
    isz = tw * 0.34
    lsz = 15 if wide else 20
    for i, (icon, label) in enumerate(TOOLS_ROW):
        cx = (i % per_row) * (tw + gap)
        cy = y + (i // per_row) * (th + gap)
        mark = len(s.parts)
        s.parts.append(card_frame(T, cx, cy, tw, th).replace('rx="18"', 'rx="16"'))
        k = isz / 24
        s.parts.append(f'<path d="{icon_path(icon)}" fill="{T["title"]}" '
                       f'transform="translate({cx + (tw - isz) / 2:.1f} {cy + th * 0.2:.1f}) scale({k:.3f})"/>')
        lw = width(MEDIUM, lsz, label)
        s.text(MEDIUM, lsz, cx + (tw - lw) / 2, cy + th * 0.2 + isz + th * 0.16, label, T["muted"])
        group(s, mark, f'class="f" style="animation-delay:{i * .04:.2f}s"')
    rows = -(-len(TOOLS_ROW) // per_row)
    return s.render(y + rows * th + (rows - 1) * gap + 4, "Tools")


def contact(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W, x = (1280, 72) if wide else (640, 40)
    s = Svg(W)
    s.css += DRIFT_CSS
    s.extra_defs.append(f'<linearGradient id="g" x2="1"><stop offset="0" stop-color="{T["grad"][0]}"/>'
                        f'<stop offset="1" stop-color="{T["grad"][1]}"/></linearGradient>')
    lsz, tsz, bsz, bh = (15, 52, 18, 52) if wide else (20, 50, 22, 64)
    y = 64 if wide else 56
    s.text(MEDIUM, lsz, x, y, "GET IN TOUCH", T["accent"], track=0.12)
    y += lsz + 24
    for line in wrap(DISPLAY, tsz, "Have something the team needs built?", (700 if wide else W - 2 * x)):
        s.text(DISPLAY, tsz, x - tsz * 0.03, y, line, T["name"], track=-0.02)
        y += tsz * 1.12
    y += 22
    label = f"{EMAIL}   →"
    bw = width(MEDIUM, bsz, label) + 2 * bsz * 1.3
    s.parts.append(f'<rect x="{x}" y="{y:.1f}" width="{bw:.1f}" height="{bh}" rx="{bh / 2}" fill="url(#g)"/>')
    s.text(MEDIUM, bsz, x + bsz * 1.3, y + (bh - MEDIUM.cap * bsz) / 2, label, "#ffffff")
    H = y + bh + (64 if wide else 56)
    d, b = art_layer(W, H, theme, variant, "k")
    s.extra_defs.append(d)
    s.parts.insert(0, b)
    return s.render(H, "Get in touch")


PANELS = {"header": header, "what": what_i_do, "experience": experience, "tools": tools, "contact": contact}

ALTS = {
    "header": f"{NAME}. Software Engineer at Drewlo Holdings. {TAGLINE} Now: {NOW}.",
    "what": "What I do. " + " ".join(f"{t}: {d}" for _, t, d in CARDS),
    "experience": "Experience. " + " ".join(f"{r}, {o.replace('  ·  ', ', ')}, {w}." for r, o, w in EXPERIENCE),
    "tools": "Tools I build with: " + ", ".join(label for _, label in TOOLS_ROW) + ".",
    "activity": "Contribution activity over the last year.",
    "contact": f"Have something the team needs built? Email {EMAIL}.",
}

# --------------------------------------------------------------------------- README


def picture(name: str, alt: str, ver: dict[str, str]) -> str:
    def src(n: str) -> str:
        return f"assets/{n}" + (f"?v={ver[n]}" if n in ver else "")

    return (
        "<picture>\n"
        '  <source media="(max-width: 767px)" srcset="assets/blank.svg">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="{src(name + "-dark.svg")}">\n'
        f'  <img alt="{alt}" src="{src(name + "-light.svg")}" width="100%">\n'
        "</picture>\n"
        "<picture>\n"
        '  <source media="(min-width: 768px)" srcset="assets/blank.svg">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="{src(name + "-narrow-dark.svg")}">\n'
        f'  <img alt="" src="{src(name + "-narrow-light.svg")}" width="100%">\n'
        "</picture>"
    )


def main() -> None:
    ver: dict[str, str] = {}
    for name, fn in PANELS.items():
        for variant in ("wide", "narrow"):
            for theme in ("dark", "light"):
                svg = fn(variant, theme)
                fname = f"{name}{'-narrow' if variant == 'narrow' else ''}-{theme}.svg"
                (ASSETS / fname).write_text(svg, encoding="utf-8", newline="\n")
                ver[fname] = hashlib.sha256(svg.encode()).hexdigest()[:8]
                print(f"{fname:30} {len(svg.encode()) / 1024:6.1f} KB")
    blocks = [picture("header", ALTS["header"], ver), INTRO]
    for name in ("what", "experience", "tools", "activity"):
        blocks.append(picture(name, ALTS[name], ver))  # activity: no hash, rebuilt daily
    blocks.append(f'<a href="mailto:{EMAIL}">\n{picture("contact", ALTS["contact"], ver)}\n</a>')
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
    print("README.md written")


if __name__ == "__main__":
    main()
