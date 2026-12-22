# Icon

The icon is original artwork: a ball, a gold rim, and the year 2001 on a dark blue field. It uses no Konami mark, no J.League mark, no club crest, and not the official cover.

## Files

| File | Use |
| --- | --- |
| `assets/icon-1024.png` | Master |
| `assets/icon.png` | Preview, 512 pixels |
| `assets/psxrecomp.png` | Window icon. The runtime looks for exactly this name under `assets/` beside the program. |
| `assets/psxrecomp.ico` | Windows program icon. `title.toml` points `icon` at this file. |
| `assets/AppIcon.icns` | macOS Dock and Finder |
| `assets/WinningEleven2001Recomp.png` | Linux desktop file and AppImage |

`title.toml` also sets `cover` to `assets/psxrecomp.png`, so the game's launcher shows the same image.

## Regenerate

On macOS, because the script uses `sips` and `iconutil`:

```sh
python3 tools/make_icon.py
```

Then rebuild, so CMake copies `assets/psxrecomp.png` to `build/release/assets/psxrecomp.png`:

```sh
python3 psxrecomp/tools/title.py build --project-root . --mode release --disc "disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
python3 packaging/package_release.py --build-dir build/release
```

The generated image files belong in the repository. The disc does not.

On Windows or Linux, use the committed files. To redraw there, produce the PNGs first and replace `psxrecomp.png`, `psxrecomp.ico`, and, for macOS, `AppIcon.icns`. The runtime still loads only `assets/psxrecomp.png`.

## Check

- The built folder contains `assets/psxrecomp.png`, and that file is the ball icon, not the framework icon.
- The macOS app contains `Contents/Resources/AppIcon.icns`.
- `Info.plist` sets `CFBundleIconFile` to `AppIcon`.
- A release zip still contains no disc.
