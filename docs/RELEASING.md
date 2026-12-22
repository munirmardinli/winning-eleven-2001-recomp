# Releasing

A release is a version tag plus the portable archives on the GitHub release. RecompLauncher installs from that GitHub release. A green Actions run that uploads nothing is not a release.

The build needs your own disc. The disc stays on the machine that builds. It is not stored in Git, not uploaded as an Actions artifact, and not attached to the release.

## Version

1. Set `VERSION` to the new version, for example `0.1.1`.
2. Add a `## 0.1.1` section to `CHANGELOG.md`.
3. The tag is `v` plus that version: `v0.1.1`.

`packaging/package_release.py` writes the version into the macOS `Info.plist` and into `START_HERE.txt`. You do not edit those by hand for a version bump.

A tag with a suffix, such as `v0.2.0-rc.1`, is published as a GitHub pre-release.

## Local release on this machine

```sh
python3 tools/release.py --disc "/path/to/your.cue"
```

That command:

1. Checks the repository with `tools/check_repo.py`.
2. Builds the release with your disc.
3. Packages the archive for this system.
4. Writes a `.sha256` file beside each archive.
5. Checks the archive with `tools/check_package.py`.

The macOS result is `dist/WinningEleven2001Recomp-v<version>-macos-arm64.zip` and the matching `.sha256`.

To publish, the repository needs a remote and `gh` signed in:

```sh
python3 tools/release.py --disc "/path/to/your.cue" --publish
```

`--publish` creates the GitHub release `v<version>` or replaces the archives on an existing release. It uploads the macOS zip and the Linux AppImage, each with its `.sha256`.

`--skip-build` packages the program already in `build/release`.

On a Mac, also build Linux before publishing:

```sh
./build-docker.sh
python3 tools/release.py --publish-only
```

`--publish-only` does not rebuild. It checks the archives already in `dist/` and creates or updates the GitHub release `v<version>`.

## Automatic publish

`.github/workflows/release.yml` runs once on a push to `main`, and on manual dispatch. A tag push does not start a second run.

1. It checks the repository: `CHANGELOG.md` must have the `VERSION`, no dump may be tracked, and `recomplauncher.json` must pass the schema.
2. It builds the Linux builder image and deploys it to `ghcr.io/munirmardinli/winning-eleven-2001-recomp:linux-builder`.
3. It builds the macOS zip on `macos-15` and the Linux AppImage inside that builder image when the runner has the disc in `disc/`.
4. Publish starts in that same run. When both packages were built, it creates or updates the GitHub release `v<version>` and attaches the zip, the AppImage, and their `.sha256` files.

The game build needs the builder's own disc. The disc is not in Git, and the workflow does not download it. A GitHub-hosted runner has no disc, so those two jobs finish without a package. Do not put the disc in the repository, in a secret file, or in the release.

A release from this machine, after the macOS zip and the Linux AppImage are both in `dist/`:

```sh
python3 tools/release.py --disc "/path/to/your.cue" --build-dir build/release-macos
./build-docker.sh
python3 tools/release.py --publish-only
```

## What the release must contain

- the macOS zip and the Linux AppImage, named with the version and the system
- a `.sha256` file for each archive
- `recomplauncher.json` in the archive
- no disc, no boot executable from the disc, no retail BIOS, no saves

## Checks without a disc

`.github/workflows/check.yml` runs on pushes to `main` and on pull requests. It checks the repository and the manifest schema. It does not build the game.
