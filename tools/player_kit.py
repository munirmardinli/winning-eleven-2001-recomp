#!/usr/bin/env python3
"""Pack the Linux player kit. GitHub builds this without a disc.

The kit contains the translator, the compiler pack, and the sources needed
to build the game. The player's own cue stays on their computer.

  python3 tools/player_kit.py package
  python3 tools/player_kit.py smoke dist/WinningEleven2001Recomp-v0.1.0-linux-x86_64.AppImage
"""
from __future__ import annotations

import argparse
import hashlib
import os
import platform
import shutil
import stat
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = "WinningEleven2001Recomp"
PACKAGE = "WinningEleven2001Recomp"
TOOLCHAIN_TAG = "v1.0.14"
TOOLCHAIN_ZIP = "cmake-clang-v1-linux-x64.zip"
TOOLCHAIN_URL = (
    "https://github.com/RetroPortingToolKit/RetroPorting-Toolchains/"
    f"releases/download/{TOOLCHAIN_TAG}/{TOOLCHAIN_ZIP}"
)
TOOLCHAIN_SIZE = 833435449
COPY_NAMES = (
    "CMakeLists.txt",
    "VERSION",
    "README.md",
    "CHANGELOG.md",
    "recomplauncher.json",
    "title.toml",
    "game.toml",
    "assets",
    "seeds",
    "mods",
    "docs",
    "packaging",
    "patches",
    "tools",
    "psxrecomp",
    "recomp-ui",
)
SKIP_DIR_NAMES = {".git", "build", "dist", "disc", "__pycache__", ".cache"}


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def fail(message: str) -> None:
    raise SystemExit(message)


def ignore_copy(directory: str, names: list[str]) -> set[str]:
    skipped = set()
    for name in names:
        if name in SKIP_DIR_NAMES or name.endswith(".pyc"):
            skipped.add(name)
        if name.endswith("_dispatch.c") or name.endswith("_full.c") or "_full_" in name and name.endswith(".c"):
            skipped.add(name)
    return skipped


def copy_item(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, ignore=ignore_copy, symlinks=True, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def strip_disc(game_toml: Path) -> None:
    lines = []
    for line in game_toml.read_text(encoding="utf-8").splitlines():
        if line.startswith("disc = "):
            continue
        lines.append(line)
    game_toml.write_text("\n".join(lines) + "\n", encoding="utf-8")


def emitter(name: str) -> Path:
    path = ROOT / "psxrecomp" / "recompiler" / "build" / name
    if not path.is_file():
        fail(f"missing Linux emitter: {path}")
    kind = subprocess.check_output(["file", "-b", str(path)], text=True)
    if "ELF" not in kind or "x86-64" not in kind:
        fail(f"{name} is not a Linux x86-64 program: {kind.strip()}")
    return path


def download_toolchain(cache: Path) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / TOOLCHAIN_ZIP
    if archive.is_file() and archive.stat().st_size == TOOLCHAIN_SIZE:
        return archive
    print(f"Downloading {TOOLCHAIN_ZIP}", flush=True)
    tmp = archive.with_suffix(".part")
    urllib.request.urlretrieve(TOOLCHAIN_URL, tmp)
    if tmp.stat().st_size != TOOLCHAIN_SIZE:
        fail(f"unexpected compiler pack size: {tmp.stat().st_size}")
    tmp.replace(archive)
    return archive


def write_sha256(archive: Path) -> Path:
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_name(archive.name + ".sha256")
    sidecar.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    return sidecar


def stage_kit(stage: Path, toolchain: Path) -> Path:
    kit = stage / "usr" / "kit"
    if stage.exists():
        shutil.rmtree(stage)
    kit.mkdir(parents=True)
    for name in COPY_NAMES:
        src = ROOT / name
        if src.exists():
            copy_item(src, kit / name)
    strip_disc(kit / "game.toml")
    emitters = kit / "psxrecomp" / "recompiler" / "build"
    emitters.mkdir(parents=True, exist_ok=True)
    for name in ("psxrecomp-game", "psxrecomp-bios"):
        shutil.copy2(emitter(name), emitters / name)
        (emitters / name).chmod(0o755)
    toolchain_dir = kit / "toolchain"
    toolchain_dir.mkdir()
    shutil.copy2(toolchain, toolchain_dir / TOOLCHAIN_ZIP)
    launcher = stage / "usr" / "bin" / EXE
    launcher.parent.mkdir(parents=True)
    shutil.copy2(ROOT / "packaging" / "linux" / EXE, launcher)
    launcher.chmod(0o755)
    shutil.copy2(ROOT / "recomplauncher.json", stage / "recomplauncher.json")
    shutil.copy2(ROOT / "packaging" / "linux" / "AppRun", stage / "AppRun")
    (stage / "AppRun").chmod(0o755)
    shutil.copy2(
        ROOT / "packaging" / "linux" / "WinningEleven2001Recomp.desktop",
        stage / "WinningEleven2001Recomp.desktop",
    )
    icon = ROOT / "assets" / "psxrecomp.png"
    shutil.copy2(icon, stage / "WinningEleven2001Recomp.png")
    start = ROOT / "packaging" / "release" / "START_HERE.txt"
    text = start.read_text(encoding="utf-8").replace("@VERSION@", version())
    (kit / "START_HERE.txt").write_text(text, encoding="utf-8")
    for path in kit.rglob("*"):
        if not path.is_file():
            continue
        name = path.name
        if name.endswith("_dispatch.c") or ("_full_" in name and name.endswith(".c")):
            fail(f"kit contains generated game C: {path}")
        if path.suffix.lower() in {".cue", ".iso", ".chd", ".img"} or name == "SLPM_868.35":
            fail(f"kit contains a disc file: {path}")
    return kit


def package() -> None:
    if platform.system() != "Linux" or platform.machine().lower() not in {"x86_64", "amd64"}:
        fail("package the Linux player kit on Linux x86-64")
    appimagetool = shutil.which("appimagetool")
    if not appimagetool:
        fail("appimagetool not found")
    out = ROOT / "dist"
    out.mkdir(parents=True, exist_ok=True)
    toolchain = download_toolchain(ROOT / "build" / "player-kit")
    ver = version()
    with tempfile.TemporaryDirectory(prefix="we2001-kit-") as tmp:
        stage = Path(tmp) / f"{EXE}.AppDir"
        stage_kit(stage, toolchain)
        folder = out / f"{PACKAGE}-v{ver}-linux"
        if folder.exists():
            shutil.rmtree(folder)
        shutil.copytree(stage, folder, symlinks=True)
        tarball = out / f"{PACKAGE}-v{ver}-linux-x86_64.tar.xz"
        if tarball.exists():
            tarball.unlink()
        with tarfile.open(tarball, "w:xz") as tar:
            tar.add(folder, arcname=folder.name)
        write_sha256(tarball)
        image = out / f"{PACKAGE}-v{ver}-linux-x86_64.AppImage"
        if image.exists():
            image.unlink()
        env = os.environ.copy()
        env["ARCH"] = "x86_64"
        subprocess.check_call([appimagetool, str(stage), str(image)], env=env)
        image.chmod(image.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        write_sha256(image)
        print(image)
        print(image.with_name(image.name + ".sha256"))


def smoke(archive: Path) -> None:
    if not archive.is_file():
        fail(f"missing package: {archive}")
    with tempfile.TemporaryDirectory(prefix="we2001-smoke-") as tmp:
        root = Path(tmp)
        if archive.name.endswith(".AppImage"):
            archive.chmod(archive.stat().st_mode | 0o111)
            subprocess.check_call(
                [str(archive.resolve()), "--appimage-extract"],
                cwd=root,
                env={**os.environ, "APPIMAGE_EXTRACT_AND_RUN": "1"},
                stdout=subprocess.DEVNULL,
            )
            tree = root / "squashfs-root"
        else:
            with tarfile.open(archive, "r:xz") as tar:
                tar.extractall(root)
            tree = next(path for path in root.iterdir() if path.is_dir())
        launcher = tree / "usr" / "bin" / EXE
        kit = tree / "usr" / "kit"
        if not launcher.is_file() or not (kit / "recomplauncher.json").is_file():
            fail("package is missing the player kit")
        if not (kit / "toolchain" / TOOLCHAIN_ZIP).is_file():
            fail("package is missing the compiler pack")
        emitter_path = kit / "psxrecomp" / "recompiler" / "build" / "psxrecomp-game"
        kind = subprocess.check_output(["file", "-b", str(emitter_path)], text=True)
        if "ELF" not in kind:
            fail(f"translator is not a Linux program: {kind.strip()}")
        env = os.environ.copy()
        env["WE2001_KIT"] = str(kit)
        env["RECOMPLAUNCHER_DATA"] = str(root / "data")
        result = subprocess.run(
            ["python3", str(kit / "packaging" / "player" / "launch.py"), "--prepare"],
            env=env,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0 or "wrong-input" not in (result.stderr + result.stdout):
            fail("prepare without a disc did not ask for the player's cue")
        print(f"player kit smoke passed: {archive.name}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("package", "smoke"))
    parser.add_argument("archive", nargs="?", type=Path)
    args = parser.parse_args()
    if args.command == "package":
        package()
        return 0
    if args.archive is None:
        fail("smoke needs the package path")
    smoke(args.archive)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
