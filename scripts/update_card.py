"""Update the text profile card in README.md from live GitHub data.

Runs daily via GitHub Actions. The card is plain Markdown (a table), styled
after the portfolio site: dark terminal bar, mono labels, lime/cyan/amber
accents. No generated image.
"""
import collections, datetime, json, os, re, urllib.request

USER = "bashmohandes-ahmed"
PORTFOLIO = "https://bashmohandes-ahmedgithubio.vercel.app"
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
followers = user["followers"]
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
# Portfolio palette: lime #c8f04b, cyan #5fd4e6, amber #f2b84b, violet.
groups = [("🟩", "Go · Python · C++ · C · Java",
           go_repos + langs["Python"] + langs["C++"] + langs["C"] + langs["Java"]),
          ("🟦", "JavaScript / TypeScript", langs["JavaScript"] + langs["TypeScript"]),
          ("🟨", "HTML / CSS", langs["HTML"] + langs["CSS"]),
          ("🟪", "Swift", langs["Swift"])]
top = max((n for _, _, n in groups), default=1) or 1
today = datetime.date.today().strftime("%d %b %Y")

def bar(n):
    filled = max(1, round(10 * n / top)) if n else 0
    return "█" * filled + "░" * (10 - filled)

lang_rows = "\n".join(
    f"| {dot} `{name}` | `{bar(n)}` | **{n}** repos |" for dot, name, n in groups)

card = f"""<!-- profile-card:start -->
<div align="center">

`🔴 🟡 🟢  github.com/{USER}`

## [Ahmed Farag ↗]({PORTFOLIO})

**Software Engineer** · Go · Cloud · Telecom — 🟢 open to hire

[`@{USER}`](https://github.com/{USER}) · Mansoura / Cairo, Egypt

| [**{public}**]({PORTFOLIO}) | [**{deploys}**]({PORTFOLIO}) | [**{followers}**](https://github.com/{USER}?tab=followers) | **{since}** |
|:---:|:---:|:---:|:---:|
| `public repos` | `live deploys` | `followers` | `on GitHub since` |

| stack | | |
|:---|:---|---:|
{lang_rows}

<sub><code>GitHub snapshot · {today} · auto-updated daily · click the name for the portfolio</code></sub>

</div>
<!-- profile-card:end -->"""

readme = open("README.md").read()
if "<!-- profile-card:start -->" in readme:
    readme = re.sub(r"<!-- profile-card:start -->.*?<!-- profile-card:end -->",
                    card, readme, flags=re.S)
else:
    # First run: replace the old generated-image card.
    readme = re.sub(r'<div align="center">\s*<a href="[^"]*"><img src="\./card\.svg[^>]*></a>\s*',
                    card + "\n\n<div align=\"center\">\n\n", readme, count=1)
open("README.md", "w").write(readme)
print(public, deploys, followers, since, groups)
