#!/usr/bin/env python3
"""Build, package, and optionally publish a release for this machine.

The disc stays on this machine. It is never copied into dist/ or uploaded.

  python3 tools/release.py --disc "/path/to/your.cue"
  python3 tools/release.py --disc "/path/to/your.cue" --publish
  python3 tools/release.py --publish-only
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(argv: list[str]) -> None:
    print("+ " + " ".join(argv), flush=True)
    subprocess.run(argv, cwd=ROOT, check=True)


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def release_packages() -> list[Path]:
    dist = ROOT / "dist"
    ver = version()
    found = [
        path for path in (
            dist / f"WinningEleven2001Recomp-v{ver}-macos-arm64.zip",
            dist / f"WinningEleven2001Recomp-v{ver}-linux-x86_64.AppImage",
        )
        if path.is_file()
    ]
    if not found:
        raise SystemExit("no release package in dist/")
    return found


def archives() -> list[Path]:
    dist = ROOT / "dist"
    ver = version()
    required = [
        dist / f"WinningEleven2001Recomp-v{ver}-macos-arm64.zip",
        dist / f"WinningEleven2001Recomp-v{ver}-linux-x86_64.AppImage",
    ]
    missing = [path.name for path in required if not path.is_file()]
    if missing:
        raise SystemExit("missing release package: " + ", ".join(missing))
    return required


def release_notes() -> str:
    version_heading = f"## {version()}"
    lines = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    collected: list[str] = []
    printing = False
    for line in lines:
        if line == version_heading:
            printing = True
            continue
        if printing and line.startswith("## "):
            break
        if printing:
            collected.append(line)
    text = "\n".join(collected).strip()
    return text + "\n" if text else (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def publish() -> None:
    tag = f"v{version()}"
    remote = subprocess.run(
        ["git", "remote"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.strip()
    if not remote:
        raise SystemExit("no git remote; add one before publishing")
    notes = ROOT / "dist" / "release-notes.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(release_notes(), encoding="utf-8")
    existing = subprocess.run(
        ["gh", "release", "view", tag], cwd=ROOT, capture_output=True, text=True
    )
    assets: list[str] = []
    for archive in release_packages():
        assets.append(str(archive))
        assets.append(str(archive.with_name(archive.name + ".sha256")))
    prerelease = "true" if "-" in version() else "false"
    if existing.returncode == 0:
        run([
            "gh", "release", "edit", tag,
            "--title", tag,
            "--notes-file", str(notes),
            f"--prerelease={prerelease}",
        ])
        run(["gh", "release", "upload", tag, *assets, "--clobber"])
    else:
        run([
            "gh", "release", "create", tag,
            "--title", tag,
            "--notes-file", str(notes),
            f"--prerelease={prerelease}",
            *assets,
        ])
    print(f"published {tag}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--disc", default=os.environ.get("WE2001_DISC", ""))
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--publish-only", action="store_true")
    parser.add_argument("--build-dir", default="build/release")
    args = parser.parse_args()
    if args.publish_only:
        built = release_packages()
        check = [sys.executable, "tools/check_package.py", *[str(path) for path in built]]
        run(check)
        publish()
        return 0
    tag = os.environ.get("GITHUB_REF_NAME", "") if os.environ.get("GITHUB_REF_TYPE") == "tag" else ""
    check = [sys.executable, "tools/check_repo.py"]
    if tag:
        check += ["--tag", tag]
    run(check)
    if not args.skip_build:
        if not args.disc or not Path(args.disc).is_file():
            raise SystemExit("release build needs --disc or WE2001_DISC pointing at your own cue")
        run([
            sys.executable, "psxrecomp/tools/title.py", "build",
            "--project-root", ".", "--mode", "release", "--disc", args.disc,
        ])
    run([sys.executable, "packaging/package_release.py", "--build-dir", args.build_dir])
    built = sorted(
        path for path in (ROOT / "dist").glob(f"WinningEleven2001Recomp-v{version()}-*")
        if path.is_file() and not path.name.endswith(".sha256")
    )
    if not built:
        raise SystemExit("no release archives in dist/")
    run([sys.executable, "tools/check_package.py", *[str(path) for path in built]])
    if args.publish:
        release_packages()
        publish()
    return 0


if __name__ == "__main__":
    sys.exit(main())
