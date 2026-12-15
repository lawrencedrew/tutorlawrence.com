#!/usr/bin/env python3
"""Tell Bing (and other IndexNow search engines) which pages changed.

Run by the live deploy after firebase deploy:
    python3 tools/indexnow.py <old commit> <new commit>
Pages whose source changed are sent. If the layout, styles, build script or
site.json changed, every page in the sitemap is sent. Never fails the deploy.
"""
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
KEY = "9b0b27c7486d4ade6261c765ef0ab40a"
SITEWIDE = ("src/layout.html", "src/assets/", "build.py", "site.json", "src/partials/")


def page_url(src_path):
    rel = src_path[len("src/pages/"):-len(".html")]
    if rel == "index":
        return SITE["site_url"] + "/"
    if rel.endswith("/index"):
        rel = rel[: -len("/index")]
    return SITE["site_url"] + "/" + rel


def main():
    sitemap = (ROOT / "public" / "sitemap.xml").read_text(encoding="utf-8")
    live = set(re.findall(r"<loc>([^<]+)</loc>", sitemap))
    try:
        old, new = sys.argv[1], sys.argv[2]
        changed = subprocess.run(["git", "diff", "--name-only", old, new], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.split()
    except Exception as e:
        print(f"IndexNow: can't tell what changed ({e}); sending nothing")
        return
    if any(c.startswith(SITEWIDE) for c in changed):
        urls = sorted(live)
    else:
        urls = sorted({page_url(c) for c in changed if c.startswith("src/pages/") and c.endswith(".html")} & live)
    if not urls:
        print("IndexNow: no page changes to report")
        return
    body = json.dumps({
        "host": SITE["site_url"].split("//", 1)[1],
        "key": KEY,
        "keyLocation": f"{SITE['site_url']}/{KEY}.txt",
        "urlList": urls[:10000],
    }).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: sent {len(urls)} URLs, status {r.status}")
    except Exception as e:
        print(f"IndexNow: request failed ({e})")


if __name__ == "__main__":
    main()
