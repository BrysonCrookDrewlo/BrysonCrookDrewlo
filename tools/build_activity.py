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

from aurora import ASSETS, MEDIUM, REGULAR, THEMES, Svg, section_head, width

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
    y = section_head(s, T, variant, "04", "Activity", "A year of work")
    weeks = cal["weeks"] if wide else cal["weeks"][-26:]
    counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    cuts = [counts[int(len(counts) * q)] for q in (0.25, 0.5, 0.75)] if counts else [0, 0, 0]
    gap = 5
    cell = (W - gap * (len(weeks) - 1)) / len(weeks)
    cell = min(cell, 22)
    gx = W - (cell * len(weeks) + gap * (len(weeks) - 1))  # right-align so today sits at the edge
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            di = int(__import__("datetime").date.fromisoformat(d["date"]).isoweekday()) % 7
            lv = level(d["contributionCount"], cuts)
            s.parts.append(
                f'<rect x="{gx + wi * (cell + gap):.1f}" y="{y + di * (cell + gap):.1f}" width="{cell:.1f}" '
                f'height="{cell:.1f}" rx="{cell * .25:.1f}" fill="{T["heat"][lv]}"/>'
            )
    y += 7 * cell + 6 * gap + (24 if wide else 28)
    tsz = 16 if wide else 22
    total = cal["totalContributions"]
    caption = (f"{total:,} contributions in the last year, including private work." if wide
               else f"{total:,} contributions in the last year")
    s.text(REGULAR, tsz, 0, y, caption, T["muted"])
    lw = sum(1 for _ in range(5)) * (tsz + 4)
    lx = W - lw - width(MEDIUM, tsz, "Less") - width(MEDIUM, tsz, "More") - 24
    if wide:
        s.text(MEDIUM, tsz, lx, y, "Less", T["muted"])
        bx = lx + width(MEDIUM, tsz, "Less") + 10
        for i, c in enumerate(T["heat"]):
            s.parts.append(f'<rect x="{bx + i * (tsz + 4):.1f}" y="{y - 1:.1f}" width="{tsz}" height="{tsz}" '
                           f'rx="{tsz * .25:.1f}" fill="{c}"/>')
        s.text(MEDIUM, tsz, bx + lw + 6, y, "More", T["muted"])
    return s.render(y + tsz + 8, "Activity")


def main() -> None:
    cal = fetch()
    for variant in ("wide", "narrow"):
        for theme in ("dark", "light"):
            name = f"activity{'-narrow' if variant == 'narrow' else ''}-{theme}.svg"
            (ASSETS / name).write_text(build(cal, variant, theme), encoding="utf-8", newline="\n")
            print(name)


if __name__ == "__main__":
    main()
