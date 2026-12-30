"""Build static deep-navy + electric-purple SVG brand assets for README.md."""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG = "#0b0f1a"
CARD = "#111827"
CARD_ALT = "#131829"
BORDER = "#2a3150"
PURPLE = "#a855f7"
PURPLE_DEEP = "#6d28d9"
BLUE = "#3b82f6"
CYAN = "#38bdf8"
TEXT = "#f8fafc"
SUB = "#cbd5e1"
MUTED = "#94a3b8"
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'


def build_avatar_svg() -> None:
    jpg_path = ASSETS / "avatar.jpg"
    if not jpg_path.exists():
        print("Skipped avatar.svg (assets/avatar.jpg not found)")
        return
    b64 = base64.b64encode(jpg_path.read_bytes()).decode("ascii")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180" viewBox="0 0 180 180" role="img" aria-label="Hari Prakash Yadav profile photo">
  <defs>
    <linearGradient id="ring" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{PURPLE}" />
      <stop offset="50%" stop-color="{BLUE}" />
      <stop offset="100%" stop-color="{CYAN}" />
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="70%" stop-color="{PURPLE}" stop-opacity="0.28" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="circle-clip">
      <circle cx="90" cy="90" r="72" />
    </clipPath>
  </defs>
  <circle cx="90" cy="90" r="88" fill="url(#glow)" />
  <circle cx="90" cy="90" r="78" fill="{BG}" stroke="url(#ring)" stroke-width="4" />
  <image href="data:image/jpeg;base64,{b64}" x="18" y="18" width="144" height="144" preserveAspectRatio="xMidYMid slice" clip-path="url(#circle-clip)" />
</svg>
"""
    (ASSETS / "avatar.svg").write_text(svg, encoding="utf-8")
    jpg_path.unlink(missing_ok=True)
    print("Generated assets/avatar.svg")


def build_hero_banner_svg() -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="164" viewBox="0 0 900 164" role="img" aria-label="Hi, I am Hari Prakash Yadav — AI Engineer, Generative AI and LLM Engineer, Software Developer">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090d16" />
      <stop offset="55%" stop-color="{BG}" />
      <stop offset="100%" stop-color="#131630" />
    </linearGradient>
    <linearGradient id="accent-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PURPLE}" />
      <stop offset="55%" stop-color="{BLUE}" />
      <stop offset="100%" stop-color="{CYAN}" />
    </linearGradient>
    <radialGradient id="orb-purple" cx="85%" cy="15%" r="42%">
      <stop offset="0%" stop-color="{PURPLE_DEEP}" stop-opacity="0.34" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="orb-blue" cx="15%" cy="95%" r="36%">
      <stop offset="0%" stop-color="{BLUE}" stop-opacity="0.22" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="#334155" fill-opacity="0.35" />
    </pattern>
    <clipPath id="card-clip">
      <rect x="0.5" y="0.5" width="899" height="163" rx="12" />
    </clipPath>
  </defs>
  <g clip-path="url(#card-clip)">
    <rect width="900" height="164" fill="url(#bg-grad)" />
    <rect width="900" height="164" fill="url(#dots)" />
    <rect width="900" height="164" fill="url(#orb-purple)" />
    <rect width="900" height="164" fill="url(#orb-blue)" />
    <rect x="0" y="0" width="900" height="3" fill="url(#accent-grad)" />
  </g>
  <rect x="0.5" y="0.5" width="899" height="163" rx="12" fill="none" stroke="{BORDER}" />

  <!-- Terminal pill -->
  <rect x="34" y="26" width="138" height="26" rx="13" fill="#161c32" stroke="{BORDER}" />
  <text x="50" y="43.5" font-family='{MONO}' font-size="12" font-weight="600" fill="{CYAN}">&gt;_ Haricodezz</text>

  <!-- Main Heading -->
  <text x="34" y="96" font-family='{FONT}' font-size="38" font-weight="800" fill="{TEXT}">Hi, I'm <tspan fill="url(#accent-grad)">Hari Prakash Yadav</tspan></text>

  <!-- Metadata -->
  <text x="34" y="128" font-family='{FONT}' font-size="13.5" font-weight="500" fill="{MUTED}">M.Tech Advanced Computing (MANIT Bhopal)   &#183;   B.Tech CSE (BPMCE)   &#183;   Bhopal, India</text>
</svg>
"""
    (ASSETS / "hero-banner.svg").write_text(svg, encoding="utf-8")
    print("Generated assets/hero-banner.svg")


def build_hero_code_svg() -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="380" height="172" viewBox="0 0 380 172" role="img" aria-label="Developer profile snippet">
  <defs>
    <linearGradient id="code-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{PURPLE}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0.5" />
    </linearGradient>
    <linearGradient id="code-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#141a30" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="379" height="171" rx="10" fill="url(#code-bg)" stroke="url(#code-border)" />
  <circle cx="20" cy="18" r="4.5" fill="#ff5f56" />
  <circle cx="35" cy="18" r="4.5" fill="#ffbd2e" />
  <circle cx="50" cy="18" r="4.5" fill="#27c93f" />
  <text x="360" y="21.5" text-anchor="end" font-family='{MONO}' font-size="10.5" fill="#64748b">profile.ts</text>
  <line x1="12" y1="32" x2="368" y2="32" stroke="{BORDER}" stroke-width="1" />

  <g font-family='{MONO}' font-size="12.5">
    <text x="20" y="57"><tspan fill="#c084fc">const</tspan> <tspan fill="{CYAN}">developer</tspan> <tspan fill="#94a3b8">=</tspan> <tspan fill="#e2e8f0">{{</tspan></text>
    <text x="36" y="79"><tspan fill="#94a3b8">name:</tspan> <tspan fill="#86efac">"Hari Prakash Yadav"</tspan><tspan fill="#94a3b8">,</tspan></text>
    <text x="36" y="101"><tspan fill="#94a3b8">role:</tspan> <tspan fill="#86efac">"AI Engineer"</tspan><tspan fill="#94a3b8">,</tspan></text>
    <text x="36" y="123"><tspan fill="#94a3b8">focus:</tspan> <tspan fill="#e2e8f0">[</tspan><tspan fill="#fcd34d">"GenAI"</tspan><tspan fill="#94a3b8">,</tspan> <tspan fill="#fcd34d">"LLM"</tspan><tspan fill="#94a3b8">,</tspan> <tspan fill="#fcd34d">"SDE"</tspan><tspan fill="#e2e8f0">],</tspan></text>
    <text x="36" y="145"><tspan fill="#94a3b8">location:</tspan> <tspan fill="#86efac">"Bhopal, India"</tspan></text>
    <text x="20" y="162" fill="#e2e8f0">}};</text>
  </g>
</svg>
"""
    (ASSETS / "hero-code.svg").write_text(svg, encoding="utf-8")
    print("Generated assets/hero-code.svg")


def make_project_card(
    filename: str,
    title: str,
    line1: str,
    line2: str,
    accent_from: str,
    accent_to: str,
    tags: list[str],
    icon_svg: str,
    status_note: str,
) -> None:
    chips = []
    cx = 20
    for tag in tags:
        w = max(46, int(len(tag) * 7.2) + 20)
        chips.append(
            f'<rect x="{cx}" y="114" width="{w}" height="22" rx="6" fill="#182036" stroke="{BORDER}" />'
            f'<text x="{cx + w / 2:.1f}" y="128.5" text-anchor="middle" font-family=\'{FONT}\' font-size="11" font-weight="500" fill="{SUB}">{tag}</text>'
        )
        cx += w + 8

    grad_id = filename.replace(".", "_").replace("-", "_")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="176" viewBox="0 0 320 176" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="{grad_id}_top" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent_from}" />
      <stop offset="100%" stop-color="{accent_to}" />
    </linearGradient>
    <linearGradient id="{grad_id}_bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#14192e" />
    </linearGradient>
    <clipPath id="{grad_id}_clip">
      <rect x="0.5" y="0.5" width="319" height="175" rx="10" />
    </clipPath>
  </defs>
  <g clip-path="url(#{grad_id}_clip)">
    <rect width="320" height="176" fill="url(#{grad_id}_bg)" />
    <rect x="0" y="0" width="320" height="3.5" fill="url(#{grad_id}_top)" />
    <circle cx="290" cy="24" r="56" fill="{accent_from}" fill-opacity="0.09" />
  </g>
  <rect x="0.5" y="0.5" width="319" height="175" rx="10" fill="none" stroke="{BORDER}" />

  <!-- Icon badge -->
  <rect x="20" y="22" width="34" height="34" rx="8" fill="#182036" stroke="{accent_from}" stroke-opacity="0.5" />
  <g transform="translate(27, 29)" fill="{accent_to}">
    {icon_svg}
  </g>

  <!-- Title & description -->
  <text x="64" y="45" font-family='{FONT}' font-size="16" font-weight="700" fill="{TEXT}">{title}</text>
  <text x="20" y="79" font-family='{FONT}' font-size="12.5" fill="{SUB}">{line1}</text>
  <text x="20" y="97" font-family='{FONT}' font-size="12.5" fill="{MUTED}">{line2}</text>

  <!-- Tech pills -->
  {''.join(chips)}

  <!-- Footer status -->
  <text x="20" y="159" font-family='{MONO}' font-size="10.5" fill="{MUTED}">{status_note}</text>
</svg>
"""
    (ASSETS / filename).write_text(svg, encoding="utf-8")
    print(f"Generated assets/{filename}")


def build_project_cards() -> None:
    leaf_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
    wrench_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>'
    layers_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#c084fc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>'

    make_project_card(
        "project-carbon-mrv.svg",
        "Carbon MRV Platform",
        "Carbon Measurement, Reporting, and",
        "Verification (MRV) platform.",
        "#10b981",
        "#38bdf8",
        ["TypeScript", "Python", "Docker", "CSS"],
        leaf_icon,
        "public repo  &#183;  live demo verified",
    )
    make_project_card(
        "project-fixnow.svg",
        "FixNow",
        "Service desk and asset management",
        "platform built with Next.js.",
        "#3b82f6",
        "#38bdf8",
        ["TypeScript", "Next.js", "CSS", "JS"],
        wrench_icon,
        "public repo  &#183;  live demo verified",
    )
    make_project_card(
        "project-studyos.svg",
        "StudyOS",
        "Multi-tenant study library",
        "management platform.",
        "#8b5cf6",
        "#c084fc",
        ["Multi-Tenant", "Full-Stack"],
        layers_icon,
        "repository link pending",
    )


def build_footer_quote_svg() -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="72" viewBox="0 0 600 72" role="img" aria-label="Developer quote: Building, learning, and growing one commit at a time.">
  <defs>
    <linearGradient id="q-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#171630" />
    </linearGradient>
    <linearGradient id="q-border" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PURPLE}" stop-opacity="0.55" />
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0.45" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="599" height="71" rx="10" fill="url(#q-bg)" stroke="url(#q-border)" />
  <text x="300" y="42" text-anchor="middle" font-family='{FONT}' font-size="14.5" font-style="italic" font-weight="500" fill="{SUB}">&#8220;Building, learning, and growing &#8212; one commit at a time.&#8221;</text>
</svg>
"""
    (ASSETS / "footer-quote.svg").write_text(svg, encoding="utf-8")
    print("Generated assets/footer-quote.svg")


def build_divider_svg() -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="4" viewBox="0 0 900 4" role="presentation" aria-hidden="true">
  <defs>
    <linearGradient id="div-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BG}" stop-opacity="0" />
      <stop offset="15%" stop-color="{PURPLE}" />
      <stop offset="50%" stop-color="{BLUE}" />
      <stop offset="85%" stop-color="{CYAN}" />
      <stop offset="100%" stop-color="{BG}" stop-opacity="0" />
    </linearGradient>
  </defs>
  <rect x="0" y="1" width="900" height="2" rx="1" fill="url(#div-grad)" />
</svg>
"""
    (ASSETS / "divider.svg").write_text(svg, encoding="utf-8")
    print("Generated assets/divider.svg")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_avatar_svg()
    build_hero_banner_svg()
    build_hero_code_svg()
    build_project_cards()
    build_footer_quote_svg()
    build_divider_svg()


if __name__ == "__main__":
    main()
