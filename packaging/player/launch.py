#!/usr/bin/env python3
"""Start or prepare Winning Eleven 2001 from the Linux player kit.

The kit has no disc and no compiled game. Prepare reads the player's own
cue, generates the game on this computer, and writes the program under the
data folder. Play then starts that program.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

KIT = Path(os.environ["WE2001_KIT"]).resolve()
EXE = "WinningEleven2001Recomp"
TOOLCHAIN_ZIP = "cmake-clang-v1-linux-x64.zip"


def fail(message: str, code: int = 1) -> None:
    print(message, file=sys.stderr, flush=True)
    raise SystemExit(code)


def progress(value: float) -> None:
    print(f"{value:.2f}", flush=True)


def version() -> str:
    return (KIT / "VERSION").read_text(encoding="utf-8").strip()


def data_dir() -> Path:
    env = os.environ.get("RECOMPLAUNCHER_DATA", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    appimage = os.environ.get("APPIMAGE", "").strip()
    if appimage:
        return Path(appimage).resolve().parent / "recompdata"
    return Path.home() / ".local" / "share" / "winning-eleven-2001-recomp"


def disc_from_args(args: list[str]) -> str:
    disc = ""
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--disc" and index + 1 < len(args):
            disc = args[index + 1]
            index += 2
            continue
        if arg.startswith("--game="):
            disc = arg.split("=", 1)[1]
        elif arg.startswith("--disc="):
            disc = arg.split("=", 1)[1]
        index += 1
    return disc


def prepared_binary(data: Path) -> Path:
    return data / "kit" / "build" / "release" / EXE


def is_prepared(data: Path) -> bool:
    marker = data / "prepared.txt"
    binary = prepared_binary(data)
    if not marker.is_file() or not binary.is_file():
        return False
    return marker.read_text(encoding="utf-8").strip() == version()


def copy_kit(destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(
        KIT,
        destination,
        ignore=shutil.ignore_patterns("build", "dist", "disc", "__pycache__", ".git"),
        symlinks=True,
    )


def unpack_toolchain(data: Path) -> Path:
    root = data / "toolchain"
    clang = root / "bin" / "clang"
    if clang.is_file():
        return root
    archive = KIT / "toolchain" / TOOLCHAIN_ZIP
    if not archive.is_file():
        fail(f"missing compiler pack: {archive}")
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    with zipfile.ZipFile(archive) as zipped:
        zipped.extractall(root)
    if clang.is_file():
        return root
    nested = [path for path in root.iterdir() if path.is_dir() and (path / "bin" / "clang").is_file()]
    if len(nested) == 1:
        return nested[0]
    fail("compiler pack has no clang")
    return root


def pack_python(toolchain: Path) -> Path:
    for candidate in (
        toolchain / "python" / "bin" / "python3",
        toolchain / "python" / "bin" / "python",
    ):
        if candidate.is_file():
            return candidate
    fail("compiler pack has no Python")
    return toolchain


def prepare(disc: str) -> Path:
    if not disc:
        fail("wrong-input\nChoose your own .cue, with every track beside it.")
    disc_path = Path(disc).expanduser()
    if not disc_path.is_file():
        fail(f"wrong-input\nDisc not found: {disc}")
    data = data_dir()
    data.mkdir(parents=True, exist_ok=True)
    progress(0.05)
    kit = data / "kit"
    copy_kit(kit)
    progress(0.15)
    toolchain = unpack_toolchain(data)
    progress(0.25)
    python = pack_python(toolchain)
    env = os.environ.copy()
    bindir = str(toolchain / "bin")
    env["PATH"] = bindir + os.pathsep + str(python.parent) + os.pathsep + env.get("PATH", "")
    env["CC"] = str(toolchain / "bin" / "clang")
    env["CXX"] = str(toolchain / "bin" / "clang++")
    env["RETCOMM_TOOLCHAIN_DIR"] = str(toolchain)
    print("Building the game from your disc. This runs once.", flush=True)
    command = [
        str(python),
        str(kit / "psxrecomp" / "tools" / "title.py"),
        "build",
        "--project-root",
        str(kit),
        "--mode",
        "release",
        "--disc",
        str(disc_path.resolve()),
    ]
    result = subprocess.run(command, cwd=kit, env=env)
    if result.returncode != 0:
        fail("The game could not be built from that disc.")
    binary = prepared_binary(data)
    if not binary.is_file():
        fail(f"missing built program: {binary}")
    binary.chmod(0o755)
    (data / "prepared.txt").write_text(version() + "\n", encoding="utf-8")
    progress(1.0)
    return binary


def play_args(args: list[str]) -> list[str]:
    kept: list[str] = []
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--prepare":
            index += 1
            continue
        if arg.startswith("--game="):
            kept.extend(["--disc", arg.split("=", 1)[1]])
            index += 1
            continue
        kept.append(arg)
        index += 1
    return kept


def main() -> int:
    args = sys.argv[1:]
    prepare_only = "--prepare" in args
    disc = disc_from_args(args)
    data = data_dir()
    if prepare_only or not is_prepared(data):
        prepare(disc)
    if prepare_only:
        return 0
    binary = prepared_binary(data)
    if not binary.is_file():
        fail("The game is not built yet. Choose your disc and set the game up first.")
    os.execv(str(binary), [str(binary), *play_args(args)])
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
