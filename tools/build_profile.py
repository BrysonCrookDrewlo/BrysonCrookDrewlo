"""Build every profile image (except activity) and README.md.

Run from tools/:  python build_profile.py
Needs: fonttools, uharfbuzz.  Activity is built by build_activity.py (daily Action).
"""

from __future__ import annotations

import hashlib
import re

from aurora import (ASSETS, DISPLAY, HUES, MEDIUM, REGULAR, ROOT, THEMES, TOOLS, Svg, embed,
                    glass_card, section_head, width, wrap)

EMAIL = "bcrook@drewloholdings.com"
NAME = "Bryson Crook"
EYEBROW = "SOFTWARE ENGINEER  ·  DREWLO HOLDINGS"
TAGLINE = "AI, automation and internal software for property management and construction."
NOW = "Bringing self-hosted AI into everyday operations"
META = "B.Eng., Western University  ·  Ontario, Canada"
INTRO = ("I build software for **Drewlo Holdings**, a property management and construction company in "
         "Ontario. Most of my work lives in private repositories, so this page describes it in general terms.")

FOCUS = [
    ("ai", "Applied AI", "Bringing AI into everyday work, running on our own infrastructure wherever possible."),
    ("auto", "Automation", "Taking repetitive tasks off people's plates so teams can focus on what matters."),
    ("data", "Data and reporting", "Turning business data into clear, useful information for better decisions."),
    ("tools", "Internal tools", "Software built around how our teams actually work, on the desktop and the web."),
]
APPROACH = [
    ("Start with the people", "Sit with the team doing the work and learn what actually slows them down."),
    ("Build it to fit", "Shape the software around the process, not the other way round."),
    ("Stay with it", "Keep it running, listen to the people using it and keep improving it."),
]
EXPERIENCE = [
    ("Software Engineer", "Drewlo Holdings  ·  Property management and construction", "2025 – Present"),
    ("Bachelor of Engineering", "Western University", "2025"),
]
TOOLS_ROW = [("python", "Python"), ("typescript", "TypeScript"), ("react", "React"), ("nextdotjs", "Next.js"),
             ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"), ("docker", "Docker"), ("nvidia", "CUDA"),
             ("linux", "Linux"), ("anthropic", "Claude")]

DRIFT_CSS = (".d{transform-box:view-box;transform-origin:70% 50%;animation:dr 28s ease-in-out infinite alternate}"
             "@keyframes dr{to{transform:scale(1.06) translate(-16px,6px)}}")
PULSE_CSS = ".p{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}"


def group(s: Svg, mark: int, attrs: str) -> None:
    s.parts[mark:] = [f"<g {attrs}>{''.join(s.parts[mark:])}</g>"]


def plate(s: Svg, T: dict, art: str, W: float, H: float, band: tuple[float, float] | None, sid: str) -> None:
    """Rounded art panel. band=None: art fills with a left scrim. Else art only within band (y0, y1)."""
    s.extra_defs.append(
        f'<clipPath id="c{sid}"><rect width="{W}" height="{H:.1f}" rx="20"/></clipPath>'
        f'<linearGradient id="s{sid}" x2="1"><stop offset="0" stop-color="{T["bg"]}" stop-opacity=".7"/>'
        f'<stop offset=".45" stop-color="{T["bg"]}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{T["bg"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="v{sid}" x2="0" y2="1"><stop offset="0" stop-color="{T["bg"]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{T["bg"]}"/></linearGradient>'
        f'<linearGradient id="t{sid}" x2="0" y2="1"><stop offset="0" stop-color="{T["bg"]}"/>'
        f'<stop offset="1" stop-color="{T["bg"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="h{sid}" x2="1"><stop offset="0" stop-color="{T["edge"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{T["edge"]}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{T["edge"]}" stop-opacity="0"/></linearGradient>'
    )
    uri = embed(art)
    body = [f'<g clip-path="url(#c{sid})"><rect width="{W}" height="{H:.1f}" fill="{T["bg"]}"/>']
    if band is None:
        body.append(f'<g class="d"><image width="{W}" height="{H:.1f}" preserveAspectRatio="xMaxYMid slice" '
                    f'href="{uri}"/></g><rect width="{W}" height="{H:.1f}" fill="url(#s{sid})"/>')
    else:
        y0, y1 = band
        body.append(f'<g class="d"><image y="{y0:.1f}" width="{W}" height="{y1 - y0:.1f}" '
                    f'preserveAspectRatio="xMaxYMid slice" href="{uri}"/></g>')
        if y0 == 0:
            body.append(f'<rect y="{y1 - 90:.1f}" width="{W}" height="90" fill="url(#v{sid})"/>')
        else:
            body.append(f'<rect y="{y0:.1f}" width="{W}" height="70" fill="url(#t{sid})"/>')
    body.append(f'<path d="M80 1H{W - 80}" stroke="url(#h{sid})" stroke-width="1.5"/></g>'
                f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1:.1f}" rx="20" fill="none" '
                f'stroke="{T["edge"]}" stroke-opacity="{T["edge_op"]}"/>')
    s.parts.insert(0, "".join(body))
    s.css += DRIFT_CSS


# --------------------------------------------------------------------------- panels


def header(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W, x = (1280, 72) if wide else (640, 40)
    s = Svg(W)
    eb, nm, tg, ps, ph, mt = (15, 104, 22, 16, 44, 17) if wide else (19, 78, 26, 18, 52, 20)
    maxw = 680 if wide else W - 2 * x
    tag_lines = wrap(REGULAR, tg, TAGLINE, maxw)
    block = eb + 26 + DISPLAY.cap * nm + 34 + len(tag_lines) * tg * 1.4 - tg * 0.4 + 22 + ph + 22 + MEDIUM.cap * mt
    if wide:
        H, y = 440, (440 - block) / 2
    else:
        y = 250 + 8
        H = y + block + 48
    s.text(MEDIUM, eb, x, y, EYEBROW, T["eyebrow"], track=0.12, cls="f", style="animation-delay:.05s")
    y += eb + 26
    s.text(DISPLAY, nm, x - nm * 0.04, y, NAME, T["name"], track=-0.03, cls="f", style="animation-delay:.15s")
    y += DISPLAY.cap * nm + 34
    for line in tag_lines:
        s.text(REGULAR, tg, x, y, line, T["tag"], cls="f", style="animation-delay:.3s")
        y += tg * 1.4
    y += 22 - tg * 0.4
    mark = len(s.parts)
    r = 5 if wide else 6
    lw = width(MEDIUM, ps, "NOW", 0.12)
    pw = 18 + 2 * r + 12 + lw + 14 + width(REGULAR, ps, NOW) + 22
    if pw > W - 2 * x:
        raise SystemExit(f"{variant}: NOW pill too wide ({pw:.0f})")
    s.parts.append(f'<rect x="{x}" y="{y:.1f}" width="{pw:.1f}" height="{ph}" rx="{ph / 2}" fill="{T["chip_fill"]}" '
                   f'fill-opacity="{T["chip_fill_op"]}" stroke="{T["edge"]}" stroke-opacity="{T["chip_edge_op"]}"/>')
    cy = y + ph / 2
    s.parts.append(f'<circle class="p" cx="{x + 18 + r}" cy="{cy:.1f}" r="{r}" fill="{T["accent"]}"/>')
    ty = cy - MEDIUM.cap * ps / 2
    s.text(MEDIUM, ps, x + 18 + 2 * r + 12, ty, "NOW", T["accent"], track=0.12)
    s.text(REGULAR, ps, x + 18 + 2 * r + 12 + lw + 14, ty, NOW, T["chip_text"])
    group(s, mark, 'class="f" style="animation-delay:.45s"')
    y += ph + 22
    s.text(REGULAR, mt, x, y, META, T["eyebrow"], cls="f", style="animation-delay:.6s")
    s.css += PULSE_CSS
    plate(s, T, f"hero-{theme}.jpg", W, H, None if wide else (0, 250), "h")
    return s.render(H, NAME)


def focus(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "01", "Focus", "What I work on",
                     note="Described in general terms. The work itself is private.")
    cols, gap = (2, 24) if wide else (1, 20)
    cw = (W - gap * (cols - 1)) / cols
    pad, icon = (28, 96) if wide else (28, 104)
    tsz, dsz = (24, 18) if wide else (30, 24)
    tx = pad + icon + 24
    texts = [wrap(REGULAR, dsz, d, cw - tx - pad) for _, _, d in FOCUS]
    body_h = max(MEDIUM.cap * tsz + 16 + len(t) * dsz * 1.45 for t in texts)
    ch = pad * 2 + max(icon, body_h)
    for i, (key, title, _) in enumerate(FOCUS):
        cx = (i % cols) * (cw + gap)
        cy = y + (i // cols) * (ch + gap)
        mark = len(s.parts)
        glass_card(s, T, cx, cy, cw, ch, hue=HUES[i], glow_at=(cx + pad + icon / 2, cy + ch / 2))
        s.parts.append(f'<image x="{cx + pad:.1f}" y="{cy + (ch - icon) / 2:.1f}" width="{icon}" height="{icon}" '
                       f'href="{embed(f"icon-{key}.webp")}"/>')
        ty = cy + (ch - body_h) / 2
        s.text(MEDIUM, tsz, cx + tx, ty, title, T["title"])
        ty += MEDIUM.cap * tsz + 16
        for line in texts[i]:
            s.text(REGULAR, dsz, cx + tx, ty, line, T["muted"])
            ty += dsz * 1.45
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .08:.2f}s"')
    rows = -(-len(FOCUS) // cols)
    return s.render(y + rows * ch + (rows - 1) * gap + 4, "What I work on")


def approach(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "02", "Approach", "How I work")
    nsz, tsz, bsz = (15, 22, 17) if wide else (20, 30, 24)
    pad = 28
    s.extra_defs.append(f'<linearGradient id="hl" x2="{1 if wide else 0}" y2="{0 if wide else 1}">'
                        + "".join(f'<stop offset="{k / 2}" stop-color="{c}"/>' for k, c in enumerate(HUES[:3]))
                        + "</linearGradient>")
    if wide:
        gap, n = 24, len(APPROACH)
        cw = (W - gap * (n - 1)) / n
        texts = [wrap(REGULAR, bsz, b, cw - 2 * pad) for _, b in APPROACH]
        ch = pad * 2 + MEDIUM.cap * nsz + 22 + MEDIUM.cap * tsz + 16 + max(len(t) for t in texts) * bsz * 1.45
        for i, (title, _) in enumerate(APPROACH):
            cx = i * (cw + gap)
            mark = len(s.parts)
            glass_card(s, T, cx, y, cw, ch)
            ny = y + pad
            s.text(MEDIUM, nsz, cx + pad, ny, f"0{i + 1}", T["accent"], track=0.12)
            ty = ny + MEDIUM.cap * nsz + 22
            s.text(MEDIUM, tsz, cx + pad, ty, title, T["title"])
            ty += MEDIUM.cap * tsz + 16
            for line in texts[i]:
                s.text(REGULAR, bsz, cx + pad, ty, line, T["muted"])
                ty += bsz * 1.45
            group(s, mark, f'class="f" style="animation-delay:{.1 + i * .1:.2f}s"')
        ly = y + pad + MEDIUM.cap * nsz / 2
        s.parts.append(f'<path d="M{pad + 40} {ly:.1f}H{W - cw + pad - 12:.1f}" stroke="url(#hl)" stroke-width="1"/>')
        return s.render(y + ch + 4, "How I work")
    gap, tx = 20, 52
    first_y = last_y = y
    for i, (title, body) in enumerate(APPROACH):
        lines = wrap(REGULAR, bsz, body, W - tx - 2 * pad)
        ch = pad * 2 + MEDIUM.cap * tsz + 14 + len(lines) * bsz * 1.45
        mark = len(s.parts)
        glass_card(s, T, tx, y, W - tx, ch)
        s.text(MEDIUM, nsz, 0, y + pad + 3, f"0{i + 1}", T["accent"], track=0.04)
        s.text(MEDIUM, tsz, tx + pad, y + pad, title, T["title"])
        ty = y + pad + MEDIUM.cap * tsz + 14
        for line in lines:
            s.text(REGULAR, bsz, tx + pad, ty, line, T["muted"])
            ty += bsz * 1.45
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .1:.2f}s"')
        last_y = y
        y += ch + gap
    s.parts.append(f'<path d="M12 {first_y + pad + 34:.1f}V{last_y + pad - 8:.1f}" stroke="url(#hl)" stroke-width="2"/>')
    return s.render(y - gap + 4, "How I work")


def icon_path(name: str) -> str:
    svg = (TOOLS / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def timeline(s: Svg, T: dict, x: float, y: float, w: float, wide: bool) -> float:
    """Draw the experience timeline inside a card at (x, y); return the card height it needs."""
    pad = 32
    rsz, osz, dsz = (22, 17, 16) if wide else (30, 24, 22)
    lx, tx = x + pad + 8, x + pad + 40
    ry = y + pad
    dots = []
    for role, org, when in EXPERIENCE:
        dots.append(ry + MEDIUM.cap * rsz / 2)
        s.text(MEDIUM, rsz, tx, ry, role, T["title"])
        oy = ry + MEDIUM.cap * rsz + 14
        for line in wrap(REGULAR, osz, org, x + w - tx - pad):
            s.text(REGULAR, osz, tx, oy, line, T["muted"])
            oy += osz * 1.35
        s.text(MEDIUM, dsz, tx, oy + 6, when, T["accent"], track=0.04)
        ry = oy + 6 + MEDIUM.cap * dsz + 34
    s.parts.append(f'<path d="M{lx} {dots[0]:.1f}V{dots[-1]:.1f}" stroke="{T["edge"]}" stroke-opacity=".18" '
                   f'stroke-width="2"/>')
    for i, cy in enumerate(dots):
        fill = T["accent"] if i == 0 else T["card"]
        s.parts.append(f'<circle cx="{lx}" cy="{cy:.1f}" r="7" fill="{fill}" stroke="{T["accent"]}" stroke-width="2.5"/>')
    return ry - 34 + pad - y


def tool_grid(s: Svg, T: dict, x: float, y: float, w: float, wide: bool) -> float:
    pad = 32
    lsz, isz, lab = (14, 30, 13) if wide else (18, 40, 19)
    s.text(MEDIUM, lab, x + pad, y + pad, "TOOLS I BUILD WITH", T["muted"], track=0.12)
    gy = y + pad + MEDIUM.cap * lab + 28
    cols = 5
    cw = (w - 2 * pad) / cols
    rh = isz + 14 + MEDIUM.cap * lsz + 26
    for i, (icon, label) in enumerate(TOOLS_ROW):
        cx = x + pad + (i % cols) * cw
        cy = gy + (i // cols) * rh
        k = isz / 24
        s.parts.append(f'<path d="{icon_path(icon)}" fill="{T["title"]}" '
                       f'transform="translate({cx + (cw - isz) / 2:.1f} {cy:.1f}) scale({k:.3f})"/>')
        lw = width(MEDIUM, lsz, label)
        s.text(MEDIUM, lsz, cx + (cw - lw) / 2, cy + isz + 14, label, T["muted"])
    rows = -(-len(TOOLS_ROW) // cols)
    return gy + rows * rh - 26 + pad - y


def background(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "03", "Background", "Experience and tools")
    if wide:
        gap = 24
        lw = (W - gap) * 7 / 12
        rw = W - gap - lw
        th = timeline(Svg(W), T, 0, 0, lw, True)
        h = max(th, tool_grid(Svg(W), T, 0, 0, rw, True))
        mark = len(s.parts)
        glass_card(s, T, 0, y, lw, h, hue=HUES[0], glow_at=(60, y + 40))
        timeline(s, T, 0, y + (h - th) / 2, lw, True)
        group(s, mark, 'class="f" style="animation-delay:.1s"')
        mark = len(s.parts)
        glass_card(s, T, lw + gap, y, rw, h, hue=HUES[2], glow_at=(W - 60, y + h - 40))
        tool_grid(s, T, lw + gap, y, rw, True)
        group(s, mark, 'class="f" style="animation-delay:.2s"')
        return s.render(y + h + 4, "Experience and tools")
    h1 = timeline(Svg(W), T, 0, 0, W, False)
    mark = len(s.parts)
    glass_card(s, T, 0, y, W, h1, hue=HUES[0], glow_at=(60, y + 40))
    timeline(s, T, 0, y, W, False)
    group(s, mark, 'class="f" style="animation-delay:.1s"')
    y += h1 + 20
    h2 = tool_grid(Svg(W), T, 0, 0, W, False)
    mark = len(s.parts)
    glass_card(s, T, 0, y, W, h2, hue=HUES[2], glow_at=(W - 60, y + h2 - 40))
    tool_grid(s, T, 0, y, W, False)
    group(s, mark, 'class="f" style="animation-delay:.2s"')
    return s.render(y + h2 + 4, "Experience and tools")


def contact(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W, x = (1280, 72) if wide else (640, 40)
    s = Svg(W)
    s.extra_defs.append(f'<linearGradient id="g" x2="1"><stop offset="0" stop-color="{HUES[0]}"/>'
                        f'<stop offset="1" stop-color="{HUES[2]}"/></linearGradient>'
                        '<linearGradient id="sh" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                        '<stop offset=".5" stop-color="#fff" stop-opacity=".45"/>'
                        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    lsz, tsz, ssz, bsz, bh = (15, 52, 20, 18, 54) if wide else (19, 50, 24, 22, 66)
    y = 72 if wide else 56
    s.text(MEDIUM, lsz, x, y, "GET IN TOUCH", T["accent"], track=0.12)
    y += lsz + 24
    for line in wrap(DISPLAY, tsz, "Have something the team needs built?", 720 if wide else W - 2 * x):
        s.text(DISPLAY, tsz, x - tsz * 0.03, y, line, T["name"], track=-0.02)
        y += tsz * 1.12
    y += 10
    for line in wrap(REGULAR, ssz, "Tell me what is slowing your team down.", W - 2 * x):
        s.text(REGULAR, ssz, x, y, line, T["tag"])
        y += ssz * 1.4
    y += 24
    label = f"{EMAIL}   →"
    bw = width(MEDIUM, bsz, label) + 2 * bsz * 1.3
    s.extra_defs.append(f'<clipPath id="bc"><rect x="{x}" y="{y:.1f}" width="{bw:.1f}" height="{bh}" '
                        f'rx="{bh / 2}"/></clipPath>')
    s.parts.append(f'<rect x="{x}" y="{y:.1f}" width="{bw:.1f}" height="{bh}" rx="{bh / 2}" fill="url(#g)"/>')
    s.parts.append(f'<g clip-path="url(#bc)"><rect class="sh" x="{x - 160}" y="{y:.1f}" width="140" '
                   f'height="{bh}" fill="url(#sh)"/></g>')
    s.css += (".sh{transform-box:view-box;animation:sh 8s ease-in-out 1.5s infinite}"
              f"@keyframes sh{{0%{{transform:translateX(0)}}11%,100%{{transform:translateX({bw + 320:.0f}px)}}}}")
    s.text(MEDIUM, bsz, x + bsz * 1.3, y + (bh - MEDIUM.cap * bsz) / 2, label, "#ffffff")
    y += bh
    if wide:
        H = y + 72
        plate(s, T, f"contact-{theme}.jpg", W, H, None, "k")
    else:
        H = y + 40 + 140
        plate(s, T, f"contact-{theme}.jpg", W, H, (y + 40, H), "k")
    return s.render(H, "Get in touch")


PANELS = {"header": header, "focus": focus, "approach": approach, "background": background, "contact": contact}

ALTS = {
    "header": f"{NAME}. Software Engineer at Drewlo Holdings. {TAGLINE} Now: {NOW}. {META.replace('  ·  ', ', ')}.",
    "focus": "What I work on. " + " ".join(f"{t}: {d}" for _, t, d in FOCUS),
    "approach": "How I work. " + " ".join(f"{i + 1}. {t}: {b}" for i, (t, b) in enumerate(APPROACH)),
    "background": ("Experience and tools. "
                   + " ".join(f"{r}, {o.replace('  ·  ', ', ')}, {w}." for r, o, w in EXPERIENCE)
                   + " Tools: " + ", ".join(label for _, label in TOOLS_ROW) + "."),
    "activity": "Contribution activity over the last year.",
    "contact": f"Have something the team needs built? Tell me what is slowing your team down. Email {EMAIL}.",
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
                kb = len(svg.encode()) / 1024
                if kb > 130:
                    raise SystemExit(f"{fname} is {kb:.0f} KB (budget 130)")
                (ASSETS / fname).write_text(svg, encoding="utf-8", newline="\n")
                ver[fname] = hashlib.sha256(svg.encode()).hexdigest()[:8]
                print(f"{fname:32} {kb:6.1f} KB")
    blocks = [picture("header", ALTS["header"], ver), INTRO]
    for name in ("focus", "approach", "background", "activity"):
        blocks.append(picture(name, ALTS[name], ver))  # activity: no hash, rebuilt daily
    blocks.append(f'<a href="mailto:{EMAIL}">\n{picture("contact", ALTS["contact"], ver)}\n</a>')
    blocks.append(f'<p align="center"><a href="mailto:{EMAIL}">{EMAIL}</a></p>')
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
    print("README.md written")


if __name__ == "__main__":
    main()
