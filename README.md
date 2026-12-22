# J.League Jikkyou Winning Eleven 2001

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

Native recompilation of the Japan PlayStation release **SLPM-86835**, built with [PSXRecomp](https://github.com/RetroPortingToolKit/psxrecomp).

![Icon](assets/icon.png)

The handbook is in [docs/README.md](docs/README.md): playing, building from your own disc, packaging, RecompLauncher, the icon, and how to continue the port. The documentation is in English, the same language as RecompLauncher and PSXRecomp.

## How to play

You need your own copy of *J.League Jikkyou Winning Eleven 2001* (Japan). The release does not include the disc, extracted game files, or a retail BIOS. OpenBIOS is bundled.

Accepted copies: BIN/CUE (pick the `.cue`, with every track beside it), CHD, or ISO. For the disc music, BIN/CUE or a complete CHD is the safe choice.

With RecompLauncher, install a release and choose that copy. Play starts the game directly.

Without the launcher, start `WinningEleven2001Recomp` and choose the disc in its own launcher, or:

```sh
./WinningEleven2001Recomp --disc "/path/to/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
```

`--disc=path` as a single argument does not work.

Saves and settings stay next to the program, except under RecompLauncher, which keeps them in its data folder. The usual folder is `recompdata` beside the install.

## Build

Generation needs your own disc. Do not commit the dump or the generated C.

```sh
git submodule update --init --recursive
python3 psxrecomp/tools/title.py build --project-root . --mode release --disc "/path/to/your.cue"
python3 packaging/package_release.py --build-dir build/release
```

Or build, package, and check in one step:

```sh
python3 tools/release.py --disc "/path/to/your.cue"
```

The release workflow builds the Linux builder image, deploys it to GitHub Packages, and starts publish in the same run on `main`. The player release is the versioned macOS zip and the Linux AppImage. See [docs/RELEASING.md](docs/RELEASING.md).

Player releases are macOS and Linux. Build Linux with `./build-docker.sh`. See [docs/BUILDING.md](docs/BUILDING.md).

`patches/recomplauncher-data-paths.patch` is applied on configure when it is missing. Only when `RECOMPLAUNCHER_DATA` is set, settings, saves, mods, caches, and logs are written there. A start without that variable keeps the usual folders next to the program.
