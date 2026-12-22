# Releasing

A release is a version tag plus the Linux AppImage on the GitHub release. RecompLauncher installs from that GitHub release. A green Actions run that uploads nothing is not a release.

The build needs your own disc. The disc stays on the machine that builds. It is not stored in Git, not uploaded as an Actions artifact, and not attached to the release.

## Version

1. Set `VERSION` to the new version, for example `0.1.1`.
2. Add a `## 0.1.1` section to `CHANGELOG.md`.
3. The tag is `v` plus that version: `v0.1.1`.

`packaging/package_release.py` writes the version into `START_HERE.txt`. You do not edit that file by hand for a version bump.

A tag with a suffix, such as `v0.2.0-rc.1`, is published as a GitHub pre-release.

## Linux release

```sh
./build-docker.sh "/path/to/your.cue"
```

That command builds the Linux x86-64 program in Docker, writes `dist/WinningEleven2001Recomp-v<version>-linux-x86_64.AppImage` and the matching `.sha256`, and checks the archive with `tools/check_package.py`.

To publish, the repository needs a remote and `gh` signed in:

```sh
./build-docker.sh --publish "/path/to/your.cue"
```

`--publish` creates the GitHub release `v<version>` or updates that release. It uploads the Linux AppImage and its `.sha256`.

`python3 tools/release.py --publish-only` does not rebuild. It checks the AppImage already in `dist/` and creates or updates the GitHub release `v<version>`.

## Automatic publish

`.github/workflows/release.yml` runs once on a push to `main`, and on manual dispatch. A tag push does not start a second run.

1. It checks the repository: `CHANGELOG.md` must have the `VERSION`, no dump may be tracked, and `recomplauncher.json` must pass the schema.
2. It builds the Linux builder image and deploys it to `ghcr.io/munirmardinli/winning-eleven-2001-recomp:linux-builder`.
3. It builds the Linux AppImage inside that builder image when the runner has the disc in `disc/`.
4. Publish starts only after that AppImage exists. It creates or updates the GitHub release `v<version>` from `VERSION` and the matching `CHANGELOG.md` section, and attaches the AppImage. Earlier releases stay published.

The game build needs the builder's own disc. The disc is not in Git, and the workflow does not download it. A GitHub-hosted runner has no disc, so the Linux job stops before the AppImage build. A push that built no AppImage does not rewrite the GitHub release. Do not put the disc in the repository, in a secret file, or in the release.

## What the release must contain

- the Linux AppImage, named with the version and `linux-x86_64`
- a `.sha256` file for the AppImage
- `recomplauncher.json` in the package
- no disc, no boot executable from the disc, no retail BIOS, no saves

## Checks without a disc

`.github/workflows/check.yml` runs on pushes to `main` and on pull requests. It checks the repository and the manifest schema. It does not build the game.
