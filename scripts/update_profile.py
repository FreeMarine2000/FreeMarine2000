#!/usr/bin/env python3
"""Refresh the live parts of the profile: flight log and fuel mix.

Public repositories only. Needs GITHUB_TOKEN. Run daily by .github/workflows/update-profile.yml.
"""
import base64
import json
import os
import urllib.request

import flight_log
from flight_log import ROOT, USER, text


def api(path, body=None):
    req = urllib.request.Request(
        "https://api.github.com/" + path, data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def languages(count=5):
    q = """query($u:String!){user(login:$u){repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
      nodes{languages(first:20){edges{size node{name}}}}}}}"""
    size = {}
    for r in api("graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            size[e["node"]["name"]] = size.get(e["node"]["name"], 0) + e["size"]
    total = sum(size.values())
    return [(n, 100 * s / total) for n, s in sorted(size.items(), key=lambda x: -x[1])[:count]]


def width(s, size, track=0):
    return sum(flight_log.FONT["glyphs"][c][0] * size / flight_log.FONT["unitsPerEm"] + track for c in s) - track


def fuel(langs):
    """Language shares under an F-14 taking on fuel (assets/fuel-mix-bg.jpg, public domain)."""
    W, H = 1200, 640
    col = (W - 96) / len(langs)
    room, top, out = col - 30, langs[0][1], []
    for i, (name, pct) in enumerate(langs):
        x = 48 + i * col
        label = "".join(c if c in flight_log.FONT["glyphs"] else " " for c in name.upper())
        size = min(27, 27 * room / width(label, 27, 1))
        full = max(room * pct / top, 6)
        out.append(f'{text(f"{max(pct, 1):.0f}%", x, 548, 66, "#fff4e2")}{text(label, x, 582, size, "#ffd27a", 1)}'
                   f'<rect class="fill" x="{x:.1f}" y="600" width="{full:.1f}" height="10" rx="5" fill="#ffd27a" style="animation-delay:{.18 * i:.2f}s"/>')
    # The jet's own lights: x, y, halo radius, colour, seconds per twinkle, head start.
    lamps = "".join(
        f'<g transform="translate({x} {y})"><g class="led" style="animation-duration:{t}s;animation-delay:-{d}s">'
        f'<circle r="{r * 1.25:.1f}" fill="url(#{c})"/><g class="flare" style="animation-duration:{t}s;animation-delay:-{d}s">'
        f'<ellipse rx="{r * 1.9:.1f}" ry="{r * .055:.2f}" fill="url(#{c}s)"/><ellipse rx="{r * .055:.2f}" ry="{r * 1.05:.1f}" fill="url(#{c}s)"/></g>'
        f'<circle r="{r * .15:.1f}" fill="url(#core)"/></g></g>'
        for x, y, r, c, t, d in (
            (354, 263, 26, "green", 3.1, .4), (665, 268, 22, "green", 3.7, 2.2),
            (912, 256, 28, "red", 3.3, 1.5), (738, 300, 18, "red", 2.7, .9),
            (752, 305, 22, "red", 3.9, 3.0), (797, 412, 38, "red", 2.9, 2.0)))
    photo = base64.b64encode((ROOT / "assets" / "fuel-mix-bg.jpg").read_bytes()).decode()
    alt = ", ".join(f"{n} {p:.0f}%" for n, p in langs)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">
<style>
.cam{{transform-origin:720px 280px;animation:cam 14s ease-in-out infinite alternate}}@keyframes cam{{to{{transform:scale(1.06) rotate(-.7deg)}}}}
.led{{opacity:.75;animation:led 3s ease-in-out infinite}}@keyframes led{{0%,100%{{opacity:.3}}18%{{opacity:.55}}26%{{opacity:.42}}42%{{opacity:1}}50%{{opacity:.86}}56%{{opacity:1}}78%{{opacity:.45}}}}
.flare{{opacity:.35;animation:flare 3s ease-in-out infinite}}@keyframes flare{{0%,26%,100%{{transform:scale(.3);opacity:0}}42%{{transform:scale(1);opacity:.9}}50%{{transform:scale(.85);opacity:.6}}56%{{transform:scale(1.05);opacity:.9}}78%{{transform:scale(.4);opacity:0}}}}
.sun{{opacity:.5;animation:sun 4s ease-in-out infinite alternate}}@keyframes sun{{from{{opacity:.15}}to{{opacity:.75}}}}
.fill{{transform-box:fill-box;transform-origin:0 50%;animation:fill 1.8s cubic-bezier(.2,.8,.3,1) backwards}}@keyframes fill{{from{{transform:scaleX(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<radialGradient id="red"><stop stop-color="#ffe4da"/><stop offset=".1" stop-color="#ff5a3c" stop-opacity=".95"/><stop offset=".3" stop-color="#ff2a14" stop-opacity=".42"/><stop offset=".6" stop-color="#ff2a14" stop-opacity=".1"/><stop offset="1" stop-color="#ff2a14" stop-opacity="0"/></radialGradient>
<radialGradient id="green"><stop stop-color="#effff9"/><stop offset=".1" stop-color="#4bf5bd" stop-opacity=".95"/><stop offset=".3" stop-color="#22dca0" stop-opacity=".4"/><stop offset=".6" stop-color="#22dca0" stop-opacity=".1"/><stop offset="1" stop-color="#22dca0" stop-opacity="0"/></radialGradient>
<radialGradient id="reds"><stop stop-color="#fff"/><stop offset=".25" stop-color="#ff9a80" stop-opacity=".8"/><stop offset="1" stop-color="#ff3a22" stop-opacity="0"/></radialGradient>
<radialGradient id="greens"><stop stop-color="#fff"/><stop offset=".25" stop-color="#a5ffe0" stop-opacity=".8"/><stop offset="1" stop-color="#2be0a8" stop-opacity="0"/></radialGradient>
<radialGradient id="core"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop stop-color="#ffe9a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffb43a" stop-opacity="0"/></radialGradient>
<clipPath id="sky"><path d="M0 478L225 272L455 44L500 33H598L612 66H1200V640H0Z"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#card)">
<g class="cam"><image width="{W}" height="{H}" href="data:image/jpeg;base64,{photo}"/>
<g clip-path="url(#sky)"><ellipse class="sun" cx="470" cy="100" rx="250" ry="130" fill="url(#glow)"/></g>
{lamps}</g>
{chr(10).join(out)}
</g></svg>
"""


if __name__ == "__main__":
    # Fetch everything first, so a failed request leaves the page as it was.
    log, mix = flight_log.render(*flight_log.fetch()), fuel(languages())
    (ROOT / "assets" / "flight-log.svg").write_text(log, encoding="utf-8")
    (ROOT / "assets" / "fuel-mix.svg").write_text(mix, encoding="utf-8")
    print("profile updated")
