"""Rewrite the 'recently worked on' block in README.md from the GitHub repos API.

Usage: python3 recent.py repos.json README.md
"""
import json, sys
from datetime import datetime, timezone

SKIP = {"ghuleom"}  # the profile repo itself
MAX = 5

repos = json.load(open(sys.argv[1]))
readme_path = sys.argv[2]
now = datetime.now(timezone.utc)


def ago(iso):
    d = now - datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = d.days
    if days < 1:
        hours = max(1, d.seconds // 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    if days < 31:
        return f"{days} day{'s' if days != 1 else ''} ago"
    months = days // 30
    if months < 12:
        return f"{months} month{'s' if months != 1 else ''} ago"
    years = days // 365
    return f"{years} year{'s' if years != 1 else ''} ago"


rows = []
for r in repos:
    if r["name"] in SKIP or r.get("private"):
        continue
    name = f"[{r['name']}]({r['html_url']})"
    if r.get("homepage"):
        name += f" · [live]({r['homepage']})"
    lang = r.get("language") or "–"
    rows.append(f"| {name} | {lang} | {ago(r['pushed_at'])} |")
    if len(rows) == MAX:
        break

block = "\n".join(["| Repository | Language | Last push |", "|---|---|---|", *rows])
start, end = "<!--START_SECTION:recent-->", "<!--END_SECTION:recent-->"
text = open(readme_path).read()
a, b = text.index(start) + len(start), text.index(end)
new = text[:a] + "\n" + block + "\n" + text[b:]
if new != text:
    open(readme_path, "w").write(new)
    print("README updated")
else:
    print("No change")
