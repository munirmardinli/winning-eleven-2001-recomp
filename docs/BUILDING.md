# Building from source

The build needs your own disc. The repository does not contain the game, and the build does not put the disc into Git.

The result is a native program for the system you build on. A macOS build does not produce a Linux program. Linux is built with Docker, from the script in the project root.

## Get the source

The project uses two submodules:

- `psxrecomp` — recompiler and runtime
- `recomp-ui` — the game's launcher

Once a remote exists:

```sh
git clone --recurse-submodules <repository-url>
cd fifa
git submodule update --init --recursive
```

Without the recursive checkout, `psxrecomp/external/shared-cores` and the launcher are missing. Configure then fails.

This working copy has no remote yet. If you already have the folder, only check the submodules.

## Tools

Python 3.11 or newer, CMake 3.20 or newer, Ninja, and a C/C++ compiler. The Linux image uses Ubuntu 24.04, because the build scripts need `tomllib`.

**macOS**

```sh
xcode-select --install
brew install cmake ninja python
```

**Linux, Debian or Ubuntu**

```sh
sudo apt install build-essential cmake ninja-build python3 pkg-config
```

More packages may be required if SDL3 is not already on the system. PSXRecomp downloads a pinned SDL3 when the system does not provide a suitable one. Details are in `psxrecomp/docs/BUILDING.md`.

**Linux, in Docker**

Docker builds the Linux x86-64 program even when this machine is a Mac. The image contains the compiler only. Your disc is mounted read-only for the build and is not copied into the image. The same image is built on GitHub and deployed as `ghcr.io/munirmardinli/winning-eleven-2001-recomp:linux-builder`.

```sh
./build-docker.sh
./build-docker.sh "/path/to/your.cue"
```

The script writes the Linux archives into `dist/`. Add `--publish` to upload the archives already in `dist/` to the GitHub release.

## Prepare the disc

Keep your own image outside Git. The local developer copy lives under `disc/`. That folder is ignored.

BIN/CUE: leave the cue and all eight tracks in the same folder.

The build only reads the disc. It does not modify it.

`game.toml` may contain a developer path. The packaging script removes the `disc = ...` line from the shipped `game.toml`, so a release does not remember someone else's path.

## Build

From the project root, with the path to your own cue:

```sh
python3 psxrecomp/tools/title.py build --project-root . --mode release --disc "disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
```

The command:

1. Generates C from the disc boot program into `build/generated/game/`.
2. Configures CMake in `build/release`.
3. Builds `WinningEleven2001Recomp`.

The first build takes a while. Later runs are shorter if `build/` stays in place.

`title.toml` sets `bios_stems = ["OpenBIOS"]`. The release links OpenBIOS. A retail BIOS is not required for this player build and is never packaged.

Only if you want to compile the retail path yourself do you need your own `SCPH-1001`. That is a developer step, not part of the release:

```sh
python3 psxrecomp/tools/title.py build --project-root . --mode release \
  --disc "disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue" \
  --bios "/path/to/your/SCPH1001.BIN"
```

## If the build asks for a retail BIOS

An old CMake cache can keep `PSXRECOMP_BIOS_STEMS` at `OpenBIOS;SCPH1001` even though `title.toml` names only OpenBIOS. Delete the release folder and build again:

```sh
rm -rf build/release
python3 psxrecomp/tools/title.py build --project-root . --mode release --disc "disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
```

`build/generated/game` can stay. The next run regenerates anything that is missing.

## Start after the build

```sh
./build/release/WinningEleven2001Recomp --disc "disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
```

With no arguments, the game's launcher opens.

The window icon is `build/release/assets/psxrecomp.png`. If that file is missing, the window shows the framework icon or none. To regenerate it, see [Icon](ICON.md).

## What not to commit

`.gitignore` keeps out, among other things:

- `disc/`, `game/`, `*.bin`, `*.cue`, `*.iso`, `*.chd`, `*.img`
- `build/`, `saves/`, `dist/`, `recompdata/`
- retail BIOS images
- keystores

Generated C stays in `build/generated/game` and does not belong in the repository.

`patches/recomplauncher-data-paths.patch` changes the runtime so RecompLauncher can keep its own data folder. `CMakeLists.txt` applies the patch at configure time if the submodule does not already contain it. Do not delete the patch while the submodule still lacks that change.

## Other modes

`title.py build --mode` accepts `quick`, `release`, `debug`, `REFERENCE`, and `qa`.

- `release` is the build for a package.
- `quick` is the faster developer build.
- `qa` stops at the first piece that was not translated natively. That is for debugging, not for players.

Then [package](PACKAGING.md).
