"""Shared drawing helpers: themes, text as outlines, logos and the SVG shell.

Everything is drawn on a transparent background so it blends with the page.
"""
import json
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ICONS = json.loads((HERE / "icons.json").read_text())
WIDTH = 1000

THEMES = {
    "dark": dict(page="#0D1117", text="#F0F6F2", muted="#93A69C", faint="#25332C",
                 accent="#3CFF8F", deep="#12A05A", warm="#FF9E64"),
    "light": dict(page="#FFFFFF", text="#0B1510", muted="#51635A", faint="#D3E0D9",
                  accent="#0B8A49", deep="#3DBB78", warm="#B4541A"),
}


@lru_cache
def font(style):
    face = TTFont(HERE / "fonts" / f"{style}.ttf")
    pairs = {}
    if "GPOS" in face:
        for lookup in face["GPOS"].table.LookupList.Lookup:
            for table in lookup.SubTable:
                table = getattr(table, "ExtSubTable", table)
                if table.LookupType == 2:
                    pairs.setdefault("tables", []).append(table)
    return face, face.getGlyphSet(), face.getBestCmap(), face["head"].unitsPerEm, pairs.get("tables", [])


@lru_cache(maxsize=None)
def kern(style, left, right):
    for table in font(style)[4]:
        if left not in table.Coverage.glyphs:
            continue
        if table.Format == 1:
            for record in table.PairSet[table.Coverage.glyphs.index(left)].PairValueRecord:
                if record.SecondGlyph == right:
                    return getattr(record.Value1, "XAdvance", 0) or 0
        else:
            first = table.ClassDef1.classDefs.get(left, 0)
            second = table.ClassDef2.classDefs.get(right, 0)
            value = table.Class1Record[first].Class2Record[second].Value1
            if value and getattr(value, "XAdvance", 0):
                return value.XAdvance
    return 0


def layout(string, size, style, spacing=0):
    face, glyphs, cmap, units, _ = font(style)
    scale, x, placed, previous = size / units, 0.0, [], None
    for char in string:
        name = cmap[ord(char)]
        if previous:
            x += kern(style, previous, name) * scale + spacing
        placed.append((name, x))
        x += glyphs[name].width * scale
        previous = name
    return placed, x, scale


def width(string, size, style="text", spacing=0):
    return layout(string, size, style, spacing)[1]


def text(x, y, string, size, fill, style="text", anchor="start", spacing=0, extra=""):
    """Draw a string as one outlined path, so it looks the same everywhere."""
    placed, total, scale = layout(string, size, style, spacing)
    x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
    glyphs = font(style)[1]
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for name, offset in placed:
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x + offset, y)))
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def readable(color, theme, target=3.6):
    """Shift a brand color toward the text color until it stands out on the page."""
    page, ink = luminance(theme["page"]), theme["text"]
    channels = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    if max(channels) - min(channels) < 28:
        return ink  # black and gray logos take the text color
    for step in range(21):
        mix = "#" + "".join(
            f"{round(int(color[i:i + 2], 16) * (1 - step / 20) + int(ink[i:i + 2], 16) * step / 20):02X}"
            for i in (1, 3, 5))
        low, high = sorted((luminance(mix), page))
        if (high + 0.05) / (low + 0.05) >= target:
            return mix
    return ink


def icon(name, cx, cy, size, theme, color=None):
    """Draw a logo centered on a point, with no tile behind it."""
    if name in GLYPHS:
        scale = size / 24
        return (f'<g transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({scale:.3f})" fill="none" '
                f'stroke="{color or theme["accent"]}" stroke-width="1.7" stroke-linecap="round" '
                f'stroke-linejoin="round">{GLYPHS[name]}</g>')
    logo = ICONS[name]
    left, top, box = logo["view"]
    scale = size / box
    return (f'<path transform="translate({cx - size / 2 - left * scale:.1f} {cy - size / 2 - top * scale:.1f}) scale({scale:.4f})" '
            f'fill="{color or readable(logo["color"], theme)}" d="{logo["path"]}"/>')


# Line icons for things that have no logo.
GLYPHS = {
    "shield": '<path d="M12 2.5 20 5.5V12c0 5-3.6 8.2-8 9.5C7.6 20.2 4 17 4 12V5.5Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "radar": '<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5"/><path d="M12 12 18.7 5.3"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.5"/><path d="M12 1.5v5M12 17.5v5M1.5 12h5M17.5 12h5"/>',
    "sign": '<path d="M3 17c3-8 5-11 6.5-10S7 16 8.5 16.5 12 11 13 11.5s-.5 4 1 4 2.5-2 6.5-2"/><path d="M3 21h18"/>',
    "wireshark": '<path d="M2 19.5c2.5 0 2.5 1.5 5 1.5s2.5-1.5 5-1.5 2.5 1.5 5 1.5 2.5-1.5 5-1.5"/><path d="M4.5 16C6 8.5 11 3.5 19 3c-3 4-3.5 9-1.5 13.5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-4 3-6.5 6.5-6.5s6.5 2.5 6.5 6.5"/><path d="M15.5 5a3.3 3.3 0 0 1 0 6.2M18 14.2c2.2 1 3.5 3 3.5 5.8"/>',
    "file": '<path d="M6 2.5h8l5 5v14H6Z"/><path d="M14 2.5v5h5M9.5 13h6M9.5 17h6"/>',
    "nodes": '<circle cx="12" cy="4.5" r="2.5"/><circle cx="4.5" cy="18.5" r="2.5"/><circle cx="19.5" cy="18.5" r="2.5"/><path d="M10.8 6.7 5.7 16.3M13.2 6.7l5.1 9.6M7 18.5h10"/>',
}


def flow(path, color, seconds, begin=0.0, radius=4, count=1):
    """Dots that travel along a path."""
    return "".join(
        f'<circle r="{radius}" fill="{color}" opacity="0">'
        f'<animateMotion dur="{seconds}s" begin="{begin + i * seconds / count:.2f}s" repeatCount="indefinite" path="{path}"/>'
        f'<animate attributeName="opacity" dur="{seconds}s" begin="{begin + i * seconds / count:.2f}s" '
        'repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.12;.88;1"/></circle>'
        for i in range(count))


def svg(height, label, body, style="", width=WIDTH):
    label = label.replace("&", "&amp;").replace('"', "&quot;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
            f"<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
            f"{body}</svg>\n")


def write(folder, name, build):
    """Write the dark and light versions of a drawing."""
    folder.mkdir(parents=True, exist_ok=True)
    for theme, colors in THEMES.items():
        (folder / f"{name}-{theme}.svg").write_text(build(colors), encoding="utf-8")
