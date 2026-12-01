"""Build every profile image (except activity) and README.md.

Run from tools/:  python build_profile.py
Needs: fonttools, uharfbuzz.  Activity is built by build_activity.py (daily Action).
"""

from __future__ import annotations

import hashlib

from aurora import ASSETS, LIGHT, MEDIUM, REGULAR, ROOT, THEMES, Svg, section_head, width, wrap

EMAIL = "bcrook@drewloholdings.com"
NAME = "Bryson Crook"
EYEBROW = "SOFTWARE ENGINEER  ·  DREWLO HOLDINGS"
TAGLINE = "AI, automation and internal software for property management and construction."
NOW = "Bringing self-hosted AI into everyday operations"

# 24-unit line icons
ICONS = {
    "ai": "M12 3l1.8 4.9 4.9 1.8-4.9 1.8L12 16.4l-1.8-4.9-4.9-1.8 4.9-1.8z"
          "M18.5 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z",
    "auto": "M4.5 12a7.5 7.5 0 0 1 12.8-5.3L19.5 9M19.5 4.5V9H15"
            "M19.5 12a7.5 7.5 0 0 1-12.8 5.3L4.5 15M4.5 19.5V15H9",
    "data": "M4 20h16M6.5 20v-7M11.5 20V6M16.5 20v-10",
    "tools": "M3.5 5.5h17v13h-17zM3.5 9.5h17M6.5 7.5h.01M9 7.5h.01",
}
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
    ("Software Engineer", "Drewlo Holdings, property management and construction", "2025 – NOW"),
    ("Bachelor of Engineering", "Western University", "2025"),
]
TOOLS_LIST = ["Python", "TypeScript", "SQL", "React", "Next.js", "FastAPI", "PostgreSQL", "Docker", "CUDA",
              "Linux", "Azure", "Claude"]


def group(s: Svg, mark: int, attrs: str) -> None:
    s.parts[mark:] = [f"<g {attrs}>{''.join(s.parts[mark:])}</g>"]


# --------------------------------------------------------------------------- the drawing


def rect(x: float, y: float, w: float, h: float) -> str:
    return f"M{x} {y}h{w}v{h}h{-w}z"


def building(s: Svg, T: dict, ox: float, oy: float, k: float) -> None:
    """An architectural elevation in a 460x300 box at (ox, oy), scale k; ground at local y=300."""
    def P(d: str) -> str:  # local -> view coords for a path of absolute M/L/H/V/h/v commands
        out, num, i = [], "", 0
        toks = []
        for ch in d + " ":
            if ch.isalpha():
                if num:
                    toks.append(num)
                    num = ""
                toks.append(ch)
            elif ch in " ,":
                if num:
                    toks.append(num)
                    num = ""
            elif ch == "-" and num and num[-1] != "e":
                toks.append(num)
                num = "-"
            else:
                num += ch
        if num:
            toks.append(num)
        cmd = ""
        axis = 0
        for t in toks:
            if t.isalpha():
                cmd = t
                axis = 0
                out.append(t)
                continue
            v = float(t)
            if cmd in "ML":
                v = ox + v * k if axis == 0 else oy + v * k
                axis ^= 1
            elif cmd == "H":
                v = ox + v * k
            elif cmd == "V":
                v = oy + v * k
            else:  # relative h/v/z
                v = v * k
            out.append(f"{v:.1f}")
        return " ".join(out)

    sw, thin = 2.0, 1.33
    t0 = 0.15
    # faint floor lines and the mullions sit under the outline
    for fy in (99, 137, 175, 213):
        s.line(P(f"M120 {fy}H300"), T["rule"], 0.8, cls="dr", delay=t0)
    outline = [
        "M120 300V48H300V300",                      # main tower
        "M30 300V148H120M300 110H420V300",          # wings
    ]
    for d in outline:
        s.line(P(d), T["fg"], sw, cls="dr", delay=t0)
    cornices = ["M114 48H306M114 40H306V48H114Z", "M24 142H120V148H24Z", "M300 104H426V110H300"]
    for d in cornices:
        s.line(P(d), T["fg"], thin, cls="dr", delay=t0)
    wins = []
    for row in range(5):
        for col in range(4):
            wins.append((138 + col * 42, 68 + row * 38, 22, 24, True))
    for row in range(3):
        for col in range(2):
            wins.append((50 + col * 36, 182 + row * 38, 18, 22, False))
    for row in range(4):
        for col in range(3):
            wins.append((318 + col * 34, 144 + row * 38, 18, 22, False))
    lit = {6, 22, 29}
    for i, (x, y, w, h, mull) in enumerate(wins):
        if i in lit:
            s.parts.append(f'<path d="{P(rect(x, y, w, h))}" fill="{T["accent"]}" fill-opacity=".10"/>')
        s.line(P(rect(x, y, w, h)), T["accent"] if i in lit else T["muted"], thin, cls="dr", delay=t0)
        if mull:
            s.line(P(f"M{x + w / 2} {y}V{y + h}"), T["accent"] if i in lit else T["muted"], 0.8, cls="dr", delay=t0)
    s.line(P("M196 300V262H224V300M186 256H234"), T["fg"], thin, cls="dr", delay=t0)  # door + canopy
    s.line(P("M-16 300H484"), T["fg"], sw, cls="dr", delay=t0)  # ground under the masses
    # dash-dot centreline and dimension line in the accent
    s.parts.append(f'<path class="f" style="animation-delay:1.2s" d="{P("M210 0V300")}" fill="none" '
                   f'stroke="{T["accent"]}" stroke-width="0.8" stroke-dasharray="10 4 2 4"/>')
    s.line(P("M120 18H300M120 10V26M300 10V26M116 22L124 14M296 22L304 14"), T["accent"], 1.1, cls="dr", delay=t0)


# --------------------------------------------------------------------------- panels


def header(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    eb, nm, tg, nw = (15, 96, 22, 17) if wide else (21, 76, 26, 21)
    if wide:
        k, ox, oy = 1.0, W - 484, 40
        ground = oy + 300 * k
        y = 72
    else:
        k = 1.0
        ox, oy = 16, 24
        ground = oy + 300 * k
        y = ground + 56
    building(s, T, ox, oy, k)
    s.line(f"M0 {ground:.1f}H{W}", T["rule"], 1, cls="dr", delay=0.05)
    s.text(MEDIUM, eb, 0, y, EYEBROW, T["muted"], track=0.14, cls="f", style="animation-delay:.1s")
    y += MEDIUM.cap * eb + 30
    s.text(LIGHT, nm, -nm * 0.05, y, NAME, T["fg"], track=-0.02, cls="f", style="animation-delay:.2s")
    y += LIGHT.cap * nm + 34
    for line in wrap(REGULAR, tg, TAGLINE, 640 if wide else W):
        s.text(REGULAR, tg, 0, y, line, T["muted"], cls="f", style="animation-delay:.35s")
        y += tg * 1.45
    y += 32 - tg * 0.45
    mark = len(s.parts)
    r = 4 if wide else 5
    s.parts.append(f'<circle cx="{r}" cy="{y + MEDIUM.cap * nw / 2:.1f}" r="{r}" fill="{T["accent"]}"/>')
    lw = s.text(MEDIUM, nw, 2 * r + 12, y, "NOW", T["accent"], track=0.14)
    for i, line in enumerate(wrap(REGULAR, nw, NOW, W - (2 * r + 26 + lw))):
        s.text(REGULAR, nw, 2 * r + 26 + lw, y + i * nw * 1.45, line, T["fg"])
        last = y + i * nw * 1.45
    group(s, mark, 'class="f" style="animation-delay:.5s"')
    H = max(ground, last + MEDIUM.cap * nw) + (40 if wide else 48)
    return s.render(H, NAME)


def focus(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "01", "Focus", "What I work on", top=0)
    cols, gx, gy = (2, 72, 48) if wide else (1, 0, 44)
    cw = (W - gx * (cols - 1)) / cols
    isz, tsz, dsz = (36, 22, 19) if wide else (44, 30, 24)
    tx = isz + 28
    texts = [wrap(REGULAR, dsz, d, cw - tx) for _, _, d in FOCUS]
    ih = MEDIUM.cap * tsz + 18 + max(len(t) for t in texts) * dsz * 1.55
    for i, (key, title, _) in enumerate(FOCUS):
        cx = (i % cols) * (cw + gx)
        cy = y + (i // cols) * (ih + gy)
        mark = len(s.parts)
        k = isz / 24
        s.parts.append(f'<path d="{ICONS[key]}" transform="translate({cx:.1f} {cy - 4:.1f}) scale({k:.3f})" '
                       f'fill="none" stroke="{T["fg"]}" stroke-width="{1.25 / k:.2f}" '
                       'stroke-linecap="round" stroke-linejoin="round"/>')
        s.text(MEDIUM, tsz, cx + tx, cy, title, T["fg"])
        ty = cy + MEDIUM.cap * tsz + 18
        for line in texts[i]:
            s.text(REGULAR, dsz, cx + tx, ty, line, T["muted"])
            ty += dsz * 1.55
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .08:.2f}s"')
    rows = -(-len(FOCUS) // cols)
    return s.render(y + rows * ih + (rows - 1) * gy + 8, "What I work on")


def approach(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "02", "Approach", "How I work")
    nsz, tsz, bsz = (40, 22, 19) if wide else (48, 30, 24)
    if wide:
        gx = 72
        cw = (W - 2 * gx) / 3
        bottom = y
        for i, (title, body) in enumerate(APPROACH):
            cx = i * (cw + gx)
            mark = len(s.parts)
            s.line(f"M{cx:.1f} {y:.1f}H{cx + cw:.1f}", T["rule"], 1)
            s.text(MEDIUM, 15, cx, y + 20, f"0{i + 1}", T["muted"], track=0.14)
            ty = y + 20 + MEDIUM.cap * 15 + 24
            s.text(MEDIUM, tsz, cx, ty, title, T["fg"])
            ty += MEDIUM.cap * tsz + 16
            for line in wrap(REGULAR, bsz, body, cw):
                s.text(REGULAR, bsz, cx, ty, line, T["muted"])
                ty += bsz * 1.55
            group(s, mark, f'class="f" style="animation-delay:{.1 + i * .1:.2f}s"')
            bottom = max(bottom, ty)
        return s.render(bottom, "How I work")
    tx = 72
    for i, (title, body) in enumerate(APPROACH):
        mark = len(s.parts)
        s.line(f"M0 {y:.1f}H{W}", T["rule"], 1)
        s.text(MEDIUM, 21, 0, y + 24, f"0{i + 1}", T["muted"], track=0.14)
        s.text(MEDIUM, tsz, tx, y + 24, title, T["fg"])
        ty = y + 24 + MEDIUM.cap * tsz + 16
        for line in wrap(REGULAR, bsz, body, W - tx):
            s.text(REGULAR, bsz, tx, ty, line, T["muted"])
            ty += bsz * 1.55
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .1:.2f}s"')
        y = ty + 36
    return s.render(y - 36, "How I work")


def background(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "03", "Background", "Experience and tools")
    rsz, osz, dsz, lsz, tsz = (22, 18, 15, 15, 19) if wide else (30, 23, 21, 21, 24)
    lw = (W - 72) * 7 / 12 if wide else W
    # experience rows
    ey = y
    for i, (role, org, when) in enumerate(EXPERIENCE):
        mark = len(s.parts)
        if wide:
            dw = width(MEDIUM, dsz, when, 0.14)
            s.text(MEDIUM, dsz, lw - dw, ey + (MEDIUM.cap * rsz - MEDIUM.cap * dsz), when, T["muted"], track=0.14)
        s.text(MEDIUM, rsz, 0, ey, role, T["fg"])
        oy = ey + MEDIUM.cap * rsz + 14
        for line in wrap(REGULAR, osz, org, lw - (140 if wide else 0)):
            s.text(REGULAR, osz, 0, oy, line, T["muted"])
            oy += osz * 1.5
        if not wide:
            s.text(MEDIUM, dsz, 0, oy + 4, when, T["muted"], track=0.14)
            oy += dsz * 1.5 + 4
        group(s, mark, f'class="f" style="animation-delay:{.1 + i * .1:.2f}s"')
        ey = oy + 20
        if i < len(EXPERIENCE) - 1:
            s.line(f"M0 {ey:.1f}H{lw:.1f}", T["rule"], 1)
            ey += 32
    # tools: a quiet two-column list
    if wide:
        tx, ty = lw + 72, y
    else:
        tx, ty = 0, ey + 40
        s.line(f"M0 {ty - 20:.1f}H{W}", T["rule"], 1)
        ty += 12
    mark = len(s.parts)
    s.text(MEDIUM, lsz, tx, ty, "TOOLS", T["muted"], track=0.14)
    ty += MEDIUM.cap * lsz + 26
    cols = 3
    cw = ((W - tx) if wide else W) / cols
    rows = -(-len(TOOLS_LIST) // cols)
    for i, name in enumerate(TOOLS_LIST):
        c, r = divmod(i, rows)
        x = tx + c * cw
        yy = ty + r * tsz * 1.6
        s.text(REGULAR, tsz, x, yy, name, T["fg"])
    group(s, mark, 'class="f" style="animation-delay:.3s"')
    bottom = max(ey - 20, ty + (rows - 1) * tsz * 1.6 + MEDIUM.cap * tsz)
    return s.render(bottom + 8, "Experience and tools")


def contact(variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = 32
    s.line(f"M0 {y}H{W}", T["rule"], 1)
    lsz, tsz, ssz, esz = (15, 52, 20, 24) if wide else (19, 52, 24, 28)
    y += 48
    s.text(MEDIUM, lsz, 0, y, "GET IN TOUCH", T["muted"], track=0.14)
    y += MEDIUM.cap * lsz + 24
    for line in wrap(LIGHT, tsz, "Have something the team needs built?", W):
        s.text(LIGHT, tsz, -tsz * 0.03, y, line, T["fg"], track=-0.01)
        y += tsz * 1.15
    y += 8
    s.text(REGULAR, ssz, 0, y, "Tell me what is slowing your team down.", T["muted"])
    y += ssz * 1.5 + 22
    ew = s.text(MEDIUM, esz, 0, y, EMAIL, T["fg"])
    ay = y + MEDIUM.cap * esz / 2
    s.line(f"M{ew + 20:.1f} {ay:.1f}h{28}M{ew + 38:.1f} {ay - 9:.1f}l10 9-10 9", T["accent"], 1.6)
    uy = y + MEDIUM.cap * esz + 14
    s.line(f"M0 {uy:.1f}H{ew + 48:.1f}", T["accent"], 1.4, cls="dr", delay=0.4)
    return s.render(uy + 16, "Get in touch")


PANELS = {"header": header, "focus": focus, "approach": approach, "background": background, "contact": contact}

ALTS = {
    "header": f"{NAME}. Software Engineer at Drewlo Holdings. {TAGLINE} Now: {NOW}.",
    "focus": "What I work on. " + " ".join(f"{t}: {d}" for _, t, d in FOCUS),
    "approach": "How I work. " + " ".join(f"{i + 1}. {t}: {b}" for i, (t, b) in enumerate(APPROACH)),
    "background": ("Experience and tools. " + " ".join(f"{r}, {o}, {w.replace('NOW', 'present')}."
                                                       for r, o, w in EXPERIENCE)
                   + " Tools: " + ", ".join(TOOLS_LIST) + "."),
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
                (ASSETS / fname).write_text(svg, encoding="utf-8", newline="\n")
                ver[fname] = hashlib.sha256(svg.encode()).hexdigest()[:8]
                print(f"{fname:32} {len(svg.encode()) / 1024:6.1f} KB")
    blocks = [picture("header", ALTS["header"], ver)]
    for name in ("focus", "approach", "background", "activity"):
        blocks.append(picture(name, ALTS[name], ver))  # activity: no hash, rebuilt daily
    blocks.append(f'<a href="mailto:{EMAIL}">\n{picture("contact", ALTS["contact"], ver)}\n</a>')
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
    print("README.md written")


if __name__ == "__main__":
    main()
