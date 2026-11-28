#!/usr/bin/env python3
"""Generate dark-glassmorphic GitHub profile SVGs from live GitHub API data."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import math
import os
import random
import urllib.error
import urllib.request
from pathlib import Path

USERNAME_DEFAULT = "MATHANK-074"
SUBTITLE_DEFAULT = "AI & Data Science @ Kongu Engineering College"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    avatarUrl
    followers {
      totalCount
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      orderBy: { field: UPDATED_AT, direction: DESC }
    ) {
      totalCount
      nodes {
        name
        description
        url
        stargazerCount
        updatedAt
        isPrivate
        primaryLanguage {
          name
          color
        }
        languages(first: 6, orderBy: { field: SIZE, direction: DESC }) {
          totalSize
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def esc(text: str) -> str:
    return html.escape(str(text or ""), quote=True)


def truncate(text: str, max_len: int) -> str:
    text = (text or "").strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def relative_time(iso_str: str) -> str:
    if not iso_str:
        return "recently"
    try:
        updated = dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        now = dt.datetime.now(dt.timezone.utc)
        secs = max(0, int((now - updated).total_seconds()))
        if secs < 60:
            return f"{secs}s ago"
        mins = secs // 60
        if mins < 60:
            return f"{mins}m ago"
        hours = mins // 60
        if hours < 24:
            return f"{hours}h ago"
        days = hours // 24
        if days < 30:
            return f"{days}d ago"
        months = days // 30
        if months < 12:
            return f"{months}mo ago"
        return f"{days // 365}y ago"
    except Exception:
        return "recently"


def fetch_github_data(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mathank-profile-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    user = data["data"]["user"]
    if not user:
        raise RuntimeError(f"GitHub user '{username}' not found")
    return user


def fetch_avatar_data_uri(avatar_url: str) -> str | None:
    if not avatar_url:
        return None
    try:
        req = urllib.request.Request(avatar_url, headers={"User-Agent": "mathank-profile-generator"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            content_type = resp.headers.get("Content-Type", "image/png").split(";")[0]
            raw = resp.read()
        encoded = base64.b64encode(raw).decode("ascii")
        return f"data:{content_type};base64,{encoded}"
    except Exception:
        return None


def sample_data(username: str) -> dict:
    """Offline sample matching current profile stats for local preview."""
    rng = random.Random(74)
    today = dt.date.today()
    start = today - dt.timedelta(days=52 * 7 + today.weekday() + 1)
    weeks = []
    total_contribs = 0
    for w in range(53):
        days = []
        for d in range(7):
            cur = start + dt.timedelta(days=w * 7 + d)
            if cur > today:
                continue
            # Recent columns slightly denser for a realistic pattern
            prob = 0.42 if w >= 38 else 0.22
            if rng.random() < prob:
                cnt = rng.choice([1, 2, 3, 5, 8, 12])
                lvl = (
                    "FIRST_QUARTILE"
                    if cnt <= 2
                    else "SECOND_QUARTILE"
                    if cnt <= 4
                    else "THIRD_QUARTILE"
                    if cnt <= 7
                    else "FOURTH_QUARTILE"
                )
            else:
                cnt = 0
                lvl = "NONE"
            total_contribs += cnt
            days.append(
                {
                    "date": cur.isoformat(),
                    "contributionCount": cnt,
                    "contributionLevel": lvl,
                }
            )
        if days:
            weeks.append({"contributionDays": days})

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
    two_min_ago = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=2)).isoformat()
    twentytwo_h_ago = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=22)).isoformat()

    return {
        "login": username.lower(),
        "name": "MATHANKUMAR K",
        "avatarUrl": "",
        "followers": {"totalCount": 0},
        "repositories": {
            "totalCount": 19,
            "nodes": [
                {
                    "name": "CROP-CARE-CREW",
                    "description": "",
                    "url": f"https://github.com/{username}/CROP-CARE-CREW",
                    "stargazerCount": 1,
                    "updatedAt": two_min_ago,
                    "isPrivate": False,
                    "primaryLanguage": {"name": "JavaScript", "color": "#f1e05a"},
                    "languages": {
                        "totalSize": 1000,
                        "edges": [
                            {"size": 770, "node": {"name": "JavaScript", "color": "#f1e05a"}},
                            {"size": 230, "node": {"name": "CSS", "color": "#563d7c"}},
                        ],
                    },
                },
                {
                    "name": "REAL_TIME_HEALTHCARE_ANALYSIS_IN_RURAL_AREAS",
                    "description": "",
                    "url": f"https://github.com/{username}/REAL_TIME_HEALTHCARE_ANALYSIS_IN_RURAL_AREAS",
                    "stargazerCount": 1,
                    "updatedAt": twentytwo_h_ago,
                    "isPrivate": False,
                    "primaryLanguage": {"name": "JavaScript", "color": "#f1e05a"},
                    "languages": {
                        "totalSize": 1000,
                        "edges": [
                            {"size": 550, "node": {"name": "JavaScript", "color": "#f1e05a"}},
                            {"size": 450, "node": {"name": "Python", "color": "#3572A5"}},
                        ],
                    },
                },
                {
                    "name": "AI-Vision-Weld",
                    "description": "Computer vision based weld inspection",
                    "url": f"https://github.com/{username}/AI-Vision-Weld",
                    "stargazerCount": 3,
                    "updatedAt": now_iso,
                    "isPrivate": False,
                    "primaryLanguage": {"name": "Python", "color": "#3572A5"},
                    "languages": {
                        "totalSize": 1000,
                        "edges": [
                            {"size": 800, "node": {"name": "Python", "color": "#3572A5"}},
                            {"size": 200, "node": {"name": "Jupyter Notebook", "color": "#DA5B0B"}},
                        ],
                    },
                },
            ],
        },
        "contributionsCollection": {
            "contributionCalendar": {
                "totalContributions": total_contribs,
                "weeks": weeks,
            }
        },
    }


def card_shell_defs(uid: str) -> str:
    return f"""
  <defs>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b111e"/>
      <stop offset="50%" stop-color="#0d1322"/>
      <stop offset="100%" stop-color="#0b101b"/>
    </linearGradient>
    <radialGradient id="{uid}-glow-blue" cx="18%" cy="15%" r="48%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-glow-green" cx="72%" cy="18%" r="45%">
      <stop offset="0%" stop-color="#22c55e" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#22c55e" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-glow-purple" cx="62%" cy="95%" r="45%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#475569" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.45"/>
    </linearGradient>
  </defs>"""


def card_shell_rects(uid: str, width: int, height: int) -> str:
    return f"""
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#{uid}-bg)" stroke="url(#{uid}-border)" stroke-width="1.2"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#{uid}-glow-blue)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#{uid}-glow-green)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#{uid}-glow-purple)"/>
  <rect x="14" y="14" width="{width - 28}" height="{height - 28}" rx="12" fill="#090e18" fill-opacity="0.55" stroke="#ffffff" stroke-opacity="0.08" stroke-width="1"/>"""


def render_identicon(cx: int, cy: int, r: int) -> str:
    # Crisp 5x5 symmetric GitHub-style green identicon inside a white circle
    pattern = [
        [0, 1, 1, 1, 0],
        [1, 0, 1, 0, 1],
        [1, 1, 1, 1, 1],
        [1, 0, 1, 0, 1],
        [0, 1, 0, 1, 0],
    ]
    cell = 9
    ox = cx - 22.5
    oy = cy - 22.5
    squares = []
    for row_idx, row in enumerate(pattern):
        for col_idx, val in enumerate(row):
            if val:
                squares.append(
                    f'<rect x="{ox + col_idx * cell:.1f}" y="{oy + row_idx * cell:.1f}" '
                    f'width="{cell}" height="{cell}" fill="#7ee787"/>'
                )
    return f"""
  <defs>
    <clipPath id="avatar-clip">
      <circle cx="{cx}" cy="{cy}" r="{r}"/>
    </clipPath>
  </defs>
  <circle cx="{cx}" cy="{cy}" r="{r + 2}" fill="none" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="2"/>
  <g clip-path="url(#avatar-clip)">
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="#f0f6fc"/>
    {''.join(squares)}
  </g>"""


def render_header_card(user: dict, subtitle: str, avatar_uri: str | None) -> str:
    width, height = 860, 196
    login = user.get("login", USERNAME_DEFAULT).lower()
    display_name = (user.get("name") or "MATHANKUMAR K").upper()
    repos = user.get("repositories", {}).get("nodes", [])
    public_repos = [r for r in repos if not r.get("isPrivate")]
    total_stars = sum(int(r.get("stargazerCount", 0)) for r in public_repos)

    # Top languages across repos
    lang_sizes: dict[str, int] = {}
    for repo in public_repos:
        for edge in repo.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            lang_sizes[name] = lang_sizes.get(name, 0) + int(edge.get("size", 0))
    top_langs = [k for k, _ in sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)[:4]]
    if not top_langs:
        top_langs = ["JavaScript", "Python", "HTML", "CSS"]

    pills_svg = []
    px = 148
    for lang in top_langs:
        label = truncate(lang, 15)
        pw = max(72, len(label) * 7 + 26)
        pills_svg.append(
            f'<rect x="{px}" y="132" width="{pw}" height="24" rx="12" fill="#0f172a" stroke="#334155" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="148" text-anchor="middle" fill="#cbd5e1" '
            f'font-family="Segoe UI, Ubuntu, sans-serif" font-size="11" font-weight="600">{esc(label)}</text>'
        )
        px += pw + 10

    if avatar_uri:
        avatar_svg = f"""
  <defs>
    <clipPath id="avatar-clip">
      <circle cx="82" cy="94" r="36"/>
    </clipPath>
  </defs>
  <circle cx="82" cy="94" r="38" fill="none" stroke="#38bdf8" stroke-opacity="0.5" stroke-width="2"/>
  <image href="{avatar_uri}" x="46" y="58" width="72" height="72" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"/>"""
    else:
        avatar_svg = render_identicon(82, 94, 36)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Profile header card">
  {card_shell_defs("hdr")}
  {card_shell_rects("hdr", width, height)}
  {avatar_svg}

  <text x="148" y="54" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12">@{esc(login)}</text>
  <text x="148" y="88" fill="#f8fafc" font-family="Segoe UI, Ubuntu, Helvetica, Arial, sans-serif" font-size="28" font-weight="800" letter-spacing="0.4">{esc(display_name)}</text>
  <text x="148" y="114" fill="#94a3b8" font-family="Segoe UI, Ubuntu, Helvetica, Arial, sans-serif" font-size="13">🎓 {esc(subtitle)}</text>

  {''.join(pills_svg)}

  <text x="772" y="88" text-anchor="middle" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="28" font-weight="800">{total_stars}</text>
  <text x="772" y="108" text-anchor="middle" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.4">TOTAL STARS</text>
</svg>
"""


def render_projects_header(count: int) -> str:
    width, height = 860, 56
    label = "1 starred project" if count == 1 else f"{count} starred projects"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Starred projects header">
  {card_shell_defs("prjh")}
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#prjh-bg)" stroke="url(#prjh-border)" stroke-width="1.2"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#prjh-glow-blue)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#prjh-glow-green)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#prjh-glow-purple)"/>
  <text x="28" y="33" fill="#60a5fa" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="0.8">PROJECTS.LIST</text>
  <text x="164" y="33" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">./projects.sh --starred</text>
  <text x="832" y="33" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">{esc(label)}</text>
</svg>
"""


def render_single_project_card(repo: dict, idx: int) -> str:
    width, height = 422, 176
    uid = f"prj{idx}"
    raw_name = repo.get("name", "project")
    short_bar_name = truncate(raw_name, 30)
    short_title = truncate(raw_name, 25)
    desc = truncate(repo.get("description") or "No description provided.", 48)
    stars = int(repo.get("stargazerCount", 0))
    updated_str = relative_time(repo.get("updatedAt", ""))

    primary = repo.get("primaryLanguage") or {"name": "Code", "color": "#38bdf8"}
    lang_name = primary.get("name", "Code")
    lang_color = primary.get("color") or "#38bdf8"

    edges = repo.get("languages", {}).get("edges", [])
    total_size = max(1, int(repo.get("languages", {}).get("totalSize", 1)))
    pct = round((edges[0]["size"] / total_size) * 100) if edges else 100
    pct = max(1, min(100, pct))

    circ = 2 * math.pi * 20
    dash = circ * (pct / 100.0)
    rest = circ - dash
    cx, cy = 360, 106

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(raw_name)}">
  {card_shell_defs(uid)}
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#{uid}-bg)" stroke="url(#{uid}-border)" stroke-width="1.2"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#{uid}-glow-blue)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#{uid}-glow-green)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#{uid}-glow-purple)"/>
  <rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="11" fill="#0b1322" fill-opacity="0.88" stroke="#334155" stroke-opacity="0.65" stroke-width="1"/>
  <line x1="8" y1="36" x2="{width - 8}" y2="36" stroke="#1e293b" stroke-width="1"/>
  <circle cx="22" cy="22" r="2.2" fill="#475569"/>
  <text x="32" y="26" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">{esc(short_bar_name)}</text>
  <circle cx="{width - 22}" cy="22" r="3" fill="#22c55e"/>

  <text x="24" y="68" fill="#f8fafc" font-family="Segoe UI, Ubuntu, sans-serif" font-size="14.5" font-weight="800">{esc(short_title)}</text>
  <text x="24" y="90" fill="#64748b" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11">{esc(desc)}</text>

  <rect x="24" y="112" width="{max(64, len(lang_name) * 7 + 22)}" height="22" rx="11" fill="#111c30" stroke="#1e3a5f" stroke-width="1"/>
  <text x="{24 + max(64, len(lang_name) * 7 + 22) / 2:.1f}" y="127" text-anchor="middle" fill="#60a5fa" font-family="Segoe UI, Ubuntu, sans-serif" font-size="10.5" font-weight="600">{esc(lang_name)}</text>

  <text x="24" y="156" fill="#facc15" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11">★ <tspan fill="#cbd5e1">{stars}</tspan>   <tspan fill="#64748b">updated {esc(updated_str)}</tspan></text>

  <circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="#1e293b" stroke-width="5"/>
  <circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{esc(lang_color)}" stroke-width="5"
          stroke-dasharray="{dash:.1f} {rest:.1f}" stroke-linecap="round"
          transform="rotate(-90 {cx} {cy})"/>
  <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11" font-weight="700">{pct}%</text>
</svg>
"""


def get_starred_repos(user: dict) -> list[dict]:
    repos = [r for r in user.get("repositories", {}).get("nodes", []) if not r.get("isPrivate")]
    login_lower = user.get("login", USERNAME_DEFAULT).lower()
    non_profile = [r for r in repos if r.get("name", "").lower() != login_lower]
    pool = non_profile or repos
    starred = [r for r in pool if int(r.get("stargazerCount", 0)) > 0]
    if not starred:
        starred = pool[:2]
    starred.sort(key=lambda r: (int(r.get("stargazerCount", 0)), r.get("updatedAt", "")), reverse=True)
    return starred


def update_readme_projects(readme_path: Path, starred: list[dict], username: str) -> None:
    if not readme_path.exists():
        return
    text = readme_path.read_text(encoding="utf-8")
    start_marker = "<!-- PROJECTS:START -->"
    end_marker = "<!-- PROJECTS:END -->"
    if start_marker not in text or end_marker not in text:
        return

    lines = [
        f'<a href="https://github.com/{esc(username)}?tab=repositories">',
        '  <img src="./assets/projects-header.svg" alt="Starred Projects List" width="100%" />',
        "</a>",
        "<br />",
    ]
    for i in range(0, len(starred), 2):
        row_items = []
        for offset in range(2):
            idx = i + offset
            if idx >= len(starred):
                break
            repo = starred[idx]
            name = repo.get("name", "project")
            url = repo.get("url") or f"https://github.com/{username}/{name}"
            row_items.append(
                f'<a href="{esc(url)}"><img src="./assets/project-{idx}.svg" alt="{esc(name)}" width="49%" /></a>'
            )
        lines.append(" ".join(row_items))
        if i + 2 < len(starred):
            lines.append("<br />")

    replacement = f"{start_marker}\n" + "\n".join(lines) + f"\n{end_marker}"
    before = text.split(start_marker, 1)[0]
    after = text.split(end_marker, 1)[1]
    readme_path.write_text(before + replacement + after, encoding="utf-8")


def render_rocket_contrib(user: dict) -> str:
    width, height = 860, 232
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    # Keep up to 53 weeks
    weeks = weeks[-53:]
    num_weeks = len(weeks)

    cell = 11.5
    gap = 3.2
    step = cell + gap
    grid_w = num_weeks * step - gap
    start_x = (width - grid_w) / 2.0
    start_y = 22.0

    colors = {
        0: ("#141923", "#1e2634"),
        1: ("#0e4429", "#135a36"),
        2: ("#006d32", "#00873e"),
        3: ("#26a641", "#2fc44d"),
        4: ("#39d353", "#56e86e"),
    }

    # Base dark grid + track active cells per column
    base_cells_svg = []
    active_by_col: dict[int, list[tuple[int, float, float, int]]] = {}
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week.get("contributionDays", [])):
            x = start_x + w_idx * step
            y = start_y + d_idx * step
            base_cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.2" '
                f'fill="{colors[0][0]}" stroke="{colors[0][1]}" stroke-width="0.6"/>'
            )
            lvl = LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0)
            if lvl > 0:
                active_by_col.setdefault(w_idx, []).append((d_idx, x, y, lvl))

    active_col_indices = sorted(active_by_col.keys())
    if not active_col_indices:
        active_col_indices = list(range(4, num_weeks, 4))
        for w_idx in active_col_indices:
            x = start_x + w_idx * step
            y = start_y + 3 * step
            active_by_col[w_idx] = [(3, x, y, 3)]

    # Pick up to 16 target columns evenly across active weeks
    max_targets = 16
    if len(active_col_indices) > max_targets:
        target_cols = [
            active_col_indices[int(i * (len(active_col_indices) - 1) / (max_targets - 1))]
            for i in range(max_targets)
        ]
    else:
        target_cols = active_col_indices

    total_dur = 16.0
    slot_dur = (total_dur - 1.2) / len(target_cols)  # leave 1.2s at end to reset & return

    # Build rocket keyframe timeline: move to col_x, hold while firing, then move to next
    rk_times = []
    rk_vals = []
    target_timing: dict[int, tuple[float, float, float]] = {}  # col -> (t_fire, t_end_shot, top_cy)

    first_x = round(start_x + target_cols[0] * step + cell / 2.0, 1)
    for k, w_idx in enumerate(target_cols):
        col_cx = round(start_x + w_idx * step + cell / 2.0, 1)
        t_start = k * slot_dur
        t_arrive = t_start + slot_dur * 0.30
        t_leave = t_start + slot_dur * 0.90
        rk_times.append(f"{t_arrive / total_dur:.4f}")
        rk_vals.append(f"{col_cx} 166")
        rk_times.append(f"{t_leave / total_dur:.4f}")
        rk_vals.append(f"{col_cx} 166")

        top_y = min(item[2] for item in active_by_col[w_idx]) + cell / 2.0
        target_timing[w_idx] = (t_arrive, t_leave, top_y)

    # Start at first_x at t=0, return to first_x at t=1
    rk_times = ["0"] + rk_times + ["0.985", "1"]
    rk_vals = [f"{first_x} 166"] + rk_vals + [f"{first_x} 166", f"{first_x} 166"]

    # Render active green cells (blasted when bullet hits them!) + impact flashes + straight-up bullets
    active_cells_svg = []
    bullets_svg = []
    flashes_svg = []

    for w_idx, items in active_by_col.items():
        col_cx = round(start_x + w_idx * step + cell / 2.0, 1)
        shot_info = target_timing.get(w_idx)

        for d_idx, x, y, lvl in items:
            fill, stroke = colors[lvl]
            cell_cy = y + cell / 2.0
            if shot_info is not None:
                t_fire, t_end_shot, top_cy = shot_info
                travel_dist = max(1.0, 154.0 - top_cy)
                frac_dist = max(0.0, min(1.0, (154.0 - cell_cy) / travel_dist))
                t_hit = t_fire + (t_end_shot - t_fire) * frac_dist
                kt_hit = max(0.002, min(0.92, t_hit / total_dur))
                kt_before = max(0.001, kt_hit - 0.003)

                active_cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.2" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6">'
                    f'<animate attributeName="opacity" values="1;1;0;0;1" '
                    f'keyTimes="0;{kt_before:.4f};{kt_hit:.4f};0.955;1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
                kt_flash_end = min(0.95, kt_hit + 0.018)
                flashes_svg.append(
                    f'<circle cx="{col_cx}" cy="{cell_cy:.1f}" r="2" fill="#86efac" opacity="0">'
                    f'<animate attributeName="r" values="2;2;9;2" keyTimes="0;{kt_before:.4f};{kt_flash_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;0.95;0;0" keyTimes="0;{kt_before:.4f};{kt_hit:.4f};{kt_flash_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
            else:
                active_cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.2" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"/>'
                )

        if shot_info is not None:
            t_fire, t_end_shot, top_cy = shot_info
            kt0 = max(0.001, t_fire / total_dur)
            kt_start_vis = min(0.94, kt0 + 0.002)
            kt_end = min(0.95, t_end_shot / total_dur)
            kt_hide = min(0.955, kt_end + 0.002)
            bullets_svg.append(
                f'<rect x="{col_cx - 1.8:.1f}" y="152" width="3.6" height="10" rx="1.8" fill="#4ade80" opacity="0" filter="url(#rocket-glow)">'
                f'<animate attributeName="y" values="152;152;{top_cy - 4:.1f};{top_cy - 4:.1f}" '
                f'keyTimes="0;{kt0:.4f};{kt_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{kt0:.4f};{kt_start_vis:.4f};{kt_end:.4f};{kt_hide:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                f'</rect>'
            )

    # Twinkling starfield
    stars_rng = random.Random(42)
    stars_svg = []
    for i in range(28):
        sx = stars_rng.randint(18, width - 18)
        sy = stars_rng.randint(12, height - 12)
        sr = stars_rng.choice([0.9, 1.2, 1.5])
        dur = 2.0 + (i % 4) * 0.9
        stars_svg.append(
            f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#94a3b8" opacity="0.35">'
            f'<animate attributeName="opacity" values="0.15;0.75;0.15" dur="{dur:.1f}s" '
            f'begin="{(i * 0.3) % 2:.1f}s" repeatCount="indefinite"/></circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Animated rocket contribution calendar">
  <defs>
    <linearGradient id="rk-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070a12"/>
      <stop offset="50%" stop-color="#0a0f1a"/>
      <stop offset="100%" stop-color="#070b13"/>
    </linearGradient>
    <linearGradient id="ship-body" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="55%" stop-color="#2563eb"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
    <filter id="rocket-glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="url(#rk-bg)" stroke="#1e293b" stroke-width="1"/>
  {''.join(stars_svg)}
  {''.join(base_cells_svg)}
  {''.join(active_cells_svg)}
  {''.join(flashes_svg)}
  {''.join(bullets_svg)}

  <g transform="translate({first_x} 166)">
    <animateTransform attributeName="transform" type="translate" values="{';'.join(rk_vals)}" keyTimes="{';'.join(rk_times)}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>
    <!-- Thruster flame -->
    <polygon points="-4,16 0,27 4,16" fill="#f97316">
      <animate attributeName="points" values="-4,16 0,28 4,16;-3,16 0,23 3,16;-4,16 0,28 4,16" dur="0.22s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="-2,16 0,23 2,16" fill="#fde047"/>
    <!-- Rocket wings & hull -->
    <polygon points="-13,17 -4,4 -4,14" fill="#1d4ed8"/>
    <polygon points="13,17 4,4 4,14" fill="#1d4ed8"/>
    <polygon points="0,-12 -7,14 0,10 7,14" fill="url(#ship-body)" filter="url(#rocket-glow)"/>
    <circle cx="0" cy="2" r="2.2" fill="#e0f2fe"/>
  </g>
</svg>
"""


def render_profile_signal(user: dict) -> str:
    width, height = 860, 198
    repos = [r for r in user.get("repositories", {}).get("nodes", []) if not r.get("isPrivate")]
    stars = sum(int(r.get("stargazerCount", 0)) for r in repos)
    contribs = int(user["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    repo_count = int(user.get("repositories", {}).get("totalCount", len(repos)))
    followers = int(user.get("followers", {}).get("totalCount", 0))

    metrics = [
        ("Stars", stars, "#60a5fa", min(100, max(8, stars * 10))),
        ("Contributions", contribs, "#22d3ee", min(100, max(12, int(contribs / 5)))),
        ("Repos", repo_count, "#c084fc", min(100, max(10, repo_count * 3))),
        ("Followers", followers, "#4ade80", min(100, max(6, followers * 10))),
    ]

    tiles = []
    for idx, (label, val, color, bar_pct) in enumerate(metrics):
        tx = 32 + idx * 201
        ty = 82
        tw, th = 186, 86
        track_w = 154
        fill_w = max(8, int(track_w * bar_pct / 100))
        tiles.append(f"""
  <g>
    <rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="#0b1322" fill-opacity="0.85" stroke="#334155" stroke-opacity="0.65" stroke-width="1"/>
    <text x="{tx + 16}" y="{ty + 24}" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11">{esc(label)}</text>
    <text x="{tx + 16}" y="{ty + 56}" fill="{color}" font-family="Segoe UI, Ubuntu, sans-serif" font-size="24" font-weight="800">{val}</text>
    <rect x="{tx + 16}" y="{ty + 68}" width="{track_w}" height="4" rx="2" fill="#1e293b"/>
    <rect x="{tx + 16}" y="{ty + 68}" width="{fill_w}" height="4" rx="2" fill="{color}"/>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Profile signal stats">
  {card_shell_defs("sig")}
  {card_shell_rects("sig", width, height)}

  <circle cx="826" cy="28" r="3" fill="#38bdf8"/>
  <text x="34" y="48" fill="#f8fafc" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" font-weight="800">Profile Signal</text>
  <text x="34" y="68" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">Live GitHub stats • Updated daily</text>

  {''.join(tiles)}
</svg>
"""


def render_footer_card(username: str) -> str:
    width, height = 860, 88
    login = username.lower()
    bx, by, bw, bh = 342, 24, 176, 40

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="GitHub profile link">
  {card_shell_defs("ftr")}
  {card_shell_rects("ftr", width, height)}

  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="20" fill="#0f172a" stroke="#94a3b8" stroke-opacity="0.7" stroke-width="1.2"/>
  <circle cx="{bx + 24}" cy="{by + 20}" r="10" fill="#1e293b"/>
  <path d="M{bx + 24} {by + 13}a7 7 0 0 0-2.2 13.6c.35.06.48-.15.48-.34v-1.2c-1.96.42-2.37-.94-2.37-.94-.32-.81-.78-1.03-.78-1.03-.64-.43.05-.42.05-.42.7.05 1.08.72 1.08.72.63 1.08 1.65.77 2.05.59.06-.46.25-.77.45-.95-1.56-.18-3.2-.78-3.2-3.48 0-.77.27-1.4.72-1.89-.07-.18-.31-.89.07-1.86 0 0 .59-.19 1.93.72a6.7 6.7 0 0 1 3.52 0c1.34-.91 1.93-.72 1.93-.72.38.97.14 1.68.07 1.86.45.49.72 1.12.72 1.89 0 2.71-1.65 3.3-3.22 3.47.25.22.48.65.48 1.31v1.94c0 .19.13.41.49.34A7 7 0 0 0 {bx + 24} {by + 13}z" fill="#e2e8f0"/>
  <text x="{bx + 44}" y="{by + 17}" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="9.5">GitHub</text>
  <text x="{bx + 44}" y="{by + 31}" fill="#f8fafc" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11.5" font-weight="700">@{esc(login)}</text>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVGs")
    parser.add_argument("--username", default=os.getenv("GITHUB_USERNAME", USERNAME_DEFAULT))
    parser.add_argument("--subtitle", default=os.getenv("PROFILE_SUBTITLE", SUBTITLE_DEFAULT))
    parser.add_argument("--out-dir", default="assets")
    parser.add_argument("--sample", action="store_true", help="Use offline sample data for local preview")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN", "").strip()
    if args.sample or not token:
        if not args.sample and not token:
            print("GITHUB_TOKEN not set; falling back to sample data.")
        user = sample_data(args.username)
        avatar_uri = None
    else:
        user = fetch_github_data(args.username, token)
        avatar_uri = fetch_avatar_data_uri(user.get("avatarUrl", ""))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale individual project SVGs before regenerating
    for old_file in out_dir.glob("project-*.svg"):
        old_file.unlink()

    starred = get_starred_repos(user)
    outputs = {
        "header-card.svg": render_header_card(user, args.subtitle, avatar_uri),
        "projects-header.svg": render_projects_header(len(starred)),
        "rocket-contrib.svg": render_rocket_contrib(user),
        "profile-signal.svg": render_profile_signal(user),
        "footer-card.svg": render_footer_card(args.username),
    }
    for idx, repo in enumerate(starred):
        outputs[f"project-{idx}.svg"] = render_single_project_card(repo, idx)

    for filename, content in outputs.items():
        (out_dir / filename).write_text(content, encoding="utf-8")
        print(f"Generated {out_dir / filename}")

    update_readme_projects(Path("README.md"), starred, args.username)


if __name__ == "__main__":
    main()
