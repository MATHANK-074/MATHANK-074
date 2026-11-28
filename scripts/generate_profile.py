#!/usr/bin/env python3
"""Generate a minimal Developer Activity Monitor SVG from real GitHub contributions."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path

USERNAME_DEFAULT = "MATHANK-074"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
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


def fetch_calendar(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mathank-activity-monitor",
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
    return user["contributionsCollection"]["contributionCalendar"]


def sample_calendar() -> dict:
    rng = random.Random(74)
    today = dt.date.today()
    start = today - dt.timedelta(days=52 * 7 + today.weekday() + 1)
    weeks = []
    total = 0
    for w in range(53):
        days = []
        for d in range(7):
            cur = start + dt.timedelta(days=w * 7 + d)
            if cur > today:
                continue
            prob = 0.38 if w >= 38 else 0.18
            if rng.random() < prob:
                cnt = rng.choice([1, 2, 4, 6])
                lvl = "FIRST_QUARTILE" if cnt == 1 else "SECOND_QUARTILE" if cnt == 2 else "THIRD_QUARTILE" if cnt == 4 else "FOURTH_QUARTILE"
            else:
                cnt = 0
                lvl = "NONE"
            total += cnt
            days.append({"date": cur.isoformat(), "contributionCount": cnt, "contributionLevel": lvl})
        if days:
            weeks.append({"contributionDays": days})
    return {"totalContributions": total, "weeks": weeks}


def render_activity_monitor(calendar: dict, username: str) -> str:
    width, height = 840, 212
    weeks = calendar.get("weeks", [])[-53:]
    total_contribs = int(calendar.get("totalContributions", 0))
    num_weeks = max(1, len(weeks))

    cell = 11.0
    gap = 3.0
    step = cell + gap
    grid_w = num_weeks * step - gap
    start_x = (width - grid_w) / 2.0
    start_y = 54.0

    # Restrained GitHub-dark palette with subtle green intensity
    palette = {
        0: ("#161b22", "#21262d"),
        1: ("#0e4429", "#134e30"),
        2: ("#006d32", "#007d39"),
        3: ("#26a641", "#2db64a"),
        4: ("#39d353", "#4be065"),
    }

    cells_svg = []
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week.get("contributionDays", [])):
            lvl = LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0)
            fill, stroke = palette[lvl]
            x = start_x + w_idx * step
            y = start_y + d_idx * step
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"/>'
            )

    # Subtle minimal rocket gliding along the bottom track (visual only, does not alter data)
    track_left = round(start_x + 12, 1)
    track_right = round(start_x + grid_w - 12, 1)
    track_y = 176.0
    stars_rng = random.Random(19)
    stars_svg = []
    for i in range(16):
        sx = stars_rng.randint(int(start_x), int(start_x + grid_w))
        sy = stars_rng.randint(162, 194)
        dur = 3.0 + (i % 4) * 0.8
        stars_svg.append(
            f'<circle cx="{sx}" cy="{sy}" r="0.9" fill="#6e7681" opacity="0.25">'
            f'<animate attributeName="opacity" values="0.15;0.55;0.15" dur="{dur:.1f}s" '
            f'begin="{(i * 0.4) % 2.4:.1f}s" repeatCount="indefinite"/></circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Developer Activity Monitor">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="#0d1117" stroke="#30363d" stroke-width="1"/>

  <text x="{start_x:.1f}" y="28" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="0.8">GITHUB ACTIVITY // {username.upper()}</text>
  <text x="{start_x + grid_w:.1f}" y="28" text-anchor="end" fill="#c9d1d9" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">{total_contribs} contributions (last 12 months)</text>
  <line x1="{start_x:.1f}" y1="39" x2="{start_x + grid_w:.1f}" y2="39" stroke="#21262d" stroke-width="1"/>

  {''.join(cells_svg)}

  <line x1="{start_x:.1f}" y1="{track_y:.1f}" x2="{start_x + grid_w:.1f}" y2="{track_y:.1f}" stroke="#21262d" stroke-width="1" stroke-dasharray="3 4"/>
  {''.join(stars_svg)}

  <!-- Subtle minimal spacecraft gliding horizontally -->
  <g transform="translate({track_left} {track_y:.1f})">
    <animateTransform attributeName="transform" type="translate"
      values="{track_left} {track_y:.1f};{track_right} {track_y:.1f};{track_left} {track_y:.1f}"
      dur="28s" repeatCount="indefinite"/>
    <!-- Minimal thruster glow -->
    <line x1="-14" y1="0" x2="-7" y2="0" stroke="#58a6ff" stroke-width="1.4" stroke-linecap="round" opacity="0.65">
      <animate attributeName="x1" values="-16;-11;-16" dur="0.45s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.35;0.8;0.35" dur="0.45s" repeatCount="indefinite"/>
    </line>
    <!-- Minimal geometric rocket silhouette -->
    <polygon points="9,0 -5,-4.5 -2.5,0 -5,4.5" fill="#c9d1d9"/>
    <circle cx="2" cy="0" r="1.2" fill="#58a6ff"/>
  </g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Developer Activity Monitor SVG")
    parser.add_argument("--username", default=os.getenv("GITHUB_USERNAME", USERNAME_DEFAULT))
    parser.add_argument("--out", default="assets/activity-monitor.svg")
    parser.add_argument("--sample", action="store_true")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN", "").strip()
    if args.sample or not token:
        calendar = sample_calendar()
    else:
        calendar = fetch_calendar(args.username, token)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_activity_monitor(calendar, args.username), encoding="utf-8")
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
