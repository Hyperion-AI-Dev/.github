"""Generate the SVG art for the Hyperion AI org profile and the founder's personal profile.

GitHub renders README images as <img>, so every SVG here is self-contained:
no web fonts, no external URLs, icons and badges inlined as paths or data URIs.

Usage (from the repo root):
    python3 tools/profile-art/build.py profile/assets ../Vitals9367/assets
"""

from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

SRC = Path(__file__).parent / "src"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

BG = "#0a0b0b"
CARD = "#101412"
CHIP = "#141917"
LINE = "#212a25"
CHIP_LINE = "#28322d"
TEXT = "#e6edf3"
SOFT = "#c2ccc7"
MUTED = "#9aa7a1"
DIM = "#6f7d77"
ACCENT = "#86e0b0"
INK = "#08110c"

ICON_COLORS = {
    "typescript": "3178C6", "javascript": "F7DF1E", "python": "3776AB", "php": "777BB4",
    "gnubash": "4EAA25", "react": "61DAFB", "nextdotjs": "E6EDF3", "astro": "BC52EE",
    "tailwindcss": "06B6D4", "shadcnui": "E6EDF3", "vite": "646CFF", "playwright": "2EAD33",
    "nodedotjs": "5FA04E", "fastapi": "009688", "laravel": "FF2D20", "celery": "A9CC54",
    "pydantic": "E92063", "postgresql": "4169E1", "redis": "FF4438", "sqlite": "0F80CC",
    "supabase": "3FCF8E", "claude": "D97757", "anthropic": "E6EDF3", "openai": "E6EDF3",
    "modelcontextprotocol": "E6EDF3", "langchain": "E6EDF3", "langgraph": "E6EDF3",
    "livekit": "E6EDF3", "vercel": "E6EDF3", "microsoftazure": "0078D4",
    "amazonwebservices": "FF9900", "cloudflare": "F38020", "linux": "FCC624",
    "docker": "2496ED", "kubernetes": "326CE5", "helm": "E6EDF3", "traefikproxy": "24A1C1",
    "nginx": "009639", "opentofu": "FFDA18", "terraform": "844FBA", "ansible": "E6EDF3",
    "githubactions": "2088FF", "azuredevops": "0078D7", "turborepo": "EF4444",
    "keycloak": "E6EDF3", "openid": "F78C40", "sentry": "E6EDF3", "posthog": "F9BD2B",
    "prometheus": "E6522C", "grafana": "F46800", "github": "E6EDF3",
}

TOOL_ICONS = {
    "TypeScript": "typescript", "JavaScript": "javascript", "Python": "python", "PHP": "php",
    "Bash": "gnubash", "React": "react", "Next.js": "nextdotjs", "Astro": "astro",
    "Tailwind CSS": "tailwindcss", "shadcn/ui": "shadcnui", "Vite": "vite",
    "Playwright": "playwright", "Node.js": "nodedotjs", "FastAPI": "fastapi",
    "Laravel": "laravel", "Celery": "celery", "Pydantic": "pydantic",
    "PostgreSQL": "postgresql", "Redis": "redis", "SQLite": "sqlite", "Supabase": "supabase",
    "Claude": "claude", "Anthropic SDK": "anthropic", "OpenAI": "openai",
    "MCP": "modelcontextprotocol", "LangGraph": "langgraph", "LangChain": "langchain",
    "CopilotKit": "copilotkit", "LiveKit": "livekit", "Vercel AI SDK": "vercel",
    "Azure": "microsoftazure", "AWS": "amazonwebservices", "Cloudflare": "cloudflare",
    "Vercel": "vercel", "Linux": "linux", "Docker": "docker", "Docker Swarm": "docker",
    "Kubernetes": "kubernetes", "Helm": "helm", "Traefik": "traefikproxy", "Nginx": "nginx",
    "OpenTofu": "opentofu", "Terraform": "terraform", "Ansible": "ansible",
    "GitHub Actions": "githubactions", "Azure DevOps": "azuredevops", "Turborepo": "turborepo",
    "Keycloak": "keycloak", "OpenID Connect": "openid", "Sentry": "sentry",
    "PostHog": "posthog", "Prometheus": "prometheus", "Grafana": "grafana",
}

STACK = [
    ("Languages", ["TypeScript", "JavaScript", "Python", "PHP", "Bash", "SQL"]),
    ("Frontend", ["React", "Next.js", "Astro", "Tailwind CSS", "shadcn/ui", "Vite", "Playwright"]),
    ("Backend", ["Node.js", "FastAPI", "Laravel", "Celery", "Pydantic", "REST & webhooks"]),
    ("Data", ["PostgreSQL", "Redis", "SQLite", "Supabase", "ETL pipelines", "Scrapers & feeds"]),
    ("AI models & protocols", ["Claude", "Anthropic SDK", "OpenAI", "MCP", "RAG", "Evals"]),
    ("Agent frameworks", ["LangGraph", "LangChain", "CopilotKit", "LiveKit", "Vercel AI SDK"]),
    ("Cloud", ["Azure", "AWS", "Cloudflare", "Vercel", "Linux"]),
    ("Containers", ["Docker", "Docker Swarm", "Kubernetes", "Helm", "Traefik", "Nginx"]),
    ("IaC & CI/CD", ["OpenTofu", "Terraform", "Ansible", "GitHub Actions", "Azure DevOps", "Turborepo"]),
    ("Auth & observability", ["Keycloak", "OpenID Connect", "Sentry", "PostHog", "Prometheus", "Grafana"]),
]

TOOLBOX = [
    "TypeScript", "Python", "PHP", "React", "Next.js", "Astro", "FastAPI", "Laravel", "Celery",
    "PostgreSQL", "Redis", "Supabase", "Claude", "MCP", "LangGraph", "CopilotKit", "LiveKit",
    "OpenAI", "Azure", "AWS", "Cloudflare", "Docker", "Kubernetes", "OpenTofu", "Ansible",
    "GitHub Actions", "Azure DevOps", "Keycloak", "Sentry",
]

CERTS = [
    ("ms-associate.svg", ["Azure Developer", "Associate"], "Microsoft · AZ-204"),
    ("ms-associate.svg", ["Azure Administrator", "Associate"], "Microsoft · AZ-104"),
    ("ms-fundamentals.svg", ["Azure", "Fundamentals"], "Microsoft · AZ-900"),
    ("ckad.svg", ["Kubernetes Application", "Developer"], "CNCF · CKAD"),
    (None, ["Certified Associate", "Developer"], "IBM"),
]

SERVICES = [
    ("ai-on-company-data", "AI on company data", "Answers from your own documents and records, with sources shown.", "sparkle"),
    ("connect-systems-to-ai", "Connect systems to AI", "Your CRM, ERP and tools linked so AI can read and act on them.", "plug"),
    ("data-collection", "Data collection", "Data pipelines that keep reports and dashboards current.", "inbox"),
    ("infra-systems", "Infra systems", "Cloud migration, hosting and monitoring your own team can run.", "server"),
    ("internal-tools", "Internal tools", "Spreadsheet steps replaced with tools built for your process.", "wrench"),
    ("cta", "Not sure where to start?", "Tell us which work eats your team's time. We'll map it on a call.", "arrow"),
]

REPOS = [
    ("ai-crm-agent", "Claude agents with MCP tools and CRM integration. Three-layer memory, confirmation-gated writes, audit log.", "TypeScript · MCP"),
    ("ai-pipeline-system", "Async Python pipelines at scale: FastAPI, Celery, Redis, a dead-letter queue and structured logs.", "Python · Celery"),
    ("ai-tax-system", "AI tax-return processing for CPA firms: OCR, Claude extraction, confidence-gated review and export.", "TypeScript · Claude"),
]

GLYPHS = {
    "sparkle": '<path d="M12 3l2.2 5.3L20 9l-4.4 3.8L17 18.5 12 15.6 7 18.5l1.4-5.7L4 9l5.8-.7z"/>',
    "plug": '<path d="M9 2v6M15 2v6M6 8h12v4a6 6 0 0 1-12 0zM12 18v4"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5h13L22 12v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6z"/>',
    "server": '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 0 5 5L22 13.6 13.6 22 11.3 19.7a4 4 0 0 0-5-5L2 10.4 10.4 2z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}


# ---------------------------------------------------------------- helpers


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}" if line else word
        if len(candidate) <= width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def text_width(text: str, size: float, mono: bool = False) -> float:
    return len(text) * size * (0.62 if mono else 0.56)


def svg(width: int, height: int, body: str, css: str = "", title: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<style>text{{font-family:{FONT}}}.m{{font-family:{MONO}}}{css}</style>"
        f"{body}</svg>\n"
    )


def t(x, y, content, size=14, fill=TEXT, weight=400, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}"{c}{a}{extra}>{content}</text>'


def lines(x, y, rows, size, fill, lh, **kw):
    return "".join(t(x, y + i * lh, esc(r), size, fill, **kw) for i, r in enumerate(rows))


def card(x, y, w, h, r=14, fill=CARD, stroke=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'


def glyph(name, x, y, size=26, color=ACCENT):
    s = size / 24
    return (
        f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{color}" '
        f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</g>'
    )


def dots_defs(pid="dots", mask_id="fade", direction="down", opacity=0.22):
    grad = {"down": 'x1="0" y1="0" x2="0" y2="1"', "right": 'x1="0" y1="0" x2="1" y2="0"'}[direction]
    return (
        f'<pattern id="{pid}" width="9" height="9" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1" fill="{ACCENT}" fill-opacity="{opacity}"/></pattern>'
        f'<linearGradient id="{mask_id}g" {grad}><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".6" stop-color="#fff" stop-opacity="1"/></linearGradient>'
        f'<mask id="{mask_id}"><rect width="100%" height="100%" fill="url(#{mask_id}g)"/></mask>'
    )


def logo(x, y, size=40, color="#f2f5f3", spin=True):
    s = size / 40
    cls = ' class="spin"' if spin else ""
    return (
        f'<g transform="translate({x} {y}) scale({s})"><g{cls} fill="none" stroke="{color}" stroke-width="1.6">'
        '<ellipse cx="20" cy="20" rx="17" ry="7"/>'
        '<ellipse cx="20" cy="20" rx="17" ry="7" transform="rotate(60 20 20)"/>'
        '<ellipse cx="20" cy="20" rx="17" ry="7" transform="rotate(120 20 20)"/>'
        f'</g><circle cx="20" cy="20" r="3" fill="{color}"/></g>'
    )


SPIN_CSS = ".spin{transform-origin:20px 20px;animation:spin 24s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


_icon_cache: dict[str, tuple[str, str]] = {}
_icon_uses = 0


def icon(slug: str, x: float, y: float, size: float = 16) -> str:
    if slug not in _icon_cache:
        raw = (SRC / "icons" / f"{slug}.svg").read_text()
        view = re.search(r'viewBox="([^"]+)"', raw).group(1)
        inner = re.sub(r"^.*?<svg[^>]*>", "", raw, flags=re.S)
        inner = re.sub(r"</svg>\s*$", "", inner)
        inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
        _icon_cache[slug] = (view, inner)
    view, inner = _icon_cache[slug]
    if 'id="' in inner:
        # Icons with gradients carry ids; prefix them per use so two copies never collide.
        global _icon_uses
        _icon_uses += 1
        ids = re.findall(r'id="([^"]+)"', inner)
        for old in ids:
            inner = inner.replace(f'"{old}"', f'"i{_icon_uses}-{old}"').replace(f"#{old})", f"#i{_icon_uses}-{old})")
    color = ICON_COLORS.get(slug)
    fill = f' fill="#{color}"' if color else ""
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{view}"{fill}>{inner}</svg>'


def chip(x, y, name, size=13):
    slug = TOOL_ICONS.get(name)
    w = chip_width(name, size)
    out = f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="{CHIP}" stroke="{CHIP_LINE}"/>'
    if slug:
        out += icon(slug, x + 11, y + 7, 16)
        out += t(x + 35, y + 19.5, esc(name), size, "#d5dee2")
    else:
        out += f'<circle cx="{x + 16}" cy="{y + 15}" r="3" fill="{ACCENT}"/>'
        out += t(x + 27, y + 19.5, esc(name), size, "#d5dee2")
    return out


def chip_width(name, size=13):
    pad = 46 if TOOL_ICONS.get(name) else 38
    return round(text_width(name, size) + pad)


def flow(names, x, y, width, gap=8):
    """Lay chips out left to right, wrapping. Returns (markup, height)."""
    out, cx, cy = "", x, y
    for name in names:
        w = chip_width(name)
        if cx + w > x + width and cx > x:
            cx, cy = x, cy + 30 + gap
        out += chip(cx, cy, name)
        cx += w + gap
    return out, cy - y + 30


# ---------------------------------------------------------------- org art


def org_hero() -> str:
    w, h = 1280, 440
    css = SPIN_CSS + (
        ".beam{animation:beam 9s ease-in-out infinite}"
        "@keyframes beam{0%{transform:translateX(-900px)}60%,100%{transform:translateX(1400px)}}"
        ".pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}"
    )
    body = (
        f"<defs>{dots_defs()}"
        '<linearGradient id="beamg" x1="0" x2="1"><stop offset="0" stop-color="#86e0b0" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#86e0b0" stop-opacity=".16"/><stop offset="1" stop-color="#86e0b0" stop-opacity="0"/></linearGradient>'
        '<filter id="blur"><feGaussianBlur stdDeviation="70"/></filter>'
        '<clipPath id="clip"><rect width="1280" height="440" rx="18"/></clipPath></defs>'
        f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="{BG}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#dots)" mask="url(#fade)"/>'
        '<ellipse cx="260" cy="520" rx="420" ry="220" fill="#3c8c64" fill-opacity=".22" filter="url(#blur)"/>'
        '<g class="beam"><rect x="0" y="-200" width="260" height="900" fill="url(#beamg)" transform="rotate(20)"/></g>'
        f"{logo(72, 64, 44)}"
        + t(128, 94, "Hyperion AI", 26, "#f2f5f3", 600)
        + f'<rect x="1028" y="66" width="180" height="34" rx="17" fill="none" stroke="#2a3a32"/>'
        f'<circle class="pulse" cx="1048" cy="83" r="4" fill="{ACCENT}"/>'
        + t(1062, 88, "data · AI · cloud", 14, "#8b9a92", cls="m")
        + t(72, 236, "Turn scattered business data into", 60, "#f2f5f3", 600, extra=' letter-spacing="-1.2"')
        + t(72, 306, "tools people can rely on.", 60, ACCENT, 600, extra=' letter-spacing="-1.2"')
        + lines(72, 362, ["A founder-led engineering studio from Kaunas, Lithuania.",
                          "Data pipelines, AI on company data, and the cloud that runs them."], 20, "#a3b1aa", 30)
        + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#1f2a25"/></g>'
    )
    return svg(w, h, body, css, "Hyperion AI: turn scattered business data into tools people can rely on.")


def org_service(slug, title, desc, glyph_name) -> str:
    w, h = 430, 180
    is_cta = slug == "cta"
    fill = "#0f1a14" if is_cta else CARD
    stroke = "#2f4a3c" if is_cta else LINE
    body = (
        card(0.5, 0.5, w - 1, h - 1, 14, fill, stroke)
        + glyph(glyph_name, 24, 24, 28)
        + t(24, 86, esc(title), 21, TEXT, 600)
        + lines(24, 114, wrap(desc, 46), 14.5, MUTED, 21)
        + t(24, 162, "→ book a call" if is_cta else "→ learn more", 12.5, ACCENT, cls="m")
    )
    return svg(w, h, body, title=f"{title}: {desc}")


def org_process() -> str:
    w, h = 880, 316
    steps = [
        ("[1/4]", "discovery", "map the work that eats your team's time"),
        ("[2/4]", "plan", "scope and price agreed in writing"),
        ("[3/4]", "pilot", "2–3 weeks, a working version on your real data"),
        ("[4/4]", "build", "milestones, your cloud, you own the code"),
    ]
    css = (
        ".l{animation:in .5s ease both}@keyframes in{from{opacity:0}}"
        ".cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}}"
    )
    body = card(0.5, 0.5, w - 1, h - 1, 14, "#0a0c0b", LINE)
    body += f'<path d="M1 14a13 13 0 0 1 13-13h852a13 13 0 0 1 13 13v30H1z" fill="#0f1311"/><path d="M1 44h878" stroke="#1d2420"/>'
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        body += f'<circle cx="{22 + i * 18}" cy="22" r="5.5" fill="{c}"/>'
    body += t(440, 27, "~/hyperion — zsh", 12.5, DIM, cls="m", anchor="middle")
    y = 84
    body += f'<g class="l" style="animation-delay:.2s">' + t(28, y, f'<tspan fill="{ACCENT}">❯</tspan> hyperion engage --team yours', 15, SOFT, cls="m") + "</g>"
    for i, (n, name, note) in enumerate(steps):
        yy = y + 36 * (i + 1)
        body += (
            f'<g class="l" style="animation-delay:{0.9 + i * 0.7:.1f}s">'
            + t(28, yy, n, 15, DIM, cls="m") + t(96, yy, name, 15, TEXT, 600, cls="m") + t(220, yy, esc(note), 15, "#8b9a92", cls="m")
            + "</g>"
        )
    yy = y + 36 * 5
    body += (
        f'<g class="l" style="animation-delay:3.8s">' + t(28, yy, "✔ done — you own the code and the infra.", 15, ACCENT, cls="m")
        + f'<rect class="cur" x="400" y="{yy - 14}" width="9" height="18" fill="{ACCENT}"/></g>'
    )
    return svg(w, h, body, css, "How we work: discovery, fixed-scope plan, 2–3 week pilot, build and hand over.")


def org_stack() -> str:
    w, col_w, gap = 880, 433, 14
    inner = col_w - 40
    blocks, y = "", 0
    for row in range(0, len(STACK), 2):
        pair = STACK[row:row + 2]
        laid = []
        for title, items in pair:
            chips, ch = flow(items, 0, 0, inner)
            laid.append((title, items, chips, ch))
        card_h = 20 + 22 + 16 + max(ch for *_, ch in laid) + 20
        for col, (title, items, chips, ch) in enumerate(laid):
            x = col * (col_w + gap)
            blocks += card(x + 0.5, y + 0.5, col_w - 1, card_h - 1, 12)
            blocks += t(x + 20, y + 36, esc(title.upper()), 12, TEXT, 600, cls="m", extra=' letter-spacing="1"')
            blocks += t(x + col_w - 20, y + 36, f"{len(items):02d}", 11.5, DIM, cls="m", anchor="end")
            blocks += f'<g transform="translate({x + 20} {y + 56})">{chips}</g>'
        y += card_h + gap
    return svg(w, y - gap, blocks, title="Stack: languages, frontend, backend, data, AI, agent frameworks, cloud, containers, IaC and observability.")


def certs() -> str:
    w, h = 880, 250
    n = len(CERTS)
    gap = 12
    cw = (w - gap * (n - 1)) / n
    body = ""
    for i, (badge, name, issuer) in enumerate(CERTS):
        x = i * (cw + gap)
        body += card(x + 0.5, 0.5, cw - 1, h - 1, 14)
        cx = x + cw / 2
        if badge:
            body += f'<image x="{cx - 52}" y="22" width="104" height="104" href="{data_uri(SRC / "badges" / badge, "image/svg+xml")}"/>'
        else:
            body += (
                f'<g transform="translate({cx} 74)"><path d="M0-50L43-25V25L0 50-43 25V-25Z" fill="#1b2a3a" stroke="#4a7ab8" stroke-width="3"/>'
                f'<path d="M0-38L33-19V19L0 38-33 19V-19Z" fill="none" stroke="#4a7ab8" stroke-opacity=".5"/></g>'
                + t(cx, 81, "IBM", 22, "#cfe0f5", 700, anchor="middle", extra=' letter-spacing="2"')
            )
        body += lines(cx, 160, name, 14.5, TEXT, 20, weight=600, anchor="middle")
        body += t(cx, 222, esc(issuer), 11.5, "#8b9a92", cls="m", anchor="middle")
    return svg(w, h, body, title="Certifications: Azure Developer Associate, Azure Administrator Associate, Azure Fundamentals, CKAD, IBM Certified Associate Developer.")


def org_repo(name, desc, tags) -> str:
    w, h = 286, 190
    body = (
        card(0.5, 0.5, w - 1, h - 1, 12)
        + icon("github", 20, 20, 18)
        + t(48, 34, esc(name), 15, ACCENT, 600, cls="m")
        + lines(20, 66, wrap(desc, 36), 13.5, MUTED, 20)
        + t(20, 152, "reference architecture", 11.5, DIM, cls="m")
        + t(20, 172, esc(tags), 11.5, "#8b9a92", cls="m")
    )
    return svg(w, h, body, title=f"{name}: {desc}")


def founder() -> str:
    w, h = 880, 330
    photo = data_uri(SRC / "founder.jpg", "image/jpeg")
    bio = wrap(
        "Started Hyperion AI after four years of enterprise engineering at IBM. "
        "Work directly with the engineers building your product.",
        72,
    )
    quote = wrap("“The most sincere and knowledgeable Azure DevOps engineer you can find on Upwork, he is a real gem.”", 66)
    body = (
        '<defs><clipPath id="ph"><rect x="28" y="28" width="220" height="220" rx="16"/></clipPath></defs>'
        + card(0.5, 0.5, w - 1, h - 1, 16)
        + f'<image x="28" y="28" width="220" height="220" href="{photo}" clip-path="url(#ph)" preserveAspectRatio="xMidYMid slice"/>'
        + '<rect x="28" y="28" width="220" height="220" rx="16" fill="none" stroke="#2a3a32"/>'
        + f'<rect x="28" y="264" width="220" height="40" rx="9" fill="{ACCENT}"/>'
        + t(138, 289, "Book 30 min →", 14.5, INK, 650, anchor="middle")
        + t(280, 52, "FOUNDER &amp; LEAD ENGINEER", 12, ACCENT, 600, cls="m", extra=' letter-spacing="1.4"')
        + t(280, 90, "Vitalijus Alsauskas", 32, TEXT, 650, extra=' letter-spacing="-.6"')
        + t(280, 116, "Kaunas, Lithuania · teams in the US, UK, the Nordics and the Baltics", 14, "#8b9a92")
        + lines(280, 150, bio, 15, SOFT, 23)
        + f'<path d="M280 208H852" stroke="{LINE}"/>'
        + lines(280, 238, quote, 16, TEXT, 23)
        + t(280, 238 + 23 * len(quote) + 6, "Upwork client · Azure migration", 12, DIM, cls="m")
    )
    return svg(w, h, body, title="Founder: Vitalijus Alsauskas, ex-IBM, Azure and Kubernetes certified.")


def cta() -> str:
    w, h = 880, 190
    body = (
        f"<defs>{dots_defs('d2', 'f2', 'right', .3)}</defs>"
        + card(0.5, 0.5, w - 1, h - 1, 16, BG, "#1f2a25")
        + f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#d2)" mask="url(#f2)"/>'
        + t(40, 70, "Data spread across spreadsheets, inboxes and tools?", 27, "#f2f5f3", 650, extra=' letter-spacing="-.6"')
        + t(40, 104, "Tell us where it lives and what you need from it. We'll show you a working slice.", 16, "#a3b1aa")
        + f'<rect x="40" y="126" width="170" height="44" rx="10" fill="{ACCENT}"/>'
        + t(125, 154, "Book a call →", 16, INK, 650, anchor="middle")
    )
    return svg(w, h, body, title="Book a call with Hyperion AI.")


# ---------------------------------------------------------------- personal art


def personal_hero() -> str:
    w, h = 1280, 500
    photo = data_uri(SRC / "founder.jpg", "image/jpeg")
    css = (
        ".l{animation:in .5s ease both}@keyframes in{from{opacity:0}}"
        ".cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}}"
        ".pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}"
    )
    chips_x, chips = 64, ""
    for label in ["Data pipelines", "MCP", "Claude", "Azure", "Kubernetes", "ex-IBM"]:
        cw = round(text_width(label, 13.5) + 28)
        chips += f'<rect x="{chips_x}" y="404" width="{cw}" height="32" rx="16" fill="{CHIP}" stroke="{CHIP_LINE}"/>'
        chips += t(chips_x + cw / 2, 425, esc(label), 13.5, "#c9d1d9", anchor="middle")
        chips_x += cw + 8
    term_lines = [
        ('<tspan fill="#e6edf3">$</tspan> claude "which clients went quiet this month?"', SOFT),
        ('<tspan fill="#6f7d77">●</tspan> crm · deals · last_activity', "#8b9a92"),
        ('<tspan fill="#6f7d77">●</tspan> billing · invoices · unpaid', "#8b9a92"),
        ('<tspan fill="#6f7d77">●</tspan> inbox · threads · no_reply_14d', "#8b9a92"),
        ("✓ joined 3 sources · list ready", ACCENT),
        ('<tspan fill="#e6edf3">$</tspan> claude "draft a check-in for each"', SOFT),
    ]
    tx, ty, tw, th = 744, 84, 472, 332
    term = card(tx + 0.5, ty + 0.5, tw - 1, th - 1, 12, "#0d1210", "#26302b")
    term += f'<path d="M{tx + 1} {ty + 44}H{tx + tw - 1}" stroke="#1d2420"/>'
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        term += f'<circle cx="{tx + 22 + i * 17}" cy="{ty + 22}" r="5" fill="{c}"/>'
    term += t(tx + tw / 2 + 20, ty + 27, "claude + company-data-mcp", 12.5, DIM, cls="m", anchor="middle")
    for i, (content, color) in enumerate(term_lines):
        yy = ty + 86 + i * 38
        term += f'<g class="l" style="animation-delay:{0.3 + i * 0.7:.1f}s">' + t(tx + 22, yy, content, 13, color, cls="m") + "</g>"
    cursor_x = tx + 22 + text_width('$ claude "draft a check-in for each"', 13, True) + 6
    cursor_y = ty + 86 + 5 * 38 - 13
    term += f'<rect class="cur" x="{cursor_x:.0f}" y="{cursor_y}" width="8" height="16" fill="{ACCENT}"/>'
    body = (
        '<defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        '<path d="M28 0H0V28" fill="none" stroke="#86e0b0" stroke-opacity=".05"/></pattern>'
        + dots_defs("d3", "f3", "right", .2)
        + '<clipPath id="clip"><rect width="1280" height="500" rx="18"/></clipPath>'
        '<clipPath id="av"><circle cx="112" cy="112" r="46"/></clipPath></defs>'
        f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="{BG}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#grid)"/>'
        f'<rect x="640" width="640" height="{h}" fill="url(#d3)" mask="url(#f3)" opacity=".6"/>'
        f'<rect width="{w}" height="4" fill="{ACCENT}"/>'
        f'<image x="66" y="66" width="92" height="92" href="{photo}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
        f'<circle cx="112" cy="112" r="47" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>'
        f'<rect x="182" y="96" width="214" height="32" rx="16" fill="none" stroke="#2a3a32"/>'
        f'<circle class="pulse" cx="201" cy="112" r="4" fill="{ACCENT}"/>'
        + t(214, 117, "open to new projects", 13.5, "#8b9a92", cls="m")
        + t(64, 236, "Vitalijus Alsauskas", 58, "#f2f5f3", 700, extra=' letter-spacing="-2"')
        + t(64, 284, "Data chains, AI &amp; cloud", 28, ACCENT, 650, extra=' letter-spacing="-.5"')
        + lines(64, 330, ["I build the pipes that move company data where it's needed,",
                          "and the AI and infrastructure that run on top."], 18, "#a3b1aa", 28)
        + chips + term
        + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#1f2a25"/></g>'
    )
    return svg(w, h, body, css, "Vitalijus Alsauskas: data chains, AI and cloud.")


def stats() -> str:
    w, h = 880, 150
    cells = [
        ("4 yrs", ["enterprise engineering", "at IBM"]),
        ("100%", ["of a proptech platform", "moved AWS → Azure"]),
        ("3 wks", ["to harden a live", "sports-data stack"]),
        ("5", ["Microsoft, CNCF and", "IBM certifications"]),
    ]
    cw = w / 4
    body = card(0.5, 0.5, w - 1, h - 1, 14)
    for i, (big, small) in enumerate(cells):
        cx = i * cw + cw / 2
        if i:
            body += f'<path d="M{i * cw} 22V{h - 22}" stroke="{CHIP_LINE}"/>'
        body += t(cx, 60, esc(big), 34, TEXT, 700, anchor="middle", extra=' letter-spacing="-.8"')
        body += lines(cx, 94, small, 14.5, "#c9d1d9", 21, anchor="middle")
    return svg(w, h, body, title="4 years at IBM; 100% of a proptech platform moved AWS to Azure; 3 weeks to harden a live sports-data stack; 5 certifications.")


def personal_build() -> str:
    w, h, gap = 880, 200, 14
    cw = (w - 2 * gap) / 3
    items = [
        ("→ data chains", "Feeds, syncs &amp; scrapers", "Pull data from CRMs, stores, inboxes and APIs into one clean source of truth."),
        ("→ AI on company data", "MCP servers &amp; agents", "Give Claude safe, scoped access to your data, with guardrails and evals."),
        ("→ cloud &amp; DevOps", "Infra that stays up", "Migrations, IaC, CI/CD and hardening for stacks with real users on them."),
    ]
    body = ""
    for i, (kicker, title, desc) in enumerate(items):
        x = i * (cw + gap)
        body += card(x + 0.5, 0.5, cw - 1, h - 1, 12)
        body += t(x + 20, 36, kicker, 12.5, ACCENT, cls="m")
        body += t(x + 20, 70, title, 18, TEXT, 600)
        body += lines(x + 20, 102, wrap(desc, 33), 14, MUTED, 21)
    return svg(w, h, body, title="What I build: data chains, AI on company data, cloud and DevOps.")


def work() -> str:
    rows = [
        ("Bryckel", "Moved a proptech platform from AWS to Azure, with infra and pipelines the team keeps building on.", "cloud migration"),
        ("MatchedPro", "Hardened a sports-data platform in three weeks while beta users stayed on it.", "reliability"),
        ("Bulk video pipeline", "Excel ad scripts turned into finished 9:16 videos for TikTok, Reels and Shorts, in bulk.", "data pipeline"),
    ]
    w, rh = 880, 82
    h = rh * len(rows)
    body = card(0.5, 0.5, w - 1, h - 1, 12)
    for i, (name, desc, tag) in enumerate(rows):
        y = i * rh
        if i:
            body += f'<path d="M1 {y}H{w - 1}" stroke="{LINE}"/>'
        body += t(24, y + 46, esc(name), 16, TEXT, 650)
        d = wrap(desc, 62)
        body += lines(210, y + 46 - (len(d) - 1) * 10, d, 14, MUTED, 20)
        body += t(w - 24, y + 46, esc(tag), 12, "#8b9a92", cls="m", anchor="end")
    return svg(w, h, body, title="Selected work: Bryckel, MatchedPro, bulk video pipeline.")


def quotes() -> str:
    w, h, gap = 880, 170, 14
    cw = (w - gap) / 2
    items = [
        ("“The most sincere and knowledgeable Azure DevOps engineer you can find on Upwork, he is a real gem.”", "Upwork client · Azure migration"),
        ("“Awesome experience, really fast and honest. Vitalijus has been the best experience so far.”", "Upwork client · Bulk video pipeline"),
    ]
    body = ""
    for i, (q, who) in enumerate(items):
        x = i * (cw + gap)
        body += card(x + 0.5, 0.5, cw - 1, h - 1, 12, "#0f1411")
        body += t(x + 22, 48, "“", 40, ACCENT, 700)
        ql = wrap(q.strip("“”"), 52)
        body += lines(x + 22, 72, ql, 15.5, TEXT, 23)
        body += t(x + 22, h - 22, esc(who), 12, DIM, cls="m")
    return svg(w, h, body, title="What Upwork clients say.")


def toolbox() -> str:
    chips, ch = flow(TOOLBOX, 0, 0, 880)
    return svg(880, ch, chips, title="Daily toolbox.")


# ---------------------------------------------------------------- build


def build(org_dir: Path, personal_dir: Path) -> None:
    org_dir.mkdir(parents=True, exist_ok=True)
    personal_dir.mkdir(parents=True, exist_ok=True)
    certs_svg = certs()
    org = {
        "hero.svg": org_hero(),
        "process.svg": org_process(),
        "stack.svg": org_stack(),
        "certs.svg": certs_svg,
        "founder.svg": founder(),
        "cta.svg": cta(),
    }
    for slug, title, desc, g in SERVICES:
        org[f"service-{slug}.svg"] = org_service(slug, title, desc, g)
    for name, desc, tags in REPOS:
        org[f"repo-{name}.svg"] = org_repo(name, desc, tags)
    personal = {
        "hero.svg": personal_hero(),
        "stats.svg": stats(),
        "certs.svg": certs_svg,
        "build.svg": personal_build(),
        "work.svg": work(),
        "quotes.svg": quotes(),
        "toolbox.svg": toolbox(),
    }
    for name, content in org.items():
        (org_dir / name).write_text(content)
    for name, content in personal.items():
        (personal_dir / name).write_text(content)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: build.py <org-assets-dir> <personal-assets-dir>")
    build(Path(sys.argv[1]), Path(sys.argv[2]))
