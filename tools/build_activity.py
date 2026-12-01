"""Build the contribution-activity heatmap (wide/narrow x dark/light).

Run by .github/workflows/activity.yml daily, or locally:
    GITHUB_TOKEN=$(gh auth token) python tools/build_activity.py
Reads only the public contribution calendar (private work appears as counts,
never names). Needs: fonttools, uharfbuzz.
"""

from __future__ import annotations

import json
import os
import urllib.request

from datetime import date

from aurora import ASSETS, MEDIUM, REGULAR, THEMES, Svg, glass_card, section_head, width

LOGIN = "BrysonCrookDrewlo"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def fetch() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if "errors" in body:
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level(count: int, cuts: list[int]) -> int:
    if count == 0:
        return 0
    return 1 + sum(count > c for c in cuts)


def build(cal: dict, variant: str, theme: str) -> str:
    T = THEMES[theme]
    wide = variant == "wide"
    W = 1280 if wide else 640
    s = Svg(W)
    y = section_head(s, T, variant, "04", "Activity", "A year of work", note="Updated daily")
    weeks = cal["weeks"] if wide else cal["weeks"][-26:]
    counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    cuts = [counts[int(len(counts) * q)] for q in (0.25, 0.5, 0.75)] if counts else [0, 0, 0]
    pad = 32 if wide else 24
    msz, tsz = (13, 16) if wide else (18, 20)
    gap = 4 if wide else 5
    inner = W - 2 * pad
    cell = (inner - gap * (len(weeks) - 1)) / len(weeks)
    grid_y = y + pad + MEDIUM.cap * msz + 14
    grid_h = 7 * cell + 6 * gap
    cap_y = grid_y + grid_h + 22
    H = cap_y + MEDIUM.cap * tsz + pad - y
    glass_card(s, T, 0, y, W, H)
    today = weeks[-1]["contributionDays"][-1]["date"]
    last_month = None
    for wi, w in enumerate(weeks):
        x = pad + wi * (cell + gap)
        first = w["contributionDays"][0]["date"]
        month = first[5:7]
        if month != last_month and wi < len(weeks) - 2:
            if last_month is not None or int(first[8:10]) <= 7:
                name = date.fromisoformat(first).strftime("%b")
                s.text(MEDIUM, msz, x, y + pad, name, T["muted"])
            last_month = month
        for d in w["contributionDays"]:
            di = date.fromisoformat(d["date"]).isoweekday() % 7
            lv = level(d["contributionCount"], cuts)
            cy = grid_y + di * (cell + gap)
            s.parts.append(f'<rect x="{x:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                           f'rx="{cell * .25:.1f}" fill="{T["heat"][lv]}"/>')
            if d["date"] == today:
                s.parts.append(f'<rect class="p" x="{x - 2.5:.1f}" y="{cy - 2.5:.1f}" width="{cell + 5:.1f}" '
                               f'height="{cell + 5:.1f}" rx="{cell * .3:.1f}" fill="none" stroke="{T["accent"]}" '
                               'stroke-width="1.5"/>')
    s.css += ".p{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.3}}"
    total = cal["totalContributions"]
    caption = (f"{total:,} contributions in the last year, including private work." if wide
               else f"{total:,} contributions in the last year")
    if width(REGULAR, tsz, caption) > inner:
        raise SystemExit(f"{variant}: caption does not fit")
    s.text(REGULAR, tsz, pad, cap_y, caption, T["muted"])
    if wide:
        sw = tsz - 2
        legend_w = width(MEDIUM, tsz, "Less") + 10 + 5 * (sw + 4) + 6 + width(MEDIUM, tsz, "More")
        lx = W - pad - legend_w
        s.text(MEDIUM, tsz, lx, cap_y, "Less", T["muted"])
        bx = lx + width(MEDIUM, tsz, "Less") + 10
        for i, c in enumerate(T["heat"]):
            s.parts.append(f'<rect x="{bx + i * (sw + 4):.1f}" y="{cap_y - 2:.1f}" width="{sw}" height="{sw}" '
                           f'rx="{sw * .25:.1f}" fill="{c}"/>')
        s.text(MEDIUM, tsz, bx + 5 * (sw + 4) + 6, cap_y, "More", T["muted"])
    return s.render(y + H + 4, "Activity")


def main() -> None:
    cal = fetch()
    for variant in ("wide", "narrow"):
        for theme in ("dark", "light"):
            name = f"activity{'-narrow' if variant == 'narrow' else ''}-{theme}.svg"
            (ASSETS / name).write_text(build(cal, variant, theme), encoding="utf-8", newline="\n")
            print(name)


if __name__ == "__main__":
    main()
