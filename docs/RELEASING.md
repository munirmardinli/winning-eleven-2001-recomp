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

`--publish` creates the GitHub release `v<version>` or replaces the archives on an existing release. It uploads each archive together with its `.sha256`.

`--skip-build` packages the program already in `build/release`.

On a Mac, also build Linux before publishing:

```sh
./build-docker.sh
python3 tools/release.py --publish-only
```

`--publish-only` does not rebuild. It checks the archives already in `dist/` and creates or updates the GitHub release `v<version>`.

## Tag push

`.github/workflows/release.yml` runs on a `v*` tag and on manual dispatch. It checks the repository: the tag must match `VERSION`, `CHANGELOG.md` must have that version, no dump may be tracked, and `recomplauncher.json` must pass the schema.

The workflow does not build the game. GitHub-hosted runners do not have your disc, and the disc is never uploaded. A tag therefore does not fail looking for a cue that is not on the runner.

Publish from the machine that has the disc, after the macOS archive and the Linux archive are both in `dist/`:

```sh
python3 tools/release.py --disc "/path/to/your.cue"
./build-docker.sh
python3 tools/release.py --publish-only
```

Do not put the disc in the repository, in a secret file, or in the release.

## What the release must contain

- the macOS zip and the Linux AppImage, named with the version and the system
- a `.sha256` file for each archive
- `recomplauncher.json` in the archive
- no disc, no boot executable from the disc, no retail BIOS, no saves

## Checks without a disc

`.github/workflows/check.yml` runs on pushes to `main` and on pull requests. It checks the repository and the manifest schema. It does not build the game.
