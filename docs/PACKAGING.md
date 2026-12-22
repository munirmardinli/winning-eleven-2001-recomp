# Packaging

`packaging/package_release.py` packages the build for the system you are on. It copies no disc, no retail BIOS, no saves, and no generated C.

[Build](BUILDING.md) first. Then:

```sh
python3 packaging/package_release.py --build-dir build/release
```

Output goes to `dist/`.

## What goes into the package

- the program
- `game.toml` without the developer line `disc = ...`
- `assets/`, including `assets/psxrecomp.png`
- `bios/openbios.bin` and the OpenBIOS license
- bundled mods under `mods/bundled`, if the build placed them there
- `recomplauncher.json`
- `README.md`, `CHANGELOG.md`, `START_HERE.txt`, and `docs/`

The script stops if it finds a disc file, a file named `SCPH...`, `settings.toml`, `state.toml`, `disc.cfg`, or `bios.cfg` in the package. `bios/openbios.bin` is the exception to the rule against `.bin`.

## macOS

Result:

```text
dist/WinningEleven2001Recomp-v0.1.0-macos-arm64.zip
```

The zip contains:

- `WinningEleven2001Recomp.app`
- `recomplauncher.json` beside the app, not only inside it
- `README.md`, `CHANGELOG.md`, and `docs/`

The app carries `assets/AppIcon.icns`. The window loads `Contents/MacOS/assets/psxrecomp.png`.

The package is not signed and not notarized. Giving it to other machines needs your own Developer ID signature and Apple notarization. This repository contains no certificates for that.

## Windows

A Windows build produces:

```text
dist/WinningEleven2001Recomp-v0.1.0-windows-x64.zip
```

The EXE icon comes from `assets/psxrecomp.ico`, if the Windows build found a resource compiler. The window also loads `assets/psxrecomp.png`.

## Linux

A Linux build produces a tarball:

```text
dist/WinningEleven2001Recomp-v0.1.0-linux-x86_64.tar.xz
```

or `linux-arm64`, depending on the machine.

If `appimagetool` is on `PATH`, an AppImage is produced as well. The desktop file is `packaging/linux/WinningEleven2001Recomp.desktop`. The icon beside it is named `WinningEleven2001Recomp.png`.

Without `appimagetool`, the tarball is the Linux package. RecompLauncher can still start the unpacked program if the file name matches `start.program` in the manifest.

## Check before you share a package

The unpacked release must not contain:

- `.cue`, `.bin` other than `openbios.bin`, `.iso`, `.chd`, `.img`
- `SLPM_868.35`
- `SCPH1001.BIN` or any other retail BIOS
- memory cards, `settings.toml`, `disc.cfg`

On macOS, for example:

```sh
zipinfo -1 dist/WinningEleven2001Recomp-v0.1.0-macos-arm64.zip
```

Then start the program with your own disc and save once. A package that only builds is not yet a tested game.

## What this script does not replace

`psxrecomp/tools/package_title_release.py` is the framework packager. It expects `packaging/release.toml` and the usual framework flow. This project packages with `packaging/package_release.py`, because the release also needs `recomplauncher.json` and the macOS app.

Each archive gets a `.sha256` file beside it. `tools/check_package.py` checks the checksum and refuses an archive that contains a dump, a retail BIOS, or player state.

The tag workflow and the local release command are described in [Releasing](RELEASING.md).

## Version

The version is in `VERSION`. It is currently `0.1.0`. Change that number and add the matching `CHANGELOG.md` section, then rebuild and package again. Packaging writes that version into the macOS `Info.plist` and into `START_HERE.txt`.
