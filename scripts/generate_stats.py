"""Generate deep-navy GitHub profile analytics SVGs using the live GitHub API.

Produces:
  - assets/overview-strip.svg
  - assets/github-stats.svg
  - assets/top-langs.svg
  - assets/achievements.svg
  - assets/leetcode-stats.svg

Uses only the Python standard library so GitHub Actions executes quickly with
zero third-party dependencies.
"""

from __future__ import annotations

import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GITHUB_USERNAME", "Haricodezz").strip()
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
OUT_DIR = Path(__file__).resolve().parent.parent / "assets"

BG = "#0b0f1a"
CARD = "#111827"
SURFACE = "#182036"
BORDER = "#2a3150"
PURPLE = "#a855f7"
PURPLE_DEEP = "#6d28d9"
BLUE = "#3b82f6"
CYAN = "#38bdf8"
GREEN = "#34d399"
AMBER = "#fbbf24"
TEXT = "#f8fafc"
SUB = "#cbd5e1"
MUTED = "#94a3b8"
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'

LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "C++": "#f34b7d",
    "C": "#64748b",
    "HTML": "#e34c26",
    "CSS": "#8b5cf6",
    "Jupyter Notebook": "#DA5B0B",
    "Shell": "#89e051",
    "SQL": "#e38c00",
    "Solidity": "#a78bfa",
    "Java": "#b07219",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Dockerfile": "#38bdf8",
    "Mako": "#94a3b8",
}


def api_get(url: str) -> Any:
    headers = {
        "User-Agent": f"{USERNAME}-profile-stats",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_graphql_contributions(username: str) -> dict[str, int]:
    """Fetch contribution metrics via GraphQL when a GitHub token is present."""
    if not TOKEN:
        return {}
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
          }
        }
        pullRequests(first: 1) {
          totalCount
        }
        issues(first: 1) {
          totalCount
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode(
        "utf-8"
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "User-Agent": f"{username}-profile-stats",
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = data.get("data", {}).get("user") or {}
        cc = user.get("contributionsCollection") or {}
        cal = cc.get("contributionCalendar") or {}
        return {
            "contributions_year": int(cal.get("totalContributions", 0)),
            "commits_year": int(cc.get("totalCommitContributions", 0))
            + int(cc.get("restrictedContributionsCount", 0)),
            "prs": int((user.get("pullRequests") or {}).get("totalCount", 0)),
            "issues": int((user.get("issues") or {}).get("totalCount", 0)),
        }
    except (urllib.error.URLError, KeyError, ValueError) as exc:
        print(f"Warning: GraphQL stats unavailable ({exc})", file=sys.stderr)
        return {}


def fetch_all_repos(username: str) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api_get(
            f"https://api.github.com/users/{username}/repos?per_page=100&page={page}&type=owner"
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_languages(repos: list[dict[str, Any]]) -> list[tuple[str, int]]:
    totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            lang_map = api_get(lang_url)
        except urllib.error.URLError as exc:
            print(
                f"Warning: skipped languages for {repo.get('name')} ({exc})",
                file=sys.stderr,
            )
            continue
        for lang, size in lang_map.items():
            totals[lang] = totals.get(lang, 0) + int(size)
    return sorted(totals.items(), key=lambda kv: kv[1], reverse=True)


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


def render_overview_strip(items: list[tuple[str, str, str]]) -> str:
    width = 900
    height = 78
    n = len(items)
    col_w = width / n

    cells = []
    for i, (value, label, color) in enumerate(items):
        cx = i * col_w + col_w / 2
        divider = (
            f'<line x1="{i * col_w:.1f}" y1="18" x2="{i * col_w:.1f}" y2="60" stroke="{BORDER}" stroke-width="1" />'
            if i > 0
            else ""
        )
        cells.append(
            f"""{divider}
  <text x="{cx:.1f}" y="38" text-anchor="middle" font-family='{FONT}' font-size="20" font-weight="800" fill="{color}">{escape(value)}</text>
  <text x="{cx:.1f}" y="57" text-anchor="middle" font-family='{FONT}' font-size="11.5" font-weight="500" fill="{MUTED}">{escape(label)}</text>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Live GitHub profile overview metrics">
  <defs>
    <linearGradient id="strip-bg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="50%" stop-color="#13192e" />
      <stop offset="100%" stop-color="#0f1526" />
    </linearGradient>
    <linearGradient id="strip-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PURPLE}" stop-opacity="0.5" />
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.5" />
      <stop offset="100%" stop-color="{PURPLE}" stop-opacity="0.5" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="url(#strip-bg)" stroke="url(#strip-accent)" />
  {''.join(cells)}
</svg>
"""


def render_stats_svg(username: str, rows: list[tuple[str, str, str]]) -> str:
    width = 450
    row_h = 26
    header_h = 54
    height = max(195, header_h + len(rows) * row_h + 18)

    items_svg = []
    for i, (label, value, icon_path) in enumerate(rows):
        y = header_h + i * row_h + 18
        items_svg.append(
            f"""
    <g transform="translate(24, {y - 12})">
      <svg width="16" height="16" viewBox="0 0 16 16" fill="{PURPLE}" aria-hidden="true">
        {icon_path}
      </svg>
      <text x="26" y="12.5" class="label">{escape(label)}</text>
      <text x="{width - 48}" y="12.5" text-anchor="end" class="value">{escape(value)}</text>
    </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(username)} GitHub Statistics">
  <defs>
    <linearGradient id="st-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#14192e" />
    </linearGradient>
    <linearGradient id="st-top" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PURPLE}" />
      <stop offset="100%" stop-color="{CYAN}" />
    </linearGradient>
    <clipPath id="st-clip">
      <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" />
    </clipPath>
  </defs>
  <style>
    .title {{ font: 700 15.5px {FONT}; fill: {TEXT}; }}
    .label {{ font: 500 12.5px {FONT}; fill: {MUTED}; }}
    .value {{ font: 700 13px {FONT}; fill: {CYAN}; }}
  </style>
  <g clip-path="url(#st-clip)">
    <rect width="{width}" height="{height}" fill="url(#st-bg)" />
    <rect x="0" y="0" width="{width}" height="3" fill="url(#st-top)" />
  </g>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="none" stroke="{BORDER}" />
  <text x="24" y="33" class="title">{escape(username)}'s GitHub Stats</text>
  <line x1="24" y1="45" x2="{width - 24}" y2="45" stroke="{SURFACE}" stroke-width="1" />
  {''.join(items_svg)}
</svg>
"""


def render_langs_svg(
    username: str,
    languages: list[tuple[str, int]],
    max_langs: int = 6,
) -> str:
    width = 450
    top = languages[:max_langs]
    total_bytes = sum(size for _, size in top) or 1

    bar_x = 24
    bar_y = 56
    bar_w = width - 48
    bar_h = 10

    segments = []
    curr_x = float(bar_x)
    for lang, size in top:
        seg_w = (size / total_bytes) * bar_w
        color = LANG_COLORS.get(lang, "#94a3b8")
        segments.append(
            f'<rect x="{curr_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="{color}" />'
        )
        curr_x += seg_w

    legend_items = []
    col_gap = 24
    col_w = (width - 48 - col_gap) / 2
    start_y = 96
    row_h = 28
    for idx, (lang, size) in enumerate(top):
        col = idx % 2
        row = idx // 2
        x = 24 + col * (col_w + col_gap)
        y = start_y + row * row_h
        pct = (size / total_bytes) * 100
        color = LANG_COLORS.get(lang, "#94a3b8")
        display_lang = lang if len(lang) <= 18 else lang[:16] + "..."
        legend_items.append(
            f"""
    <g transform="translate({x:.1f}, {y})">
      <circle cx="5" cy="-4" r="4.5" fill="{color}" />
      <text x="16" y="0" class="label">{escape(display_lang)}</text>
      <text x="{col_w:.1f}" y="0" text-anchor="end" class="pct">{pct:.1f}%</text>
    </g>"""
        )

    rows_count = (len(top) + 1) // 2
    height = max(195, start_y + rows_count * row_h + 18)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(username)} Top Languages">
  <defs>
    <clipPath id="lang-bar">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" />
    </clipPath>
    <linearGradient id="lg-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#14192e" />
    </linearGradient>
    <linearGradient id="lg-top" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BLUE}" />
      <stop offset="100%" stop-color="{PURPLE}" />
    </linearGradient>
    <clipPath id="lg-clip">
      <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" />
    </clipPath>
  </defs>
  <style>
    .title {{ font: 700 15.5px {FONT}; fill: {TEXT}; }}
    .label {{ font: 500 12.5px {FONT}; fill: {SUB}; }}
    .pct {{ font: 600 12px {FONT}; fill: {MUTED}; }}
  </style>
  <g clip-path="url(#lg-clip)">
    <rect width="{width}" height="{height}" fill="url(#lg-bg)" />
    <rect x="0" y="0" width="{width}" height="3" fill="url(#lg-top)" />
  </g>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="none" stroke="{BORDER}" />
  <text x="24" y="33" class="title">Most Used Languages</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{SURFACE}" />
  <g clip-path="url(#lang-bar)">
    {''.join(segments)}
  </g>
  {''.join(legend_items)}
</svg>
"""


def render_achievements_svg(milestones: list[tuple[str, str, str]]) -> str:
    width = 900
    height = 104
    gap = 16
    n = len(milestones)
    card_w = (width - gap * (n - 1)) / n

    cards = []
    for i, (headline, subtitle, accent) in enumerate(milestones):
        x = i * (card_w + gap)
        cx = x + card_w / 2
        cards.append(
            f"""
  <g>
    <rect x="{x:.1f}" y="8" width="{card_w:.1f}" height="88" rx="10" fill="#111827" stroke="{accent}" stroke-opacity="0.48" />
    <rect x="{x:.1f}" y="8" width="{card_w:.1f}" height="4" rx="2" fill="{accent}" />
    <text x="{cx:.1f}" y="52" text-anchor="middle" font-family='{FONT}' font-size="18" font-weight="800" fill="{TEXT}">{escape(headline)}</text>
    <text x="{cx:.1f}" y="74" text-anchor="middle" font-family='{FONT}' font-size="12" font-weight="500" fill="{MUTED}">{escape(subtitle)}</text>
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Verified GitHub milestones and statistics">
  {''.join(cards)}
</svg>
"""


def fetch_leetcode_stats(username: str) -> dict[str, Any]:
    """Fetch public LeetCode profile stats via GraphQL (no auth required)."""
    query = """
    query($u: String!) {
      allQuestionsCount { difficulty count }
      matchedUser(username: $u) {
        username
        profile { ranking }
        submitStatsGlobal {
          acSubmissionNum { difficulty count submissions }
          totalSubmissionNum { difficulty count submissions }
        }
        userCalendar { streak totalActiveDays }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"u": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com/",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    matched = (data.get("data") or {}).get("matchedUser")
    if not matched:
        raise ValueError(f"LeetCode user not found: {username}")

    totals = {
        row["difficulty"]: int(row["count"])
        for row in (data.get("data") or {}).get("allQuestionsCount", [])
    }
    ac_rows = {
        row["difficulty"]: (int(row["count"]), int(row["submissions"]))
        for row in (matched.get("submitStatsGlobal") or {}).get("acSubmissionNum", [])
    }
    all_rows = {
        row["difficulty"]: (int(row["count"]), int(row["submissions"]))
        for row in (matched.get("submitStatsGlobal") or {}).get("totalSubmissionNum", [])
    }
    ac_subs = ac_rows.get("All", (0, 0))[1]
    total_subs = all_rows.get("All", (0, 0))[1]
    acc_rate = (ac_subs / total_subs * 100.0) if total_subs else 0.0
    cal = matched.get("userCalendar") or {}

    return {
        "username": matched.get("username", username),
        "solved": ac_rows.get("All", (0, 0))[0],
        "easy": ac_rows.get("Easy", (0, 0))[0],
        "medium": ac_rows.get("Medium", (0, 0))[0],
        "hard": ac_rows.get("Hard", (0, 0))[0],
        "total_easy": max(1, totals.get("Easy", 1)),
        "total_medium": max(1, totals.get("Medium", 1)),
        "total_hard": max(1, totals.get("Hard", 1)),
        "ranking": int((matched.get("profile") or {}).get("ranking", 0)),
        "acceptance": acc_rate,
        "streak": int(cal.get("streak", 0)),
        "active_days": int(cal.get("totalActiveDays", 0)),
    }


def render_leetcode_svg(stats: dict[str, Any]) -> str:
    width = 900
    height = 192
    solved = stats["solved"]
    easy = stats["easy"]
    medium = stats["medium"]
    hard = stats["hard"]
    denom = max(1, solved)

    # Multi-segment donut ring
    cx, cy, r = 108.0, 108.0, 56.0
    circ = 2 * math.pi * r
    gap = 4.0 if sum(x > 0 for x in (easy, medium, hard)) > 1 else 0.0
    ring_segments = []
    offset = 0.0
    for count, color in ((easy, GREEN), (medium, AMBER), (hard, "#f43f5e")):
        if count <= 0:
            continue
        seg = (count / denom) * circ
        draw = max(2.0, seg - gap)
        ring_segments.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" '
            f'stroke-width="11" stroke-linecap="round" '
            f'stroke-dasharray="{draw:.2f} {circ:.2f}" '
            f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})" />'
        )
        offset += seg

    # Difficulty progress bars
    bar_x = 228
    bar_w = 340
    bars_svg = []
    for i, (label, val, total, color) in enumerate(
        [
            ("Easy", easy, stats["total_easy"], GREEN),
            ("Medium", medium, stats["total_medium"], AMBER),
            ("Hard", hard, stats["total_hard"], "#f43f5e"),
        ]
    ):
        y = 70 + i * 40
        fill_w = max(4.0, (val / max(1, total)) * bar_w) if val > 0 else 0.0
        pct = (val / max(1, total)) * 100
        bars_svg.append(
            f"""
  <g>
    <text x="{bar_x}" y="{y}" font-family='{FONT}' font-size="12.5" font-weight="600" fill="{color}">{label}</text>
    <text x="{bar_x + bar_w}" y="{y}" text-anchor="end" font-family='{FONT}' font-size="12" fill="{SUB}">{val:,} <tspan fill="{MUTED}">/ {total:,} ({pct:.1f}%)</tspan></text>
    <rect x="{bar_x}" y="{y + 8}" width="{bar_w}" height="8" rx="4" fill="{SURFACE}" />
    <rect x="{bar_x}" y="{y + 8}" width="{fill_w:.2f}" height="8" rx="4" fill="{color}" />
  </g>"""
        )

    # Right 2x2 KPI tiles
    rank_str = f"#{fmt_num(stats['ranking'])}" if stats["ranking"] else "—"
    tiles = [
        (f"{stats['acceptance']:.1f}%", "Acceptance", CYAN),
        (f"{stats['streak']} days", "Current Streak", PURPLE),
        (f"{stats['active_days']}", "Active Days", GREEN),
        (rank_str, "Global Rank", AMBER),
    ]
    tiles_svg = []
    tx0, ty0, tw, th, tgap = 602, 54, 130, 56, 14
    for idx, (tval, tlabel, tcolor) in enumerate(tiles):
        col = idx % 2
        row = idx // 2
        tx = tx0 + col * (tw + tgap)
        ty = ty0 + row * (th + tgap)
        tiles_svg.append(
            f"""
  <g>
    <rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="8" fill="#13192e" stroke="{BORDER}" />
    <text x="{tx + tw / 2:.1f}" y="{ty + 26}" text-anchor="middle" font-family='{FONT}' font-size="16" font-weight="800" fill="{tcolor}">{escape(tval)}</text>
    <text x="{tx + tw / 2:.1f}" y="{ty + 44}" text-anchor="middle" font-family='{FONT}' font-size="10.5" font-weight="500" fill="{MUTED}">{escape(tlabel)}</text>
  </g>"""
        )

    med_hard_pct = ((medium + hard) / denom) * 100.0
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="LeetCode stats for {escape(stats['username'])}: {solved} solved">
  <defs>
    <linearGradient id="lc-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1526" />
      <stop offset="100%" stop-color="#14192e" />
    </linearGradient>
    <linearGradient id="lc-top" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffa116" />
      <stop offset="50%" stop-color="{PURPLE}" />
      <stop offset="100%" stop-color="{CYAN}" />
    </linearGradient>
    <clipPath id="lc-clip">
      <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" />
    </clipPath>
  </defs>
  <g clip-path="url(#lc-clip)">
    <rect width="{width}" height="{height}" fill="url(#lc-bg)" />
    <rect x="0" y="0" width="{width}" height="3" fill="url(#lc-top)" />
  </g>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="none" stroke="{BORDER}" />

  <!-- Header -->
  <text x="24" y="32" font-family='{FONT}' font-size="15.5" font-weight="700" fill="{TEXT}">LeetCode Problem Solving</text>
  <text x="876" y="31" text-anchor="end" font-family='{FONT}' font-size="11.5" font-weight="600" fill="{MUTED}">@{escape(stats['username'])}  &#183;  {med_hard_pct:.0f}% Medium / Hard</text>
  <line x1="24" y1="42" x2="876" y2="42" stroke="{SURFACE}" stroke-width="1" />

  <!-- Progress Ring -->
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{SURFACE}" stroke-width="11" />
  {''.join(ring_segments)}
  <text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family='{FONT}' font-size="26" font-weight="800" fill="{TEXT}">{solved:,}</text>
  <text x="{cx}" y="{cy + 22}" text-anchor="middle" font-family='{FONT}' font-size="10.5" font-weight="600" fill="{MUTED}">SOLVED</text>

  <!-- Difficulty Bars -->
  {''.join(bars_svg)}

  <!-- Vertical divider -->
  <line x1="585" y1="54" x2="585" y2="176" stroke="{BORDER}" stroke-width="1" />

  <!-- KPI Tiles -->
  {''.join(tiles_svg)}
</svg>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    leetcode_only = "--leetcode-only" in sys.argv
    lc_user = os.environ.get("LEETCODE_USERNAME", USERNAME).strip()

    try:
        lc_stats = fetch_leetcode_stats(lc_user)
        (OUT_DIR / "leetcode-stats.svg").write_text(
            render_leetcode_svg(lc_stats), encoding="utf-8"
        )
        print(f"Generated assets/leetcode-stats.svg ({lc_stats['solved']} solved)")
    except (urllib.error.URLError, KeyError, ValueError) as exc:
        print(f"Warning: LeetCode stats unavailable ({exc})", file=sys.stderr)

    if leetcode_only:
        return

    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_all_repos(USERNAME)
    own_repos = [r for r in repos if not r.get("fork")]

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in own_repos)
    public_repos = int(user.get("public_repos", len(repos)))
    followers = int(user.get("followers", 0))
    following = int(user.get("following", 0))
    created_year = str(user.get("created_at", ""))[:4] or "—"

    gql = fetch_graphql_contributions(USERNAME)
    languages = fetch_languages(own_repos)

    # 1. Overview strip (dynamic, never hardcoded)
    strip_items: list[tuple[str, str, str]] = []
    if gql and gql.get("contributions_year", 0) > 0:
        strip_items.append(
            (fmt_num(gql["contributions_year"]), "Contributions (1Y)", PURPLE)
        )
    strip_items.extend(
        [
            (fmt_num(public_repos), "Public Repos", CYAN),
            (fmt_num(total_stars), "Total Stars", AMBER),
            (fmt_num(total_forks), "Total Forks", BLUE),
            (f"{created_year}–Now", "Active on GitHub", GREEN),
        ]
    )
    (OUT_DIR / "overview-strip.svg").write_text(
        render_overview_strip(strip_items), encoding="utf-8"
    )

    # 2. GitHub stats card
    icon_repo = '<path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/>'
    icon_star = '<path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>'
    icon_fork = '<path d="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"/>'
    icon_people = '<path d="M2 5.5a3.5 3.5 0 1 1 5.898 2.549 5.508 5.508 0 0 1 3.034 4.084.75.75 0 1 1-1.482.235 4 4 0 0 0-7.9 0 .75.75 0 0 1-1.482-.236A5.507 5.507 0 0 1 3.102 8.05 3.493 3.493 0 0 1 2 5.5ZM11 4a3.001 3.001 0 0 1 2.22 5.018 5.01 5.01 0 0 1 2.56 3.012.749.749 0 0 1-.885.954.752.752 0 0 1-.549-.514 3.507 3.507 0 0 0-2.522-2.372.75.75 0 0 1-.574-.73v-.352a.75.75 0 0 1 .416-.672A1.5 1.5 0 0 0 11 5.5.75.75 0 0 1 11 4Zm-5.5-.5a2 2 0 1 0-.001 3.999A2 2 0 0 0 5.5 3.5Z"/>'
    icon_commit = '<path d="M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z"/>'
    icon_pr = '<path d="M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354ZM3.75 2.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm0 9.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm8.25.75a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Z"/>'

    rows: list[tuple[str, str, str]] = []
    if gql:
        rows.append(
            ("Commits (Last 12 Months)", fmt_num(gql["commits_year"]), icon_commit)
        )
    rows.extend(
        [
            ("Public Repositories", fmt_num(public_repos), icon_repo),
            ("Total Stars Earned", fmt_num(total_stars), icon_star),
            ("Total Forks", fmt_num(total_forks), icon_fork),
            ("Followers / Following", f"{fmt_num(followers)} / {fmt_num(following)}", icon_people),
        ]
    )
    if gql:
        rows.append(("Pull Requests", fmt_num(gql["prs"]), icon_pr))

    (OUT_DIR / "github-stats.svg").write_text(
        render_stats_svg(USERNAME, rows), encoding="utf-8"
    )

    # 3. Top languages card
    (OUT_DIR / "top-langs.svg").write_text(
        render_langs_svg(USERNAME, languages, max_langs=6), encoding="utf-8"
    )

    # 4. Genuine verified milestones only (computed live from GitHub API)
    milestones: list[tuple[str, str, str]] = [
        (f"{public_repos} Repos", "Public Repositories", PURPLE),
        (f"{len(languages)} Languages", "Across Public Code", BLUE),
        (f"Since {created_year}", "GitHub Member", GREEN),
    ]
    if gql and gql.get("contributions_year", 0) > 0:
        milestones.insert(
            0, (fmt_num(gql["contributions_year"]), "Contributions (12M)", CYAN)
        )
    else:
        milestones.append((f"{total_stars} Stars", "Community Stars", AMBER))

    (OUT_DIR / "achievements.svg").write_text(
        render_achievements_svg(milestones[:4]), encoding="utf-8"
    )

    print(
        f"Generated SVGs in {OUT_DIR} ({len(own_repos)} own repos, {len(languages)} languages, graphql={bool(gql)})"
    )


if __name__ == "__main__":
    main()
