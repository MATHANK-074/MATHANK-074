#!/usr/bin/env python3
"""Generate a minimal Space Rocket Contribution SVG from real GitHub activity."""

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
            "User-Agent": "mathank-space-rocket",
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
            prob = 0.40 if w >= 38 else 0.18
            if rng.random() < prob:
                cnt = rng.choice([1, 2, 4, 6])
                lvl = (
                    "FIRST_QUARTILE"
                    if cnt == 1
                    else "SECOND_QUARTILE"
                    if cnt == 2
                    else "THIRD_QUARTILE"
                    if cnt == 4
                    else "FOURTH_QUARTILE"
                )
            else:
                cnt = 0
                lvl = "NONE"
            total += cnt
            days.append({"date": cur.isoformat(), "contributionCount": cnt, "contributionLevel": lvl})
        if days:
            weeks.append({"contributionDays": days})
    return {"totalContributions": total, "weeks": weeks}


def render_rocket_contrib(calendar: dict, username: str) -> str:
    width, height = 840, 232
    weeks = calendar.get("weeks", [])[-53:]
    total_contribs = int(calendar.get("totalContributions", 0))
    num_weeks = max(1, len(weeks))

    cell = 11.0
    gap = 3.0
    step = cell + gap
    grid_w = num_weeks * step - gap
    start_x = (width - grid_w) / 2.0
    start_y = 44.0

    palette = {
        0: ("#161b22", "#21262d"),
        1: ("#0e4429", "#134e30"),
        2: ("#006d32", "#007d39"),
        3: ("#26a641", "#2db64a"),
        4: ("#39d353", "#4be065"),
    }

    base_cells_svg = []
    active_by_col: dict[int, list[tuple[int, float, float, int]]] = {}
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week.get("contributionDays", [])):
            x = start_x + w_idx * step
            y = start_y + d_idx * step
            base_cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                f'fill="{palette[0][0]}" stroke="{palette[0][1]}" stroke-width="0.6"/>'
            )
            lvl = LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0)
            if lvl > 0:
                active_by_col.setdefault(w_idx, []).append((d_idx, x, y, lvl))

    active_col_indices = sorted(active_by_col.keys())
    if not active_col_indices:
        active_col_indices = list(range(4, num_weeks, 5))
        for w_idx in active_col_indices:
            x = start_x + w_idx * step
            y = start_y + 3 * step
            active_by_col[w_idx] = [(3, x, y, 3)]

    max_targets = 14
    if len(active_col_indices) > max_targets:
        target_cols = [
            active_col_indices[int(i * (len(active_col_indices) - 1) / (max_targets - 1))]
            for i in range(max_targets)
        ]
    else:
        target_cols = active_col_indices

    total_dur = 16.0
    slot_dur = (total_dur - 1.2) / len(target_cols)

    rk_times = []
    rk_vals = []
    target_timing: dict[int, tuple[float, float, float]] = {}

    first_x = round(start_x + target_cols[0] * step + cell / 2.0, 1)
    rocket_y = 178.0
    muzzle_y = 164.0

    for k, w_idx in enumerate(target_cols):
        col_cx = round(start_x + w_idx * step + cell / 2.0, 1)
        t_start = k * slot_dur
        t_arrive = t_start + slot_dur * 0.30
        t_leave = t_start + slot_dur * 0.90
        rk_times.append(f"{t_arrive / total_dur:.4f}")
        rk_vals.append(f"{col_cx} {rocket_y:.0f}")
        rk_times.append(f"{t_leave / total_dur:.4f}")
        rk_vals.append(f"{col_cx} {rocket_y:.0f}")

        top_y = min(item[2] for item in active_by_col[w_idx]) + cell / 2.0
        target_timing[w_idx] = (t_arrive, t_leave, top_y)

    rk_times = ["0"] + rk_times + ["0.985", "1"]
    rk_vals = [f"{first_x} {rocket_y:.0f}"] + rk_vals + [f"{first_x} {rocket_y:.0f}", f"{first_x} {rocket_y:.0f}"]

    active_cells_svg = []
    bullets_svg = []
    flashes_svg = []

    for w_idx, items in active_by_col.items():
        col_cx = round(start_x + w_idx * step + cell / 2.0, 1)
        shot_info = target_timing.get(w_idx)

        for d_idx, x, y, lvl in items:
            fill, stroke = palette[lvl]
            cell_cy = y + cell / 2.0
            if shot_info is not None:
                t_fire, t_end_shot, top_cy = shot_info
                travel_dist = max(1.0, muzzle_y - top_cy)
                frac_dist = max(0.0, min(1.0, (muzzle_y - cell_cy) / travel_dist))
                t_hit = t_fire + (t_end_shot - t_fire) * frac_dist
                kt_hit = max(0.002, min(0.92, t_hit / total_dur))
                kt_before = max(0.001, kt_hit - 0.003)

                active_cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6">'
                    f'<animate attributeName="opacity" values="1;1;0;0;1" '
                    f'keyTimes="0;{kt_before:.4f};{kt_hit:.4f};0.955;1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
                kt_flash_end = min(0.95, kt_hit + 0.016)
                flashes_svg.append(
                    f'<circle cx="{col_cx}" cy="{cell_cy:.1f}" r="2" fill="#86efac" opacity="0">'
                    f'<animate attributeName="r" values="2;2;7.5;2" keyTimes="0;{kt_before:.4f};{kt_flash_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;0.85;0;0" keyTimes="0;{kt_before:.4f};{kt_hit:.4f};{kt_flash_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
            else:
                active_cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"/>'
                )

        if shot_info is not None:
            t_fire, t_end_shot, top_cy = shot_info
            kt0 = max(0.001, t_fire / total_dur)
            kt_vis = min(0.94, kt0 + 0.002)
            kt_end = min(0.95, t_end_shot / total_dur)
            kt_hide = min(0.955, kt_end + 0.002)
            bullets_svg.append(
                f'<rect x="{col_cx - 1.3:.1f}" y="{muzzle_y:.0f}" width="2.6" height="8" rx="1.3" fill="#4ade80" opacity="0">'
                f'<animate attributeName="y" values="{muzzle_y:.0f};{muzzle_y:.0f};{top_cy - 3:.1f};{top_cy - 3:.1f}" '
                f'keyTimes="0;{kt0:.4f};{kt_end:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;0.95;0.95;0;0" '
                f'keyTimes="0;{kt0:.4f};{kt_vis:.4f};{kt_end:.4f};{kt_hide:.4f};1" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
                f'</rect>'
            )

    stars_rng = random.Random(21)
    stars_svg = []
    for i in range(20):
        sx = stars_rng.randint(int(start_x), int(start_x + grid_w))
        sy = stars_rng.randint(14, height - 14)
        dur = 2.6 + (i % 4) * 0.7
        stars_svg.append(
            f'<circle cx="{sx}" cy="{sy}" r="0.9" fill="#6e7681" opacity="0.25">'
            f'<animate attributeName="opacity" values="0.15;0.6;0.15" dur="{dur:.1f}s" '
            f'begin="{(i * 0.35) % 2.1:.1f}s" repeatCount="indefinite"/></circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Space Rocket Contribution Activity">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="#0d1117" stroke="#30363d" stroke-width="1"/>
  <text x="{start_x:.1f}" y="25" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">contributions — {username.lower()}</text>
  <text x="{start_x + grid_w:.1f}" y="25" text-anchor="end" fill="#c9d1d9" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">{total_contribs} in the last year</text>
  <line x1="{start_x:.1f}" y1="34" x2="{start_x + grid_w:.1f}" y2="34" stroke="#21262d" stroke-width="1"/>

  {''.join(stars_svg)}
  {''.join(base_cells_svg)}
  {''.join(active_cells_svg)}
  {''.join(flashes_svg)}
  {''.join(bullets_svg)}

  <g transform="translate({first_x} {rocket_y:.0f})">
    <animateTransform attributeName="transform" type="translate" values="{';'.join(rk_vals)}" keyTimes="{';'.join(rk_times)}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>
    <polygon points="-3,12 0,21 3,12" fill="#f97316" opacity="0.85">
      <animate attributeName="points" values="-3,12 0,22 3,12;-2.2,12 0,18 2.2,12;-3,12 0,22 3,12" dur="0.24s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="-1.5,12 0,18 1.5,12" fill="#fde047"/>
    <polygon points="-10,13 -3,3 -3,11" fill="#1f6feb"/>
    <polygon points="10,13 3,3 3,11" fill="#1f6feb"/>
    <polygon points="0,-10 -5.5,11 0,8 5.5,11" fill="#c9d1d9"/>
    <circle cx="0" cy="1" r="1.6" fill="#58a6ff"/>
  </g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Space Rocket Contribution SVG")
    parser.add_argument("--username", default=os.getenv("GITHUB_USERNAME", USERNAME_DEFAULT))
    parser.add_argument("--out", default="assets/rocket-contrib.svg")
    parser.add_argument("--sample", action="store_true")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN", "").strip()
    calendar = sample_calendar() if (args.sample or not token) else fetch_calendar(args.username, token)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_rocket_contrib(calendar, args.username), encoding="utf-8")
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
