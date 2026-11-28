# MATHANKUMAR K — GitHub Profile Setup

## What this setup does

1. **Real 3D Contribution Graph (`yoshi389111/github-profile-3d-contrib`):**
   Generates `./profile-3d-contrib/profile-green-animate.svg` daily from your real GitHub contribution calendar.
2. **Developer Activity Monitor (`scripts/generate_profile.py`):**
   Queries the GitHub GraphQL API using `GITHUB_TOKEN` and renders `./assets/activity-monitor.svg` with your real 53-week contribution calendar and a minimal spacecraft animation.

## Workflow

`.github/workflows/profile.yml` runs:
- Automatically every day at `18:00 UTC`
- Manually via **Actions → Update GitHub Profile Activity → Run workflow**
- Automatically when `scripts/generate_profile.py` or `.github/workflows/profile.yml` is updated
