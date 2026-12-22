# Changelog

## 0.1.0

- First recompilation of J.League Jikkyou Winning Eleven 2001 (SLPM-86835).
- RecompLauncher support. Under the launcher, saves and settings are kept in `recompdata` instead of beside the program.
- Original window and desktop icon. The artwork does not use official cover art or league marks.
- English handbook in `docs/` for playing, building from a legal dump, packaging, and continuing the port.
- The release workflow runs once on `main`. Publish creates or updates `v<version>` from `VERSION` and adds each package that is ready. Earlier releases stay published.
- `recomplauncher.json` names the GitHub repository `munirmardinli/winning-eleven-2001-recomp`.
- The GitHub release is `WinningEleven2001Recomp-v0.1.0-linux-x86_64.AppImage` with a SHA-256 file. The builder image is `ghcr.io/munirmardinli/winning-eleven-2001-recomp:linux-builder`.
- GitHub builds that Linux download without a disc. The package carries the translator and the compiler. The first start builds the game on the player's computer from their own cue. The translator is built with GCC on Ubuntu 22.04. BIOS profile files and memory-card test fixtures in the translator sources stay in the package; a retail BIOS dump and a player save do not.
