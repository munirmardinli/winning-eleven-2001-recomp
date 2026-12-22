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

## Tag push

`.github/workflows/release.yml` runs on a `v*` tag and on manual dispatch.

1. The repository check fails if the tag does not match `VERSION`, if `CHANGELOG.md` has no section for that version, if a dump is tracked, or if `recomplauncher.json` fails the schema.
2. Each desktop job builds only when the repository variable `WE2001_DISC` is the path of the cue on that builder. If the variable is missing, the job fails. It does not succeed with a message and an empty release.
3. The job packages, writes checksums, and uploads the archives.
4. The publish job creates the GitHub release and attaches the archives and checksums.

GitHub-hosted runners do not have your disc. Set `WE2001_DISC` on a builder that already has the cue, or run `tools/release.py` on that machine. Do not put the disc in the repository, in a secret file, or in the release.

A manual run builds and uploads workflow artifacts. It publishes a GitHub release only when you turn on the publish input.

## What the release must contain

- one archive per system that was built, named with the version and the system
- a `.sha256` file for each archive
- `recomplauncher.json` in the archive
- no disc, no boot executable from the disc, no retail BIOS, no saves

Android is not built. See [android/README.md](../android/README.md).

## Checks without a disc

`.github/workflows/check.yml` runs on pushes to `main` and on pull requests. It checks the repository and the manifest schema. It does not build the game.
