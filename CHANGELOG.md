# Changelog

## 0.1.0

- First recompilation of J.League Jikkyou Winning Eleven 2001 (SLPM-86835).
- RecompLauncher support. Under the launcher, saves and settings are kept in `recompdata` instead of beside the program.
- Original window, Dock, and desktop icon. The artwork does not use official cover art or league marks.
- English handbook in `docs/` for playing, building from a legal dump, packaging, and continuing the port.
- The release workflow runs once on `main`. Publish starts in that run and does not wait for a tag. The macOS zip and the Linux AppImage are built when the runner has the disc.
- `recomplauncher.json` names the GitHub repository `munirmardinli/winning-eleven-2001-recomp`.
- The GitHub release is `WinningEleven2001Recomp-v0.1.0-macos-arm64.zip` and `WinningEleven2001Recomp-v0.1.0-linux-x86_64.AppImage`, each with a SHA-256 file. The builder image is `ghcr.io/munirmardinli/winning-eleven-2001-recomp:linux-builder`.
