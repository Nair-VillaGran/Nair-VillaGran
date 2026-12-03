"""Draw "la plancha": the last year of contributions as a cutting mat (assets/plancha.svg).

Run: GITHUB_TOKEN=... python3 scripts/plancha.py   (the nightly Action does this)
"""
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.request

from nvg import *

USER = os.environ.get("PROFILE_USER", "Nair-VillaGran")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN (or GH_TOKEN) to read the contribution calendar")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            break
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 2 or (isinstance(e, urllib.error.HTTPError) and e.code < 500):
                raise SystemExit(f"GitHub API request failed: {e}")
            time.sleep(5 * (attempt + 1))
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    user = (data.get("data") or {}).get("user")
    if not user:
        raise SystemExit(f"GitHub user {USER!r} not found")
    cal = user["contributionsCollection"]["contributionCalendar"]
    if not any(w["contributionDays"] for w in cal["weeks"]):
        raise SystemExit("The contribution calendar came back empty")
    return cal


def level(n):
    return 0 if n == 0 else 1 if n <= 3 else 2 if n <= 9 else 3 if n <= 24 else 4


def draw(cal):
    cells = []
    for col, week in enumerate(cal["weeks"]):
        for day in week["contributionDays"]:
            row = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7  # Sunday first, like GitHub
            cells.append((col, row, day["contributionCount"], day["date"]))
    total = cal["totalContributions"]
    best = max(cells, key=lambda c: c[2])
    colors = {1: BROWN, 2: BURNT, 3: ORANGE, 4: PEACH}
    x0, y0, s = 34, 92, 15

    def cell(x, y, lv, extra=""):
        fill = f'fill="{colors[lv]}"' if lv else f'fill="{CREAM}" fill-opacity=".1"'
        return f'<rect x="{x}" y="{y}" width="12" height="12" rx="2.5" {fill}{extra}/>'

    rects = "".join(cell(x0 + c * s, y0 + r * s, level(n), f' class="c" style="animation-delay:{c * 22 + r * 9}ms"')
                    for c, r, n, _ in cells)
    legend = "".join(cell(620 + i * 16, 214, i) for i in range(5))
    tot = f"{total:,}".replace(",", ".")
    bx, by = x0 + best[0] * s + 6, y0 + best[1] * s + 6
    lx, ly = 646, 30  # fixed spot in the header, so it never covers the number or the grid
    css = """.c{transform-box:fill-box;transform-origin:center;animation:pop .35s cubic-bezier(.2,1.6,.4,1) both}
@keyframes pop{from{transform:scale(0)}}
.scan{animation:scan 1.35s linear both}
@keyframes scan{from{transform:translateX(0);opacity:1}92%{opacity:1}to{transform:translateX(800px);opacity:0}}
.fade{animation:fade .6s ease 1.4s both}
@keyframes fade{from{opacity:0}}
@media (prefers-reduced-motion:reduce){.scan{opacity:0}}"""
    body = f"""<defs><pattern id="g" width="15" height="15" x="{x0 - 1.5}" y="{y0 - 1.5}" patternUnits="userSpaceOnUse"><path d="M15 0H0V15" fill="none" stroke="{CREAM}" stroke-opacity=".06"/></pattern></defs>
<rect width="860" height="240" rx="20" fill="{GREEN}"/><rect width="860" height="240" rx="20" fill="url(#g)"/>
{display(tot, 34, 66, 52, CREAM)}
<text x="180" y="46" font-family="{BODY}" font-size="17" font-weight="700" fill="{CREAM}">contribuciones en el último año</text>
<text x="180" y="66" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="{CREAM}" fill-opacity=".6">LA PLANCHA · {cells[0][3]} → {cells[-1][3]}</text>
{rects}
<line class="scan" x1="{x0 - 4}" y1="{y0 - 8}" x2="{x0 - 4}" y2="{y0 + 7 * s + 4}" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round"/>
<g class="fade">
  <circle cx="{bx}" cy="{by}" r="11" fill="none" stroke="{CREAM}" stroke-width="2.5"/>
  <path d="M{lx + 89} {ly + 28} Q{(lx + 89 + bx) / 2:.1f} {min(ly + 28, by - 11) + 20:.1f} {bx} {by - 11}" fill="none" stroke="{CREAM}" stroke-width="2" stroke-dasharray="3 4"/>
  <rect x="{lx}" y="{ly}" width="178" height="28" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="2.5"/>
  <text x="{lx + 89}" y="{ly + 19}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{INK}">récord: {best[2]} en un día</text>
</g>
<text x="34" y="224" font-family="{MONO}" font-size="10.5" fill="{CREAM}" fill-opacity=".55">se regenera cada noche con una GitHub Action</text>
<text x="606" y="224" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{CREAM}" fill-opacity=".55">menos</text>{legend}
<text x="704" y="224" font-family="{MONO}" font-size="10.5" fill="{CREAM}" fill-opacity=".55">más</text>"""
    svg("plancha.svg", 860, 240, f"La plancha: {tot} contribuciones en el último año. Récord: {best[2]} en un día ({best[3]}).", body, css)
    return total, best


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    total, best = draw(fetch())
    print(f"plancha.svg: {total} contributions, best {best[2]} on {best[3]}")
