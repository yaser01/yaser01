"""Fill the MKV Muxing Batch GUI card with live numbers from the GitHub API.

Usage: python card/render.py OUTPUT_DIR
"""
import json
import os
import sys
import urllib.request
from pathlib import Path
from string import Template

API = "https://api.github.com/repos/yaser01/mkv-muxing-batch-gui"
HERE = Path(__file__).parent
# Advance width of each glyph drawn in the <defs> of the templates.
WIDTHS = {
    "0": 31.02, "1": 19.83, "2": 28.95, "3": 29.69, "4": 31.11,
    "5": 28.62, "6": 29.87, "7": 26.75, "8": 29.94, "9": 29.87, ",": 15.36,
}


def get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def count_downloads():
    total, page = 0, 1
    while releases := get(f"{API}/releases?per_page=100&page={page}"):
        total += sum(a["download_count"] for r in releases for a in r["assets"])
        page += 1
    return total


def draw(text):
    x, glyphs = 0, []
    for char in text:
        name = "c" if char == "," else char
        glyphs.append(f'<use href="#g{name}" x="{x:.1f}"/>')
        x += WIDTHS[char]
    return "".join(glyphs)


def render(downloads, stars, out):
    out.mkdir(parents=True, exist_ok=True)
    downloads, stars = f"{downloads:,}", f"{stars:,}"
    for theme in ("dark", "light"):
        svg = Template((HERE / f"{theme}.svg").read_text()).substitute(
            downloads=draw(downloads),
            stars=draw(stars),
            downloads_text=downloads,
            stars_text=stars,
        )
        (out / f"mkv-{theme}.svg").write_text(svg)


if __name__ == "__main__":
    render(count_downloads(), get(API)["stargazers_count"], Path(sys.argv[1]))
