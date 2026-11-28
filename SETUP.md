# MATHANKUMAR K — Space Rocket GitHub Profile

## What this setup does

`scripts/generate_profile.py` queries the GitHub GraphQL API using `GITHUB_TOKEN` and renders your real 53-week contribution calendar into `./assets/rocket-contrib.svg` with a subtle space rocket animation.

## Workflow

`.github/workflows/profile.yml` runs:
- Automatically every day at `18:00 UTC`
- Manually via **Actions → Update Space Rocket Contribution Graph → Run workflow**
- Automatically when `scripts/generate_profile.py` or `.github/workflows/profile.yml` is pushed to `main`
