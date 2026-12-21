"""Regenerate card.svg from live GitHub profile data. Runs daily via GitHub Actions."""
import collections, datetime, json, os, urllib.request
from xml.sax.saxutils import escape

USER = "bashmohandes-ahmed"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

user = get(f"https://api.github.com/users/{USER}")
repos, page = [], 1
while True:
    batch = get(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
    if not batch: break
    repos += batch; page += 1

public = user["public_repos"]
deploys = sum(1 for r in repos if r.get("homepage"))
since = user["created_at"][:4]
langs = collections.Counter(r["language"] for r in repos if r.get("language"))
# Go is a headline skill (PayLedger is Go-first; Farag Hotel runs Go payment
# services), so count every repo that actually contains Go, not only repos
# where Go is the primary language.
go_repos = langs["Go"]
for extra in ("Farag-Hotel",):
    try:
        if "Go" in get(f"https://api.github.com/repos/{USER}/{extra}/languages"):
            go_repos += 1
    except Exception:
        pass
groups = [("JavaScript / TypeScript", langs["JavaScript"] + langs["TypeScript"], "#f1c40f"),
          ("HTML / CSS", langs["HTML"] + langs["CSS"], "#ff6b5e"),
          ("Swift", langs["Swift"], "#c39bd3"),
          ("Go · Python · C++ · C · Java", go_repos + langs["Python"] + langs["C++"] + langs["C"] + langs["Java"], "#00add8")]
top = max((n for _, n, _ in groups), default=1) or 1
today = datetime.date.today().strftime("%d %b %Y")

rows = ""
for i, (name, n, color) in enumerate(groups):
    y = 312 + i * 50
    w = max(64, int(704 * n / top))  # keep small-but-real stacks visible
    rows += (f'<text x="28" y="{y}">{escape(name)}</text><text x="732" y="{y}" text-anchor="end">{n} repos</text>'
             f'<rect x="28" y="{y+10}" width="704" height="8" rx="4" fill="#21262d"/>'
             f'<rect x="28" y="{y+10}" width="{w}" height="8" rx="4" fill="{color}"/>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="610" viewBox="0 0 760 610" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<rect width="760" height="610" rx="18" fill="#0d1117"/>
<rect x="28" y="28" width="92" height="92" rx="20" fill="#ffffff"/>
<g fill="#2bb3a3"><rect x="46" y="46" width="18" height="56"/><rect x="46" y="84" width="36" height="18"/><rect x="82" y="46" width="18" height="18"/><rect x="82" y="84" width="18" height="18"/></g>
<text x="140" y="66" font-size="36" font-weight="700" fill="#f0f6fc">{escape(user["name"] or USER)}</text>
<text x="140" y="98" font-size="20" fill="#39c5cf">@{USER} ↗</text>
<text x="140" y="126" font-size="19" fill="#8b949e">Software Engineer · Go · Cloud · open to hire</text>
<rect x="28" y="150" width="220" height="118" rx="14" fill="#161b22" stroke="#30363d"/>
<rect x="270" y="150" width="220" height="118" rx="14" fill="#161b22" stroke="#30363d"/>
<rect x="512" y="150" width="220" height="118" rx="14" fill="#161b22" stroke="#30363d"/>
<text x="138" y="205" font-size="34" font-weight="700" fill="#f0f6fc" text-anchor="middle">{public}</text>
<text x="138" y="240" font-size="17" fill="#8b949e" text-anchor="middle">public repos</text>
<text x="380" y="205" font-size="34" font-weight="700" fill="#f0f6fc" text-anchor="middle">{deploys}</text>
<text x="380" y="240" font-size="17" fill="#8b949e" text-anchor="middle">live deploys</text>
<text x="622" y="205" font-size="34" font-weight="700" fill="#f0f6fc" text-anchor="middle">{since}</text>
<text x="622" y="232" font-size="17" fill="#8b949e" text-anchor="middle">on GitHub</text>
<text x="622" y="256" font-size="17" fill="#8b949e" text-anchor="middle">since</text>
<g font-size="18" fill="#8b949e">{rows}</g>
<text x="28" y="582" font-size="16" fill="#6e7681">GitHub snapshot · {today} · auto-updated daily</text>
</svg>'''
open("card.svg", "w").write(svg)
print(public, deploys, since, groups)

# Cache-bust the README image URL so GitHub's image proxy serves fresh data.
import re
try:
    readme = open("README.md").read()
    stamp = datetime.datetime.utcnow().strftime("%Y%m%d%H%M")
    readme = re.sub(r'card\.svg(\?v=[^")\s]*)?', f"card.svg?v={stamp}", readme)
    open("README.md", "w").write(readme)
except FileNotFoundError:
    pass
