#!/usr/bin/env python3
"""Build the drawings that only change by hand, in dark and light versions.

Usage: python3 scripts/build_assets.py   (needs fonttools)
"""
import base64
import math

from draw import HERE, WIDTH, flow, icon, svg, text, width, write

OUT = HERE.parent / "assets"

ROLES = [
    "Building cloud-native infrastructure",
    "Writing backends in Rust",
    "Deploying zero-trust security",
    "Automating CI/CD pipelines",
    "Shipping web and mobile products",
]
ORBITS = [
    (92, 30, 16, ["rust", "docker", "terraform"]),
    (152, 52, 26, ["argo", "prometheus", "aws", "postgresql"]),
    (214, 76, 38, ["githubactions", "googlecloud", "typescript", "grafana", "azure", "cloudflare"]),
]
STACK = {
    "cloud": [("aws", "AWS"), ("azure", "Azure"), ("googlecloud", "Google Cloud"), ("cloudflare", "Cloudflare"),
              ("vercel", "Vercel"), ("netlify", "Netlify"), ("linux", "Linux"), ("debian", "Debian"),
              ("ubuntu", "Ubuntu"), ("redhat", "Red Hat"), ("archlinux", "Arch"), ("nginx", "NGINX")],
    "devops": [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("terraform", "Terraform"), ("ansible", "Ansible"),
               ("argo", "Argo CD"), ("helm", "Helm"), ("rancher", "Rancher"), ("githubactions", "Actions"),
               ("gitlab", "GitLab"), ("jenkins", "Jenkins"), ("prometheus", "Prometheus"), ("grafana", "Grafana"),
               ("opentelemetry", "OpenTelemetry"), ("git", "Git"), ("github", "GitHub"), ("gnubash", "Bash")],
    "languages": [("rust", "Rust"), ("go", "Go"), ("python", "Python"), ("typescript", "TypeScript"),
                  ("javascript", "JavaScript"), ("c", "C"), ("cplusplus", "C++"), ("openjdk", "Java"),
                  ("csharp", "C#"), ("php", "PHP"), ("kotlin", "Kotlin"), ("powershell", "PowerShell")],
    "backend": [("rust", "Axum"), ("rust", "Tokio"), ("nodedotjs", "Node.js"), ("nestjs", "NestJS"),
                ("express", "Express"), ("fastapi", "FastAPI"), ("django", "Django"), ("flask", "Flask"),
                ("spring", "Spring"), ("dotnet", ".NET"), ("laravel", "Laravel"), ("graphql", "GraphQL")],
    "frontend": [("react", "React"), ("nextdotjs", "Next.js"), ("vuedotjs", "Vue"), ("nuxt", "Nuxt"),
                 ("angular", "Angular"), ("svelte", "Svelte"), ("astro", "Astro"), ("tailwindcss", "Tailwind"),
                 ("bootstrap", "Bootstrap"), ("mui", "Material UI"), ("vite", "Vite"), ("figma", "Figma")],
    "data": [("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("mariadb", "MariaDB"), ("mongodb", "MongoDB"),
             ("redis", "Redis"), ("sqlite", "SQLite"), ("rabbitmq", "RabbitMQ"), ("apachekafka", "Kafka"),
             ("elasticsearch", "Elasticsearch"), ("rust", "sqlx")],
    "tools": [("vscode", "VS Code"), ("vim", "Vim"), ("postman", "Postman"), ("arduino", "Arduino"),
              ("androidstudio", "Android Studio"), ("intellijidea", "IntelliJ IDEA")],
    "security": [("kalilinux", "Kali Linux"), ("metasploit", "Metasploit"), ("burpsuite", "Burp Suite"),
                 ("wireshark", "Wireshark"), ("radar", "Nmap"), ("hashcat", "Hashcat"), ("openvpn", "OpenVPN"),
                 ("wireguard", "WireGuard"), ("gnuprivacyguard", "GPG"), ("trivy", "Trivy"), ("keycloak", "Keycloak"),
                 ("sign", "Cosign")],
    "standards": [("owasp", "OWASP"), ("target", "MITRE ATT&CK"), ("shield", "NIST"), ("shield", "ISO 27001")],
}
CERTIFICATIONS = [
    ("aws", "AWS", "Cloud Architect"), ("kubernetes", "Kubernetes", "CKA"), ("terraform", "Terraform", "Associate"),
    ("docker", "Docker", "DCA"), ("target", "OSCP", "Offensive Security"), ("shield", "CEH", "Ethical Hacker"),
]
PROFILE = [
    ("profile", None), ("  name", "Yovan R. Enovore"), ("  role", "DevOps Architect / Platform Engineer"),
    ("  company", "Encorp LLC"), ("  location", "Sucre, Bolivia"),
    ("  experience", "4+ years in production environments"), ("  status", "available"),
    ("current_focus", None), ("  cloud", "architecture on AWS, Azure and GCP"),
    ("  backend", "Rust with Axum, Tokio and sqlx"), ("  platform", "self-managed Kubernetes with GitOps"),
    ("  security", "zero trust and supply-chain scanning"),
    ("  data", "electronic invoicing and data APIs for Bolivia"),
    ("languages", "Rust, Go, Python, TypeScript, JavaScript, Java, C#, C, C++, PHP"),
    ("databases", "PostgreSQL, MySQL, MariaDB, MongoDB, Redis, SQLite"),
]


def hero(c):
    # Typed lines: each one is uncovered by a clip that grows, holds and closes.
    total, slot = 4 * len(ROLES), 1 / len(ROLES)
    clips, lines = [], []
    for i, role in enumerate(ROLES):
        w, start = width(role, 21, "mono") + 6, i * slot
        times = [0, start, start + slot * .3, start + slot * .85, start + slot * .97, 1]
        values = [0, 0, w, w, 0, 0]
        if i == 0:
            times, values = times[1:], values[1:]
        spec = (f'dur="{total}s" repeatCount="indefinite" keyTimes="{";".join(f"{t:.4f}" for t in times)}"')
        clips.append(f'<clipPath id="r{i}"><rect x="0" y="268" height="36" width="{w if i == 0 else 0}">'
                     f'<animate attributeName="width" {spec} values="{";".join(f"{v:.0f}" for v in values)}"/></rect></clipPath>')
        lines.append(f'<g clip-path="url(#r{i})">{text(2, 292, role, 21, c["accent"], "mono")}</g>')

    cx, cy, orbits = 758, 192, []
    for n, (rx, ry, seconds, logos) in enumerate(ORBITS):
        ring = f"M{-rx} 0A{rx} {ry} 0 1 1 {rx} 0A{rx} {ry} 0 1 1 {-rx} 0"
        orbits.append(f'<path d="{ring}" fill="none" stroke="{c["faint"]}" stroke-width="1.5"/>'
                      f'<path d="{ring}" fill="none" stroke="{c["accent"]}" stroke-width="1.8" stroke-linecap="round" '
                      f'stroke-dasharray="{rx * .5:.0f} 3000" opacity=".8"><animate attributeName="stroke-dashoffset" '
                      f'from="0" to="{-2 * math.pi * math.sqrt((rx * rx + ry * ry) / 2):.0f}" dur="{seconds * .6:.0f}s" repeatCount="indefinite"/></path>')
        for i, logo in enumerate(logos):
            begin = -seconds * i / len(logos)
            orbits.append(
                f'<g><animateMotion dur="{seconds}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{ring}"/>'
                f'<g transform="rotate(16)"><g><animateTransform attributeName="transform" type="scale" dur="{seconds}s" '
                f'begin="{begin:.2f}s" repeatCount="indefinite" values="1;.68;1;1.22;1" calcMode="spline" '
                f'keyTimes="0;.25;.5;.75;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/>'
                f'{icon(logo, 0, 0, 25 + n * 2, c)}</g></g></g>')
    stars = "".join(
        f'<circle cx="{530 + (i * 97) % 465}" cy="{12 + (i * 61) % 350}" r="{1 + i % 3 * .5}" fill="{c["muted"]}" '
        f'class="s" style="animation-delay:-{i * .7 % 5:.1f}s"/>' for i in range(34))

    facts = [("ROLE", "Infrastructure"), ("FOCUS", "Cloud & security"), ("REGION", "LATAM"), ("STATUS", "Available")]
    row = "".join(text(i * 250, 398, k, 12.5, c["muted"], "mono", spacing=1.5) + text(i * 250, 426, v, 22, c["text"], "bold")
                  for i, (k, v) in enumerate(facts))
    body = f"""<defs>
<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="-500" y1="0" x2="0" y2="120">
<stop offset="0" stop-color="{c['text']}"/><stop offset=".45" stop-color="{c['text']}"/><stop offset=".5" stop-color="{c['accent']}"/>
<stop offset=".55" stop-color="{c['text']}"/><stop offset="1" stop-color="{c['text']}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-100 0;1100 0;1100 0" keyTimes="0;.5;1" dur="7s" repeatCount="indefinite"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{c['accent']}" stop-opacity=".13"/><stop offset="1" stop-color="{c['accent']}" stop-opacity="0"/></radialGradient>
{"".join(clips)}</defs>
{stars}
<circle cx="{cx}" cy="{cy}" r="172" fill="url(#glow)" class="g"/>
<g transform="translate({cx} {cy}) rotate(-16)">{"".join(orbits)}</g>
<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="40s" repeatCount="indefinite"/>{icon("kubernetes", 0, 0, 54, c)}</g></g>
<circle cx="8" cy="34" r="5" fill="{c['accent']}"/><circle cx="8" cy="34" r="5" fill="none" stroke="{c['accent']}">
<animate attributeName="r" values="5;14" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>
{text(26, 39, "Available for new projects", 16, c['muted'])}
{text(-3, 122, "Yovan R.", 78, "url(#shine)", "display", spacing=-2)}
{text(-3, 196, "Enovore", 78, "url(#shine)", "display", spacing=-2)}
{text(0, 242, "DevOps Architect & Platform Engineer", 23, c['text'], "bold")}
{"".join(lines)}
{row}"""
    style = ("@keyframes s{50%{opacity:.12}}.s{animation:s 5s ease-in-out infinite}"
             f"@keyframes g{{50%{{transform:scale(1.12)}}}}.g{{transform-origin:{cx}px {cy}px;animation:g 6s ease-in-out infinite}}")
    return svg(440, "Yovan R. Enovore, DevOps Architect & Platform Engineer. Available for new projects.", body, style)


def figures(c):
    items = [("8", "systems in production"), ("4+", "years in production"), ("6", "cloud and security", "certifications"),
             ("<24h", "response time")]
    body = "".join(
        f'<g class="u" style="animation-delay:{i * .15:.2f}s">{text(i * 250, 66, item[0], 62, c["accent"], "display", spacing=-1.5)}'
        + "".join(text(i * 250, 96 + j * 21, line, 16.5, c["muted"]) for j, line in enumerate(item[1:])) + "</g>"
        for i, item in enumerate(items))
    return svg(124, "8 systems in production, 4+ years, 6 certifications, replies in under 24 hours", body,
               "@keyframes u{from{transform:translateY(16px);opacity:.2}}.u{animation:u .8s cubic-bezier(.16,1,.3,1) both}")


def profile(c):
    rows = []
    for i, (key, value) in enumerate(PROFILE):
        y, indent = 26 + i * 29, len(key) - len(key.lstrip())
        x = 52 + indent * 11
        name = key.strip()
        line = text(30, y, str(i + 1), 14, c["muted"], "mono", "end", extra='opacity=".6"')
        line += text(x, y, name + ":", 17.5, c["accent"], "mono")
        if value:
            line += text(x + width(name + ": ", 17.5, "mono"), y, value, 17.5, c["text"], "mono")
        rows.append(f'<g class="l" style="animation-delay:{i * .12:.2f}s">{line}</g>')
    end = 26 + (len(PROFILE) - 1) * 29
    rows.append(f'<path class="k" d="M52 {end + 12}h11v20h-11z" fill="{c["accent"]}"/>')
    label = "Profile: " + "; ".join(f"{k.strip()}: {v}" for k, v in PROFILE if v)
    return svg(end + 40, label, "".join(rows),
               "@keyframes l{from{opacity:0;transform:translateX(-14px)}}.l{animation:l .5s ease-out both}"
               "@keyframes k{50%{opacity:0}}.k{animation:k 1.1s steps(1) infinite}")


def strip(items, columns=8):
    def build(c):
        cell, body = WIDTH / columns, []
        for i, (logo, name) in enumerate(items):
            row, col = divmod(i, columns)
            in_row = min(columns, len(items) - row * columns)
            x = (WIDTH - in_row * cell) / 2 + (col + .5) * cell
            y = 40 + row * 108
            body.append(f'<g class="b" style="animation-delay:{(col * .22 + row * .4) - 6:.2f}s">{icon(logo, x, y, 46, c)}</g>'
                        + text(x, y + 50, name, 15.5, c["muted"], anchor="middle"))
        rows = math.ceil(len(items) / columns)
        return svg(rows * 108, ", ".join(name for _, name in items), "".join(body),
                   "@keyframes b{50%{transform:translateY(-7px)}}.b{animation:b 4.4s ease-in-out infinite}")
    return build


def certifications(c):
    body = []
    for i, (logo, name, detail) in enumerate(CERTIFICATIONS):
        x, y = 83.3 + i * 166.7, 62
        body.append(
            f'<circle cx="{x:.1f}" cy="{y}" r="47" fill="none" stroke="{c["faint"]}" stroke-width="2"/>'
            f'<circle cx="{x:.1f}" cy="{y}" r="47" fill="none" stroke="{c["accent"]}" stroke-width="2.5" stroke-linecap="round" '
            f'stroke-dasharray="74 222"><animateTransform attributeName="transform" type="rotate" from="{i * 60} {x:.1f} {y}" '
            f'to="{i * 60 + 360} {x:.1f} {y}" dur="9s" repeatCount="indefinite"/></circle>'
            + icon(logo, x, y, 44, c) + text(x, 141, name, 19, c["text"], "bold", "middle")
            + text(x, 164, detail, 15, c["muted"], anchor="middle"))
    return svg(176, "Certifications: " + ", ".join(f"{n} {d}" for _, n, d in CERTIFICATIONS), "".join(body))


def pipeline(c):
    stages = [("git", "Commit", "reviewed in Git"), ("githubactions", "Build", "compile and test"),
              ("trivy", "Scan", "images and deps"), ("argo", "GitOps", "Argo CD sync"),
              ("kubernetes", "Production", "high availability"), ("opentelemetry", "Observe", "metrics, logs, traces")]
    seconds, body = 9, []
    line = "M83 58H917"
    for i in range(5):
        a = 83.3 + i * 166.7
        body.append(f'<path d="M{a + 42:.0f} 58H{a + 125:.0f}" stroke="{c["faint"]}" stroke-width="2.5" stroke-linecap="round"/>'
                    f'<path class="d" d="M{a + 42:.0f} 58H{a + 125:.0f}" stroke="{c["accent"]}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="3 14"/>')
    for i, (logo, name, note) in enumerate(stages):
        x = 83.3 + i * 166.7
        body.append(
            f'<circle cx="{x:.1f}" cy="58" r="26" fill="none" stroke="{c["accent"]}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="24;44" dur="1.5s" begin="{i * 1.5}s;p{i}.end+7.5s" id="p{i}"/>'
            f'<animate attributeName="opacity" values=".9;0" dur="1.5s" begin="{i * 1.5}s;p{i}.end+7.5s"/></circle>'
            + icon(logo, x, 58, 46, c) + text(x, 126, name, 20, c["text"], "bold", "middle")
            + text(x, 149, note, 15, c["muted"], anchor="middle"))
    return svg(160, "Delivery pipeline: " + ", ".join(f"{n} ({d})" for _, n, d in stages), "".join(body),
               "@keyframes d{to{stroke-dashoffset:-34}}.d{animation:d 1.2s linear infinite}")


def diagram(nodes, links, height, label):
    """Logos joined by curved lines, with traffic moving along them."""
    def build(c):
        body, front = [], []
        for n, link in enumerate(links):
            a, b, note = (*link, None)[:3]
            (x1, y1), (x2, y2) = nodes[a][:2], nodes[b][:2]
            dx, dy = x2 - x1, y2 - y1
            if abs(dx) >= abs(dy) * .8:
                s = 1 if dx > 0 else -1
                x1, x2 = x1 + 40 * s, x2 - 40 * s
                mid = (x1 + x2) / 2
                path = f"M{x1:.0f} {y1}C{mid:.0f} {y1} {mid:.0f} {y2} {x2:.0f} {y2}"
            else:
                s = 1 if dy > 0 else -1
                y1, y2 = y1 + (66 if s > 0 else -36), y2 - (36 if s > 0 else -66)
                mid = (y1 + y2) / 2
                path = f"M{x1} {y1:.0f}C{x1} {mid:.0f} {x2} {mid:.0f} {x2} {y2:.0f}"
            body.append(f'<path d="{path}" fill="none" stroke="{c["faint"]}" stroke-width="2.2" stroke-linecap="round"/>'
                        + flow(path, c["accent"], 2.6 + n % 3 * .5, n * .37, 3.6, 2))
            if note:
                slope = 34 if abs(dy) > 40 else 0
                front.append(text((x1 + x2) / 2 + slope, (y1 + y2) / 2 - (0 if slope else 9), note, 14, c["accent"], "mono",
                                  "middle" if abs(dx) >= abs(dy) * .8 else "start"))
        for x, y, logo, name, *size in nodes.values():
            big = size[0] if size else 44
            front.append(icon(logo, x, y, big, c) + text(x, y + big / 2 + 24, name, 16, c["text"], "bold", "middle"))
        return svg(height, label, "".join(body + front))
    return build


PLATFORM = diagram({
    "git": (70, 50, "git", "Git"), "ci": (240, 50, "githubactions", "Build and test"), "trivy": (410, 50, "trivy", "Scan"),
    "sign": (580, 50, "sign", "Sign"), "registry": (750, 50, "harbor", "Registry"), "argo": (240, 200, "argo", "Argo CD"),
    "users": (70, 350, "users", "Users"), "edge": (240, 350, "cloudflare", "DNS, WAF, TLS"),
    "ingress": (410, 350, "nginx", "Ingress"), "cluster": (580, 200, "kubernetes", "Cluster", 60),
    "api": (580, 350, "nodes", "Services"), "queue": (840, 215, "apachekafka", "Kafka or RabbitMQ"),
    "db": (840, 330, "postgresql", "PostgreSQL"), "cache": (840, 445, "redis", "Redis"),
    "otel": (580, 505, "opentelemetry", "OpenTelemetry"), "prom": (410, 505, "prometheus", "Prometheus and Loki"),
    "grafana": (200, 505, "grafana", "Grafana and alerts"),
}, [("git", "ci"), ("ci", "trivy"), ("trivy", "sign"), ("sign", "registry"), ("git", "argo"), ("argo", "cluster", "sync"),
    ("registry", "cluster", "pull"), ("users", "edge"), ("edge", "ingress"), ("ingress", "api", "mTLS"), ("cluster", "api"),
    ("api", "queue"), ("api", "db"), ("api", "cache"), ("api", "otel"), ("otel", "prom"), ("prom", "grafana")], 580,
    "Reference platform. Git feeds build, scan, sign and registry; Argo CD syncs the Kubernetes cluster; users enter "
    "through Cloudflare and the ingress; services use Kafka or RabbitMQ, PostgreSQL and Redis; OpenTelemetry feeds "
    "Prometheus, Loki and Grafana.")

RUST = diagram({
    "clients": (90, 170, "users", "Web and mobile"), "id": (290, 55, "keycloak", "Keycloak"),
    "github": (290, 285, "github", "GitHub webhooks"), "api": (500, 160, "rust", "Axum + Tokio", 96),
    "db": (760, 55, "mariadb", "MariaDB via sqlx"), "live": (800, 170, "socketdotio", "Live changes"),
    "files": (760, 285, "file", "Excel and PDF"),
}, [("clients", "api"), ("id", "api"), ("github", "api"), ("api", "db"), ("api", "live"), ("api", "files")], 345,
    "WORKER API in Rust: web and mobile clients, Keycloak and GitHub webhooks reach an Axum and Tokio service, which "
    "uses MariaDB through sqlx, sends live changes over Socket.IO and exports Excel and PDF.")


def draw_line(path, length, seconds=4, extra=""):
    return (f'<path d="{path}" stroke-dasharray="{length}" {extra}><animate attributeName="stroke-dashoffset" '
            f'values="{length};0;0;{length}" keyTimes="0;.4;.9;1" dur="{seconds}s" repeatCount="indefinite"/></path>')


def marks(c):
    """One small animated drawing per project, on a 100 by 100 canvas."""
    a, t = c["accent"], c["text"]
    move = '<animate attributeName="{}" values="{}" dur="{}s" repeatCount="indefinite"/>'.format
    turn = '<animateTransform attributeName="transform" type="{}" values="{}" dur="{}s" repeatCount="indefinite"/>'.format
    return {
        "worker": "".join(f'<circle cx="22" cy="{y}" r="10"/><path d="M44 {y}h{w}"/>'
                          + draw_line(f"M17 {y}l4 4 7-8", 18, 4 + i, f'stroke="{a}"')
                          for i, (y, w) in enumerate(((22, 42), (50, 30), (78, 38)))),
        "axioma": '<path d="M24 90V12h34l18 18v60l-9-6-9 6-8-6-9 6-8-6Z"/><path d="M58 12v18h18M36 32h12"/>'
                  + draw_line("M35 62c5-18 11-22 13-18s-6 17-1 17 6-12 10-11 0 9 9 7", 90, 4, f'stroke="{a}"'),
        "cotizabo": '<path d="M12 12v76h78"/>' + draw_line("M22 72 36 54l12 10 16-28 10 9 14-25", 118, 5, f'stroke="{a}"')
                    + f'<circle cx="88" cy="20" r="5" fill="{a}" stroke="none">{move("r", "4;7;4", 1.8)}</circle>',
        "viscarra": f'<path d="M8 50c22-34 62-34 84 0-22 34-62 34-84 0Z"/><g>{turn("translate", "-9 0;9 0;9 0;-9 0;-9 0", 6)}'
                    f'<circle cx="50" cy="50" r="15" stroke="{a}"/><circle cx="50" cy="50" r="5" fill="{a}" stroke="none"/></g>',
        "teamlife": '<path d="M50 50 20 22M50 50l32-24M50 50 24 82M50 50l28 30"/>'
                    + "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{c["page"]}" stroke="{a}">{turn("translate", "0 0;0 -3;0 0", 2.4 + i * .4)}</circle>'
                              for i, (x, y) in enumerate(((20, 22), (82, 26), (24, 82), (78, 80))))
                    + f'<circle cx="50" cy="50" r="13" fill="{c["page"]}"/>',
        "tecmedical": '<path d="M50 88C16 62 8 46 14 30c7-17 28-17 36 0 8-17 29-17 36 0 6 16-2 32-36 58Z"/>'
                      + draw_line("M10 54h24l7-16 11 32 8-22 5 6h25", 140, 3, f'stroke="{a}"'),
        "altura": f'<circle cx="66" cy="28" r="10" stroke="{a}">{turn("translate", "0 14;0 0;0 0;0 14", 7)}</circle>'
                  f'<path d="M6 84 38 34l16 24 10-13 30 39Z" fill="{c["page"]}"/><path d="m28 50 9 7 10-9"/>',
        "vaxen": f'<circle cx="28" cy="54" r="19"/><circle cx="72" cy="54" r="19"/><path d="M47 51q3-5 6 0M9 50 4 40M91 50l5-10"/>'
                 f'<g stroke="{a}"><path d="m20 60 12-14M64 60l12-14">{move("opacity", "0;1;0;0", 3.5)}</path></g>',
    }, t


def mark(name):
    def build(c):
        drawings, ink = marks(c)
        return svg(100, "", f'<g fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">{drawings[name]}</g>', width=100)
    return build


def stickers(c):
    names, x, body = ["Holopin level 0", "Hacktoberfest participant with Appwrite", "Hacktoberfest 10 participant with illa", "DigitalOcean"], 0, []
    for i, (w, h) in enumerate(((245, 244), (218, 216), (182, 178), (200, 200)), 1):
        data = base64.b64encode((HERE / "stickers" / f"stick{i}.png").read_bytes()).decode()
        body.append(f'<g class="f" style="animation-delay:-{i * 1.3:.1f}s"><image x="{x}" y="{(260 - h) / 2:.0f}" width="{w}" height="{h}" href="data:image/png;base64,{data}"/></g>')
        x += w + 50
    return svg(276, "Holopin badges: " + ", ".join(names), "".join(body),
               "@keyframes f{50%{transform:translateY(10px)}}.f{animation:f 5s ease-in-out infinite}")


def footer(c):
    def wave(y, height, seconds, opacity, color):
        d = f"M-1000 {y}" + "".join(f"q125 {-height} 250 0t250 0" for _ in range(6)) + "V240H-1000Z"
        return (f'<path d="{d}" fill="{color}" opacity="{opacity}"><animateTransform attributeName="transform" type="translate" '
                f'from="0 0" to="500 0" dur="{seconds}s" repeatCount="indefinite"/></path>')
    lines = ["Infrastructure is code.", "Code is architecture.", "Architecture is control."]
    body = "".join(f'<g class="q" style="animation-delay:{i * .5}s">{text(500, 44 + i * 42, line, 32, c["accent"] if i == 2 else c["text"], "display", "middle", -.6)}</g>'
                   for i, line in enumerate(lines))
    body += wave(196, 34, 13, .25, c["deep"]) + wave(208, 26, 9, .45, c["deep"]) + wave(220, 18, 6, .9, c["deep"])
    return svg(240, " ".join(lines), body, "@keyframes q{from{opacity:0;transform:translateY(14px)}}.q{animation:q .9s cubic-bezier(.16,1,.3,1) both}")


def main():
    for name, build in {"hero": hero, "figures": figures, "profile": profile, "pipeline": pipeline, "platform": PLATFORM,
                        "rust": RUST, "certifications": certifications, "stickers": stickers, "footer": footer}.items():
        write(OUT, name, build)
    for name, items in STACK.items():
        write(OUT, f"stack-{name}", strip(items, 6 if len(items) in (6, 12) else 5 if len(items) == 10 else 8))
    for name in ("worker", "axioma", "cotizabo", "viscarra", "teamlife", "tecmedical", "altura", "vaxen"):
        write(OUT, f"mark-{name}", mark(name))


if __name__ == "__main__":
    main()
