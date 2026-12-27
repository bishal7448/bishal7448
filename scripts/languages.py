"""Draw metrics/languages.svg from the public, non-fork repositories of a user.

Every project counts equally: a language's score is its average share across
projects. Counting raw bytes instead would let one large repository hide the rest.
"""
import json
import os
import sys
import urllib.request
from html import escape

USER = os.environ["METRICS_USER"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SHOWN = 8
COLORS = {
    "C#": "#178600", "JavaScript": "#f1e05a", "Java": "#b07219", "TSQL": "#e38c00",
    "Python": "#3572A5", "TypeScript": "#3178c6", "HTML": "#e34c26", "CSS": "#663399",
    "HLSL": "#aace60", "PowerShell": "#012456", "Shell": "#89e051", "C++": "#f34b7d",
    "Dockerfile": "#384d54", "Jupyter Notebook": "#DA5B0B", "Go": "#00ADD8",
}
NAMES = {"TSQL": "T-SQL"}
OTHER = "#959da5"


def get(path):
    request = urllib.request.Request("https://api.github.com" + path)
    request.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        request.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def shares():
    repos, page = [], 1
    while batch := get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}"):
        repos += batch
        page += 1
    totals, projects = {}, 0
    for repo in repos:
        if repo["fork"] or repo["private"] or repo["name"] == USER:
            continue
        languages = get(f"/repos/{repo['full_name']}/languages")
        size = sum(languages.values())
        if not size:
            continue
        projects += 1
        for name, count in languages.items():
            totals[name] = totals.get(name, 0) + count / size
    ranked = sorted(((n, t / projects) for n, t in totals.items()), key=lambda x: -x[1])
    return ranked, projects


def draw(ranked, projects):
    if len(ranked) > SHOWN:
        ranked = ranked[: SHOWN - 1] + [("Other", sum(s for _, s in ranked[SHOWN - 1:]))]
    rows = (len(ranked) + 1) // 2
    height = 88 + rows * 26 + 8
    bar, x = [], 16.0
    for name, share in ranked:
        width = share * 448
        bar.append(f'<rect x="{x:.2f}" y="52" width="{width:.2f}" height="10" fill="{COLORS.get(name, OTHER)}"/>')
        x += width
    items = []
    for i, (name, share) in enumerate(ranked):
        left, y = 16 + (i // rows) * 236, 92 + (i % rows) * 26
        items.append(
            f'<circle cx="{left + 6}" cy="{y - 5}" r="6" fill="{COLORS.get(name, OTHER)}"/>'
            f'<text x="{left + 20}" y="{y}">{escape(NAMES.get(name, name))}</text>'
            f'<text x="{left + 206}" y="{y}" text-anchor="end">{share:.1%}</text>'
        )
    label = ", ".join(f"{NAMES.get(n, n)} {s:.1%}" for n, s in ranked)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="{height}" viewBox="0 0 480 {height}" role="img" aria-label="{escape(label, quote=True)}">
<style>text{{font:14px -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:#777}}.t{{font-size:16px;fill:#0366d6}}.s{{font-size:12px}}</style>
<text class="t" x="16" y="22">Languages across {projects} public projects</text>
<text class="s" x="16" y="41">Average share per project, so each one counts equally</text>
<clipPath id="r"><rect x="16" y="52" width="448" height="10" rx="5"/></clipPath>
<g clip-path="url(#r)">{''.join(bar)}</g>
{''.join(items)}
</svg>
"""


if __name__ == "__main__":
    ranked, projects = shares()
    if not ranked:
        sys.exit("No languages found")
    os.makedirs("metrics", exist_ok=True)
    with open("metrics/languages.svg", "w", encoding="utf-8", newline="\n") as file:
        file.write(draw(ranked, projects))
    print(projects, "projects:", ", ".join(f"{n} {s:.1%}" for n, s in ranked))
