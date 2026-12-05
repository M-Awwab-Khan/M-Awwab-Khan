"""Refresh the "Recent writing" list in README.md from the site's RSS feed.

The feed also carries changelog entries; only posts (links under /writing/) are listed.
"""
import re
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://m-awwab-khan.vercel.app/rss.xml"
LIMIT = 5

req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
with urllib.request.urlopen(req, timeout=30) as r:
    root = ET.fromstring(r.read())

posts = []
for item in root.iter("item"):
    link = (item.findtext("link") or "").strip()
    title = (item.findtext("title") or "").strip()
    if "/writing/" in link and title:
        posts.append(f"- [{title}]({link})")

if not posts:
    raise SystemExit("No posts in the feed; leaving the README as it is.")

lines = "\n".join(posts[:LIMIT])
with open("README.md", encoding="utf-8") as f:
    readme = f.read()
updated = re.sub(
    r"(<!-- writing:start -->\n).*?(\n<!-- writing:end -->)",
    lambda m: m.group(1) + lines + m.group(2),
    readme,
    flags=re.S,
)
with open("README.md", "w", encoding="utf-8", newline="\n") as f:
    f.write(updated)
