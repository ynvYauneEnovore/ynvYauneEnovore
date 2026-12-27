#!/usr/bin/env python3
"""Draw a chart of the programming languages in a user's public repositories.

Languages are sized by bytes of code. Markup and styles are left out.

Usage: GITHUB_TOKEN=... python3 scripts/build_languages.py USER OUT_DIR
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

from build_assets import SANS, THEMES, svg

API = "https://api.github.com"
TOP = 9
SKIP = {"HTML", "CSS", "SCSS", "Sass", "Less", "Blade", "MDX", "Dockerfile"}
COLORS = {
    "Rust": "#DEA584", "TypeScript": "#3178C6", "JavaScript": "#F1E05A",
    "Python": "#3572A5", "Go": "#00ADD8", "Vue": "#41B883", "Svelte": "#FF3E00",
    "Astro": "#FF5D01", "PHP": "#4F5D95", "C++": "#F34B7D", "C": "#555555",
    "C#": "#178600", "Shell": "#89E051",
    "Kotlin": "#A97BFF", "Java": "#B07219", "Batchfile": "#C1F12E",
}
FALLBACK = "#8B949E"


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(API + path, headers=headers), timeout=30) as response:
        return json.load(response)


def language_sizes(user):
    """Return bytes per language and the number of public, non-fork repositories."""
    sizes, repos, page = Counter(), 0, 1
    while batch := get(f"/users/{user}/repos?type=owner&per_page=100&page={page}"):
        for repo in batch:
            if repo["fork"] or repo["private"]:
                continue
            repos += 1
            for name, size in get(f"/repos/{repo['full_name']}/languages").items():
                if name not in SKIP:
                    sizes[name] += size
        page += 1
    return sizes, repos


def chart(sizes, repos, colors):
    total = sum(sizes.values())
    rows = sizes.most_common(TOP)
    if rest := total - sum(size for _, size in rows):
        rows.append(("Other", rest))

    x, bar, legend = 40.0, [], []
    for i, (name, size) in enumerate(rows):
        share, color = size / total, COLORS.get(name, FALLBACK)
        width = share * 1120
        bar.append(f'<rect x="{x:.1f}" y="84" width="{width:.1f}" height="22" fill="{color}"/>')
        x += width
        left, top = 40 + (i % 5) * 226, 146 + (i // 5) * 40
        legend.append(
            f'<circle cx="{left + 7}" cy="{top - 6}" r="7" fill="{color}"/>'
            f'<text x="{left + 24}" y="{top}" class="sans" font-size="18" font-weight="600" fill="{colors["text"]}">{name}'
            f'<tspan dx="8" font-weight="400" fill="{colors["muted"]}">{share:.1%}</tspan></text>'
        )
    body = "\n".join([
        f'<rect x=".5" y=".5" width="1199" height="219" rx="18" fill="{colors["bg"]}" stroke="{colors["line"]}"/>',
        f'<text x="40" y="52" class="sans" font-size="24" font-weight="700" fill="{colors["text"]}">Programming languages in my public code</text>',
        f'<text x="1160" y="52" text-anchor="end" class="sans" font-size="17" fill="{colors["muted"]}">{repos} repositories, by size</text>',
        '<clipPath id="r"><rect x="40" y="84" width="1120" height="22" rx="11"/></clipPath>',
        f'<g clip-path="url(#r)">{"".join(bar)}</g>', *legend,
    ])
    label = "Languages in public repositories: " + ", ".join(f"{n} {s / total:.1%}" for n, s in rows)
    return svg(1200, 220, label, f".sans{{font-family:{SANS}}}", body)


def main():
    user, out = sys.argv[1], Path(sys.argv[2])
    sizes, repos = language_sizes(user)
    if not sizes:
        sys.exit("No languages found")
    out.mkdir(parents=True, exist_ok=True)
    for theme, colors in THEMES.items():
        (out / f"languages-{theme}.svg").write_text(chart(sizes, repos, colors), encoding="utf-8")
    print(f"::notice title=Languages::{repos} repositories {json.dumps(dict(sizes.most_common()))}")


if __name__ == "__main__":
    main()
