# MATHANKUMAR K — Animated GitHub Profile

## What this package does

This profile uses a zero-dependency Python generator (`scripts/generate_profile.py`) and a daily **GitHub Actions** workflow (`.github/workflows/profile.yml`) to fetch your **real** GitHub stats, repositories, and contribution calendar, and render 5 matching dark-glassmorphic SVGs into `assets/`:

- `assets/header-card.svg` — Profile header, avatar, top languages, and total stars
- `assets/projects-card.svg` — `PROJECTS.LIST` featuring your latest repositories and language rings
- `assets/rocket-contrib.svg` — Your real 52-week contribution grid with an animated rocket firing plasma pellets
- `assets/profile-signal.svg` — Live Stars, Contributions, Repos, and Followers
- `assets/footer-card.svg` — Glowing `@mathank-074` profile link

## Install

Push these files to your profile repository (`MATHANK-074/MATHANK-074`):

```text
MATHANK-074/MATHANK-074
├── README.md
├── assets/
│   ├── header-card.svg
│   ├── projects-card.svg
│   ├── rocket-contrib.svg
│   ├── profile-signal.svg
│   └── footer-card.svg
├── scripts/
│   └── generate_profile.py
└── .github/
    └── workflows/
        └── profile.yml
```

Then:

1. Commit and push to `main`.
2. Open your repository on GitHub → **Actions**.
3. Select **Update Animated GitHub Profile** → **Run workflow**.
4. Once it finishes, refresh your GitHub profile page (`https://github.com/MATHANK-074`).
5. From then on, it updates automatically **every day at 18:00 UTC**.

## Customization

Edit `PROFILE_SUBTITLE` in `.github/workflows/profile.yml` if you want to change the subtitle line under your name.
