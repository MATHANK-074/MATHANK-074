# MATHANKUMAR K — GitHub Profile Setup

## What this setup does

`.github/workflows/profile.yml` runs `Platane/snk/svg-only@v3` using your real GitHub contribution calendar (`GITHUB_TOKEN`) and commits:

- `dist/github-contribution-grid-snake.svg` (light mode)
- `dist/github-contribution-grid-snake-dark.svg` (dark mode)

## Schedule & Manual Run

The workflow runs:
- Automatically every day at `18:00 UTC`
- Manually anytime from **Actions → Generate Contribution Snake → Run workflow**
- Automatically when `.github/workflows/profile.yml` is pushed to `main`
