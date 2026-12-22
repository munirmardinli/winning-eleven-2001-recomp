# Changelog

## 0.1.0

- First recompilation of J.League Jikkyou Winning Eleven 2001 (SLPM-86835).
- RecompLauncher support. Under the launcher, saves and settings are kept in `recompdata` instead of beside the program.
- Original window, Dock, and desktop icon. The artwork does not use official cover art or league marks.
- English handbook in `docs/` for playing, building from a legal dump, packaging, and continuing the port.
- Release workflow checks the tag, builds only when the builder's own disc is present, and publishes archives with SHA-256 files.
- `recomplauncher.json` names the GitHub repository `munirmardinli/winning-eleven-2001-recomp`.
- Linux x86-64 is built with `./build-docker.sh`. The GitHub release is published from the archives in `dist/`.
