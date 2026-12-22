# Playing

This program is a native recompilation of **J.League Jikkyou Winning Eleven 2001**, Japan, serial **SLPM-86835**. It does not include the game. You need your own copy.

## What you need

- Your own disc, or your own image of this Japan release.
- A release for your system, or a build you made yourself. See [Building](BUILDING.md).
- No retail BIOS. OpenBIOS is included.

Other regions and later games are not this title. The launcher checks the id `SLPM-86835` and the boot file `SLPM_868.35`.

## Which image

The disc has eight tracks: one data track and seven audio tracks.

| Format | What you select |
| --- | --- |
| BIN/CUE | The `.cue` file. Every `.bin` track must sit beside it, with the same file names as in the cue. |
| CHD | The `.chd` file of the whole image. |
| ISO | The `.iso` file. An ISO often has no CD audio tracks. For the disc music, BIN/CUE or a complete CHD is the safe choice. |
| BIN, IMG, CAR | A single file, if that is how your image is stored. For a multi-track dump, pick the cue. |

The verified Redump data track, Track 1, has these values:

- Size: `244727952`
- CRC32: `930919a9`
- MD5: `0136abe015ace531b1a1ae97e2f4ee88`
- SHA-1: `e3f5d61518754e7fd4b1f5a7158a377b819ee437`

A different dump may or may not boot. For further work, start with this exact Japan release.

`--disc=path` does not work. The option and the path are two arguments: `--disc`, then the path. `--game` points at `game.toml`, not at the disc.

## macOS

The release is `WinningEleven2001Recomp-v0.1.0-macos-arm64.zip`.

1. Unzip it.
2. Open `WinningEleven2001Recomp.app`.
3. In the game's own launcher, choose the disc and press Play.

The program is not notarized. If macOS blocks it, right-click the app, choose Open, then Open again.

Without that launcher, from `WinningEleven2001Recomp.app/Contents/MacOS`:

```sh
./WinningEleven2001Recomp --disc "/path/to/J.League Jikkyou Winning Eleven 2001 (Japan).cue" --no-launcher
```

`--no-launcher` skips the game's launcher. The disc then has to be known already.

## Windows and Linux

A Windows or Linux package is built on that system. See [Packaging](PACKAGING.md). So far only the macOS package has been built on this machine.

Windows: start `WinningEleven2001Recomp.exe` and choose the disc.

Linux: start the program from the tarball, or the AppImage if `appimagetool` was available while packaging.

```sh
./WinningEleven2001Recomp --disc "/path/to/your.cue"
```

## RecompLauncher

[RecompLauncher](https://recomplauncher.com) installs the release and asks for your disc. Play starts the game directly, without the game's own launcher.

The manifest label asks for the `.cue` when you use BIN/CUE. CHD and ISO are accepted as well. Details: [RecompLauncher](RECOMPLAUNCHER.md).

## Controls

The default is a digital PlayStation controller. A gamepad is the normal way to play.

Keyboard, player 1, until you rebind:

| PlayStation | Key |
| --- | --- |
| D-pad | Arrow keys |
| Cross | X |
| Circle | S |
| Triangle | A |
| Square | Z |
| L1 / R1 | Q / W |
| L2 / R2 | E / R |
| Start | Return |
| Select | Right Shift |

A fresh profile gives player 2 the same keys as player 1. For two people, use a second gamepad, or separate the bindings on the launcher Controls page.

F3 toggles analog mode when the game allows it. This title defaults to digital.

## Saves

Memory cards live in the `saves` folder.

| Start | Where settings and saves live |
| --- | --- |
| Directly, beside the program | Beside the executable. In the macOS app, that is `Contents/MacOS`. |
| Through RecompLauncher | In the data folder the launcher sets. The usual folder is `recompdata` beside the install. |

Keep those folders when you update the program. A new release does not replace them unless you delete the saves and `settings.toml`.

Settings live in `settings.toml`. A fresh profile starts with OpenGL, 4:3, and internal resolution 4x. 1x is the console picture. Higher steps depend on the graphics card.

## What this release does not contain

- no disc, and no `.bin`, `.cue`, `.iso`, or `.chd`
- no extracted `SLPM_868.35`
- no retail BIOS `SCPH1001.BIN`
- no Android APK

See [android/README.md](../android/README.md).
