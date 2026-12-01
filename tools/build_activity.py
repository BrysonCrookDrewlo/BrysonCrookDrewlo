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
    weeks = cal["weeks"] if wide else cal["weeks"][-26:]
    title = "A year of work" if wide else "Six months of work"
    y = section_head(s, T, variant, "04", "Activity", title)
    counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    cuts = [counts[int(len(counts) * q)] for q in (0.25, 0.5, 0.75)] if counts else [0, 0, 0]
    msz, tsz = (14, 17) if wide else (19, 22)
    pitch = W / len(weeks)
    cx0 = pitch / 2 - pitch * 0.32  # first dot left edge sits at x=0
    r = pitch * 0.32
    grid_y = y + MEDIUM.cap * msz + 22
    last_month = None
    for wi, w in enumerate(weeks):
        cx = wi * pitch + pitch / 2 - cx0
        first = w["contributionDays"][0]["date"]
        if first[5:7] != last_month and wi < len(weeks) - 2:
            if last_month is not None or int(first[8:10]) <= 7:
                s.text(MEDIUM, msz, max(0, cx - r), y, date.fromisoformat(first).strftime("%b").upper(), T["faint"],
                       track=0.1)
            last_month = first[5:7]
        for d in w["contributionDays"]:
            di = date.fromisoformat(d["date"]).isoweekday() % 7
            cy = grid_y + di * pitch + pitch / 2
            lv = level(d["contributionCount"], cuts)
            if lv == 0:
                s.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .55:.1f}" fill="{T["rule"]}"/>')
            else:
                op = ((.3, .55, .8, 1) if theme == "light" else (.25, .45, .62, .8))[lv - 1]
                s.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{T["accent"]}" '
                               f'fill-opacity="{op}"/>')
    cap_y = grid_y + 7 * pitch + 24
    total = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
    caption = (f"{total:,} contributions in the last year, including private work." if wide
               else f"{total:,} contributions in the last six months")
    if width(REGULAR, tsz, caption) > W:
        raise SystemExit(f"{variant}: caption does not fit")
    s.text(REGULAR, tsz, 0, cap_y, caption, T["faint"])
    return s.render(cap_y + MEDIUM.cap * tsz + 8, "Activity")


def main() -> None:
    cal = fetch()
    for variant in ("wide", "narrow"):
        for theme in ("dark", "light"):
            name = f"activity{'-narrow' if variant == 'narrow' else ''}-{theme}.svg"
            (ASSETS / name).write_text(build(cal, variant, theme), encoding="utf-8", newline="\n")
            print(name)


if __name__ == "__main__":
    main()
