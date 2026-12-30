#!/usr/bin/env python3
"""Draw assets/flight-log.svg: the past year of contributions as flight deck lights.

One light per week, over assets/flight-log-bg.jpg (U.S. Navy photo, public domain).

Needs GITHUB_TOKEN. No other dependencies. Run daily by .github/workflows/update-profile.yml.
"""
import datetime as dt
import base64
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = os.environ.get("GH_USER", "FreeMarine2000")
FONT = json.loads((ROOT / "scripts" / "glyphs.json").read_text())
W, H, DECK, TALL = 1200, 640, 594, 104


def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]


def text(s, x, y, size, fill, track=0, anchor="start"):
    k = size / FONT["unitsPerEm"]
    adv = [FONT["glyphs"][c][0] * k + track for c in s]
    x -= {"start": 0, "end": sum(adv) - track}[anchor]
    out = []
    for c, a in zip(s, adv):
        if FONT["glyphs"][c][1]:
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{FONT["glyphs"][c][1]}"/>')
        x += a
    return f'<g fill="{fill}">{"".join(out)}</g>'


def longest_streak(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def counter(n, x, y, size, fill):
    """Digits that roll up from zero and settle on n."""
    k, out = size / FONT["unitsPerEm"], []
    for i, c in enumerate(f"{n:,}"):
        if c.isdigit():
            strip = "".join(text(str(d), x, y + (d - int(c)) * size, size, fill) for d in range(int(c) + 1))
            out.append(f'<g class="roll" style="--from:{int(c) * size}px;animation-delay:{.25 * i:.2f}s">{strip}</g>')
        else:
            out.append(text(c, x, y, size, fill))
        x += FONT["glyphs"][c][0] * k + 2
    return f'<g clip-path="url(#num)">{"".join(out)}</g>'


def render(total, weeks):
    sums = [sum(n for _, n in w) for w in weeks]
    top = max(sums)
    step = (W - 96) / len(sums)
    lights, months, prev = [], [], None
    for i, (n, w) in enumerate(zip(sums, weeks)):
        # Square root keeps quiet weeks visible beside the busiest one.
        h = 10 + (n / top) ** .5 * (TALL - 10) if n else 5
        x = 48 + i * step
        kind = "l" if n else "l off"
        lights.append(f'<rect class="{kind}" x="{x:.1f}" y="{DECK - h:.1f}" width="{step * .56:.1f}" height="{h:.1f}" rx="2.5" style="animation-delay:{i * .05:.2f}s"/>')
        m = dt.date.fromisoformat(w[0][0]).strftime("%b").upper()
        if m != prev and prev is not None and x < W - 90:
            months.append(text(m, x, 626, 22, "#c9b8b0", 1))
        prev = m
    streak = longest_streak([d for w in weeks for d in w])
    days = "DAY" if streak == 1 else "DAYS"
    photo = base64.b64encode((ROOT / "assets" / "flight-log-bg.jpg").read_bytes()).decode()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{total:,} contributions in the last 12 months. Longest streak {streak} {days.lower()}. Busiest week {top}.">
<style>
.cam{{transform-origin:760px 420px;animation:cam 16s ease-in-out infinite alternate}}@keyframes cam{{to{{transform:scale(1.07)}}}}
.steam{{opacity:0;mix-blend-mode:screen;transform-origin:420px 480px;animation:steam 7s linear infinite}}.steam.two{{animation-delay:-3.5s}}
@keyframes steam{{0%{{opacity:0;transform:none}}35%{{opacity:.85}}65%{{opacity:.85}}100%{{opacity:0;transform:translate(-120px,-34px) scale(1.3)}}}}
.sun{{animation:sun 3.4s ease-in-out infinite alternate}}@keyframes sun{{from{{opacity:.35}}}}
.strobe{{opacity:0;animation:strobe 2.6s linear infinite}}@keyframes strobe{{0%,4%{{opacity:1}}9%,100%{{opacity:0}}}}
.l{{--c:#ffe9c7;fill:var(--c);animation:up .7s cubic-bezier(.2,.8,.3,1) backwards,run 5.5s linear infinite;transform-box:fill-box;transform-origin:50% 100%}}
.off{{--c:#8d7a78}}
@keyframes up{{from{{transform:scaleY(0)}}}}
@keyframes run{{0%{{fill:#fff}}2%{{fill:#ff4a35}}7%{{fill:#ff4a35}}20%,100%{{fill:var(--c)}}}}
.roll{{animation:roll 1.8s cubic-bezier(.15,.85,.25,1) backwards}}@keyframes roll{{from{{transform:translateY(var(--from))}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<image id="p" width="{W}" height="{H}" href="data:image/jpeg;base64,{photo}"/>
<radialGradient id="puff"><stop offset=".35" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><ellipse cx="250" cy="425" rx="330" ry="86" fill="url(#puff)"/></mask>
<radialGradient id="glow"><stop stop-color="#fff0b0"/><stop offset=".12" stop-color="#ffb24a" stop-opacity=".8"/><stop offset="1" stop-color="#ff3a1e" stop-opacity="0"/></radialGradient>
<radialGradient id="flash"><stop stop-color="#fff"/><stop offset=".25" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<clipPath id="num"><rect x="30" y="44" width="620" height="122"/></clipPath>
</defs>
<g clip-path="url(#card)">
<g class="cam"><use href="#p"/>
<g mask="url(#m)"><use class="steam" href="#p"/><use class="steam two" href="#p"/></g>
<circle class="sun" cx="39" cy="382" r="150" fill="url(#glow)" opacity=".8"/>
<circle class="strobe" cx="588" cy="97" r="20" fill="url(#flash)"/></g>
{"".join(lights)}
{"".join(months)}
{counter(total, 46, 156, 140, "#fff4e2")}
{text("CONTRIBUTIONS", 50, 202, 30, "#fff4e2", 2)}
{text("THIS PAST YEAR", 50, 238, 30, "#fff4e2", 2)}
{text(f"{streak} {days}", 1152, 92, 56, "#fff4e2", 1, "end")}
{text("LONGEST STREAK", 1152, 126, 27, "#ff7a66", 2, "end")}
{text(str(top), 1152, 196, 56, "#fff4e2", 1, "end")}
{text("BUSIEST WEEK", 1152, 230, 27, "#ff7a66", 2, "end")}
</g></svg>
"""


if __name__ == "__main__":
    (ROOT / "assets" / "flight-log.svg").write_text(render(*fetch()), encoding="utf-8")
    print("wrote assets/flight-log.svg")
