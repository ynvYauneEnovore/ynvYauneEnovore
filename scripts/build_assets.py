#!/usr/bin/env python3
"""Build the README banners in dark and light variants.

Usage: python3 scripts/build_assets.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(bg="#06080A", panel="#0D1217", line="#1E2A24", text="#F2F7F4",
                 muted="#8FA39A", accent="#3CFF8F", grid="#101820"),
    "light": dict(bg="#F7FAF8", panel="#FFFFFF", line="#CFDDD5", text="#0B1510",
                  muted="#51635A", accent="#0B7A41", grid="#E8EFEB"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

TERMINAL = [
    ("$", "git push origin main"),
    ("✓", "build and tests passed"),
    ("✓", "trivy: image scanned"),
    ("✓", "argo cd: synced, healthy"),
    ("●", "production is live"),
]

STAGES = [
    ("Commit", "reviewed in Git"),
    ("Build", "compile and test"),
    ("Scan", "images and deps"),
    ("GitOps", "Argo CD sync"),
    ("Production", "Kubernetes, HA"),
    ("Observe", "metrics, logs, traces"),
]


def svg(width, height, label, style, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{label}">\n'
        f"<style>{style}\n@media (prefers-reduced-motion:reduce)"
        "{*{animation:none!important}.packet{display:none}}</style>\n"
        f"{body}\n</svg>\n"
    )


def hero(c):
    style = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.row{{animation:show 9s infinite both}}
.dot{{animation:pulse 2s ease-in-out infinite}}
@keyframes show{{0%{{opacity:0}}4%,94%{{opacity:1}}100%{{opacity:0}}}}
@keyframes pulse{{50%{{opacity:.3}}}}"""
    rows = "\n".join(
        f'<g class="row" style="animation-delay:{i * 0.6:.1f}s">'
        f'<text x="774" y="{146 + i * 34}" class="mono" font-size="17" fill="{c["accent"]}">{mark}</text>'
        f'<text x="800" y="{146 + i * 34}" class="mono" font-size="17" fill="{c["text"]}">{text}</text></g>'
        for i, (mark, text) in enumerate(TERMINAL)
    )
    body = f"""<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse">
<path d="M40 0H0V40" fill="none" stroke="{c['grid']}"/></pattern></defs>
<rect x=".5" y=".5" width="1199" height="359" rx="18" fill="{c['bg']}" stroke="{c['line']}"/>
<rect x="1" y="1" width="1198" height="358" rx="18" fill="url(#g)"/>
<circle class="dot" cx="66" cy="83" r="6" fill="{c['accent']}"/>
<text x="84" y="89" class="sans" font-size="18" fill="{c['muted']}">Available for new projects</text>
<text x="58" y="168" class="sans" font-size="66" font-weight="800" letter-spacing="-2" fill="{c['text']}">Yovan R. Enovore</text>
<text x="60" y="214" class="sans" font-size="26" font-weight="600" fill="{c['accent']}">DevOps Architect &amp; Platform Engineer</text>
<text x="60" y="262" class="sans" font-size="20" fill="{c['muted']}">I design, build and run cloud infrastructure and</text>
<text x="60" y="290" class="sans" font-size="20" fill="{c['muted']}">digital products, from architecture to production.</text>
<rect x="744" y="62" width="400" height="244" rx="12" fill="{c['panel']}" stroke="{c['line']}"/>
<path d="M744 104H1144" stroke="{c['line']}"/>
<g fill="{c['line']}"><circle cx="768" cy="83" r="6"/><circle cx="788" cy="83" r="6"/><circle cx="808" cy="83" r="6"/></g>
<text x="1124" y="88" text-anchor="end" class="mono" font-size="14" fill="{c['muted']}">deploy</text>
{rows}"""
    return svg(1200, 360, "Yovan R. Enovore, DevOps Architect and Platform Engineer", style, body)


def pipeline(c):
    style = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.packet{{animation:run 7s linear infinite}}
@keyframes run{{0%{{transform:translateX(0);opacity:0}}5%,95%{{opacity:1}}100%{{transform:translateX(1000px);opacity:0}}}}"""
    nodes = "\n".join(
        f'<circle cx="{100 + i * 200}" cy="56" r="22" fill="{c["panel"]}" stroke="{c["accent"]}" stroke-width="2"/>'
        f'<text x="{100 + i * 200}" y="62" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{c["accent"]}">{i + 1}</text>'
        f'<text x="{100 + i * 200}" y="112" text-anchor="middle" class="sans" font-size="20" font-weight="700" fill="{c["text"]}">{name}</text>'
        f'<text x="{100 + i * 200}" y="137" text-anchor="middle" class="sans" font-size="16" fill="{c["muted"]}">{note}</text>'
        for i, (name, note) in enumerate(STAGES)
    )
    body = f"""<rect x=".5" y=".5" width="1199" height="164" rx="18" fill="{c['bg']}" stroke="{c['line']}"/>
<path d="M100 56H1100" stroke="{c['line']}" stroke-width="3"/>
<circle class="packet" cx="100" cy="56" r="6" fill="{c['accent']}"/>
{nodes}"""
    label = "Delivery pipeline: " + ", ".join(name for name, _ in STAGES)
    return svg(1200, 165, label, style, body)


def main():
    OUT.mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        for name, build in (("hero", hero), ("pipeline", pipeline)):
            (OUT / f"{name}-{theme}.svg").write_text(build(colors), encoding="utf-8")


if __name__ == "__main__":
    main()
