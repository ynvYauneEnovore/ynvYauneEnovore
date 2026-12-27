#!/usr/bin/env python3
"""Draw the activity charts from live GitHub data.

Usage: GITHUB_TOKEN=... python3 scripts/build_activity.py USER OUT_DIR
Set PROFILE_DATA to a JSON file to draw from saved data instead.
"""
import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import github_data
from draw import WIDTH, icon, svg, text, write

RISE = "@keyframes u{from{transform:translateY(16px);opacity:.2}}.u{animation:u .8s cubic-bezier(.16,1,.3,1) both}"
GROW = "@keyframes w{from{transform:scaleX(0)}}.w{animation:w 1.1s cubic-bezier(.16,1,.3,1) both;transform-box:fill-box}"


def day(iso, year=False):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def numbers(data):
    items = [
        (f"{data['total']:,}", "contributions", f"since {day(data['since'], True)}"),
        (f"{data['current']}", "day streak", f"longest: {data['longest']} days"),
        (f"{data['repos']}", "public repositories", f"{data['stars']} stars"),
        (f"{data['followers']}", "followers", ""),
    ]
    if data["views"]:
        items[3] = (f"{data['views']:,}", "profile views", f"{data['followers']} followers")
    columns = (0, 330, 545, 780)

    def build(c):
        body = "".join(
            f'<g class="u" style="animation-delay:{i * .15:.2f}s">{text(x, 58, value, 54, c["accent"], "display", spacing=-1.5)}'
            f'{text(x, 89, label, 17.5, c["text"], "bold")}{text(x, 112, note, 15, c["muted"])}</g>'
            for i, (x, (value, label, note)) in enumerate(zip(columns, items)))
        return svg(124, "; ".join(f"{v} {l}, {n}".rstrip(", ") for v, l, n in items), body, RISE)
    return build


def year(data):
    days = data["year"]
    end = date.fromisoformat(data["today"])
    weeks = [sum(days[i:i + 7]) for i in range(len(days) % 7, len(days), 7)]
    starts = [end - timedelta(days=7 * (len(weeks) - i) - 1) for i in range(len(weeks))]
    top, base, left, right = 64, 262, 6, WIDTH - 6
    peak = max(max(weeks), 1)

    def build(c):
        points = [(left + i * (right - left) / (len(weeks) - 1), base - w / peak * (base - top)) for i, w in enumerate(weeks)]
        line = f"M{points[0][0]:.1f} {points[0][1]:.1f}" + "".join(
            f"C{(a[0] + b[0]) / 2:.1f} {a[1]:.1f} {(a[0] + b[0]) / 2:.1f} {b[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
            for a, b in zip(points, points[1:]))
        best = weeks.index(max(weeks))
        px, py = points[best]
        anchor = "start" if px < 160 else "end" if px > WIDTH - 160 else "middle"
        months = "".join(
            text(points[i][0], base + 28, f"{starts[i]:%b}", 15, c["muted"], anchor="middle")
            for i in range(2, len(weeks) - 1) if starts[i].month != starts[i - 1].month)
        body = f"""<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c['accent']}" stop-opacity=".34"/>
<stop offset="1" stop-color="{c['accent']}" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect x="0" y="0" width="{WIDTH}" height="300"><animate attributeName="width" values="0;{WIDTH}" dur="2.2s" calcMode="spline" keyTimes="0;1" keySplines=".3 0 .1 1"/></rect></clipPath></defs>
{text(0, 22, f"{sum(days):,} contributions in the last year", 21, c['text'], "bold")}
<path d="M{left} {base}H{right}" stroke="{c['faint']}" stroke-width="1.5"/>
<g clip-path="url(#k)"><path d="{line}V{base}H{left}Z" fill="url(#a)"/>
<path d="{line}" fill="none" stroke="{c['accent']}" stroke-width="3" stroke-linejoin="round"/></g>
<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{c['accent']}" stroke="{c['page']}" stroke-width="2"/>
{text(px, py - 14, f"{weeks[best]:,} in the week of {day(starts[best].isoformat())}", 15, c['muted'], anchor=anchor)}{months}"""
        return svg(300, f"{sum(days):,} contributions in the last year; busiest week {weeks[best]:,}", body)
    return build


def languages(data):
    def kilobytes(n):
        return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} KB"
    groups = [
        ("By commits this year", data["by_commit"], lambda n: f"{n:,}"),
        ("By code size", data["size"], kilobytes),
        ("By repository", data["by_repo"], lambda n: f"{n:,}"),
    ]
    rows, span, gap = 6, 290, 65

    def build(c):
        body = []
        for g, (title, values, show) in enumerate(groups):
            x, top = g * (span + gap), sorted(values.items(), key=lambda kv: -kv[1])[:rows]
            body.append(text(x, 20, title, 19, c["text"], "bold"))
            for i, (name, value) in enumerate(top):
                y = 60 + i * 46
                w = max(value / top[0][1] * span, 4)
                body.append(
                    text(x, y, name, 16, c["text"]) + text(x + span, y, show(value), 16, c["muted"], anchor="end")
                    + f'<rect x="{x}" y="{y + 10}" width="{span}" height="6" rx="3" fill="{c["faint"]}"/>'
                    f'<rect class="w" style="animation-delay:{i * .08 + g * .12:.2f}s" x="{x}" y="{y + 10}" width="{w:.1f}" height="6" rx="3" fill="{c["accent"]}"/>')
        label = ". ".join(f"{t}: " + ", ".join(f"{n} {s(v)}" for n, v in sorted(d.items(), key=lambda kv: -kv[1])[:rows]) for t, d, s in groups)
        return svg(60 + rows * 46, "Languages in public repositories. " + label, "".join(body), GROW)
    return build


def hours(data):
    counts = data["hours"]
    peak, base, top = max(max(counts), 1), 190, 58
    best = counts.index(max(counts))

    def build(c):
        step, body = WIDTH / 24, []
        for h, n in enumerate(counts):
            x, height = h * step + step / 2, max(n / peak * (base - top), 5)
            body.append(f'<rect class="h" style="animation-delay:{h * .04:.2f}s" x="{x - 7:.1f}" y="{base - height:.1f}" width="14" '
                        f'height="{height:.1f}" rx="7" fill="{c["accent"] if n else c["faint"]}"/>')
            if h % 3 == 0:
                body.append(text(x, base + 28, f"{h:02}:00", 15, c["muted"], anchor="middle"))
        x = best * step + step / 2
        body.append(text(x, base - (base - top) - 12, f"{counts[best]:,}", 16, c["text"], "bold", "middle"))
        body.append(text(0, 22, "Public commits by hour, Bolivia time", 21, c["text"], "bold"))
        return svg(230, f"Public commits by hour in Bolivia; most at {best:02}:00 with {counts[best]}", "".join(body),
                   "@keyframes h{from{transform:scaleY(.04)}}.h{animation:h .9s cubic-bezier(.16,1,.3,1) both;transform-box:fill-box;transform-origin:bottom}")
    return build


def featured(data):
    repo = data["featured"]
    facts = [(f"{repo['commits']:,}", "commits"), (f"{repo['rust'] / 1000:.0f} KB", "of Rust")]
    if repo["state"] in ("success", "failure"):
        facts.append(("Passing" if repo["state"] == "success" else "Failing", "build on main"))
    facts.append((day(repo["pushed"]), "last update"))

    def build(c):
        body = icon("rust", 34, 42, 60, c)
        body += "".join(
            f'<g class="u" style="animation-delay:{i * .12:.2f}s">{text(100 + i * 228, 42, value, 34, c["text"], "display", spacing=-.8)}'
            f'{text(100 + i * 228, 68, label, 16, c["muted"])}</g>' for i, (value, label) in enumerate(facts))
        return svg(86, "WORKER API in Rust: " + ", ".join(f"{v} {l}" for v, l in facts), body, RISE)
    return build


def restyle(folder):
    """Take the frame off the generated 3D graph and round the snake's squares."""
    for path in folder.glob("contributions-*.svg"):
        path.write_text(re.sub(r'(<rect x="0" y="0" width="1280" height="850" fill=")[^"]+', r"\1none", path.read_text(), count=1))
    for path in folder.glob("github-snake*.svg"):
        path.write_text(re.sub(r'(<rect class="c[^>]*?) rx="[\d.]+" ry="[\d.]+"', r'\1 rx="6" ry="6"', path.read_text()))


def main():
    user, out = sys.argv[1], Path(sys.argv[2])
    saved = os.environ.get("PROFILE_DATA")
    data = json.loads(Path(saved).read_text()) if saved else github_data.load(user)
    for name, chart in {"numbers": numbers, "year": year, "languages": languages, "hours": hours, "featured": featured}.items():
        write(out, name, chart(data))
    restyle(out)


if __name__ == "__main__":
    main()
