#!/usr/bin/env python3
"""Pack a portable player release for RecompLauncher.

Copies the built program, OpenBIOS, assets, and recomplauncher.json.
Never copies a disc image, a retail BIOS, saves, or generated C.

  python3 packaging/package_release.py --build-dir build/release
"""
from __future__ import annotations

import argparse
import hashlib
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = "WinningEleven2001Recomp"
FORBIDDEN_SUFFIXES = {".cue", ".bin", ".iso", ".chd", ".img", ".mcd", ".mcr"}


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def host_tag() -> str:
    system = platform.system()
    machine = platform.machine().lower()
    arch = "arm64" if machine in {"arm64", "aarch64"} else "x86_64"
    if system == "Darwin":
        return f"macos-{arch}"
    if system == "Windows":
        return "windows-x64" if arch == "x86_64" else f"windows-{arch}"
    return f"linux-{arch}"


def copy_tree(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)


def stage_payload(build_dir: Path, payload: Path) -> None:
    if payload.exists():
        shutil.rmtree(payload)
    payload.mkdir(parents=True)
    exe_name = EXE + (".exe" if platform.system() == "Windows" else "")
    built = build_dir / exe_name
    if not built.is_file():
        raise SystemExit(f"missing built program: {built}")
    shutil.copy2(built, payload / exe_name)
    for name in ("game.toml", "assets", "bios"):
        src = build_dir / name
        if src.exists():
            dest = payload / name
            if src.is_dir():
                copy_tree(src, dest)
            else:
                shutil.copy2(src, dest)
    bundled = build_dir / "mods" / "bundled"
    if bundled.is_dir():
        copy_tree(bundled, payload / "mods" / "bundled")
    # Player packages must not remember a developer disc path.
    game_toml = payload / "game.toml"
    if game_toml.is_file():
        lines = []
        for line in game_toml.read_text(encoding="utf-8").splitlines():
            if line.startswith("disc = "):
                continue
            lines.append(line)
        game_toml.write_text("\n".join(lines) + "\n", encoding="utf-8")
    shutil.copy2(ROOT / "recomplauncher.json", payload / "recomplauncher.json")
    shutil.copy2(ROOT / "README.md", payload / "README.md")
    shutil.copy2(ROOT / "CHANGELOG.md", payload / "CHANGELOG.md")
    start_here = ROOT / "packaging" / "release" / "START_HERE.txt"
    if start_here.is_file():
        text = start_here.read_text(encoding="utf-8").replace("@VERSION@", version())
        (payload / "START_HERE.txt").write_text(text, encoding="utf-8")
    docs = ROOT / "docs"
    if docs.is_dir():
        copy_tree(docs, payload / "docs")
    android_readme = ROOT / "android" / "README.md"
    if android_readme.is_file():
        (payload / "android").mkdir(exist_ok=True)
        shutil.copy2(android_readme, payload / "android" / "README.md")
    icon = ROOT / "assets" / "psxrecomp.png"
    if icon.is_file():
        (payload / "assets").mkdir(exist_ok=True)
        shutil.copy2(icon, payload / "assets" / "psxrecomp.png")
        shutil.copy2(icon, payload / "WinningEleven2001Recomp.png")
    preview = ROOT / "assets" / "icon.png"
    if preview.is_file():
        (payload / "assets").mkdir(exist_ok=True)
        shutil.copy2(preview, payload / "assets" / "icon.png")
    for path in payload.rglob("*"):
        if path.name == "openbios.bin":
            continue
        if path.suffix.lower() in FORBIDDEN_SUFFIXES or path.name.upper().startswith("SCPH"):
            raise SystemExit(f"refusing to package game or BIOS dump: {path}")
        if path.name in {"settings.toml", "state.toml", "disc.cfg", "bios.cfg"}:
            raise SystemExit(f"refusing to package player state: {path}")


def write_zip(folder: Path, archive: Path, arc_root: str | None) -> None:
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                rel = path.relative_to(folder).as_posix()
                zf.write(path, f"{arc_root}/{rel}" if arc_root else rel)


def write_tar(folder: Path, archive: Path) -> None:
    if archive.exists():
        archive.unlink()
    with tarfile.open(archive, "w:xz") as tf:
        tf.add(folder, arcname=folder.name)


def write_sha256(archive: Path) -> Path:
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_name(archive.name + ".sha256")
    sidecar.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    return sidecar


def stamp_plist(ver: str) -> str:
    text = (ROOT / "packaging" / "macos" / "Info.plist").read_text(encoding="utf-8")
    for key in ("CFBundleShortVersionString", "CFBundleVersion"):
        text, count = re.subn(
            rf"(<key>{key}</key>\s*<string>)[^<]+",
            rf"\g<1>{ver}",
            text,
            count=1,
        )
        if count != 1:
            raise SystemExit(f"Info.plist is missing {key}")
    return text


def package_macos(payload: Path, out_dir: Path, ver: str) -> Path:
    app = out_dir / f"{EXE}.app"
    if app.exists():
        shutil.rmtree(app)
    macos = app / "Contents" / "MacOS"
    resources = app / "Contents" / "Resources"
    macos.mkdir(parents=True)
    resources.mkdir(parents=True)
    (app / "Contents" / "Info.plist").write_text(stamp_plist(ver), encoding="utf-8")
    icns = ROOT / "assets" / "AppIcon.icns"
    if not icns.is_file():
        raise SystemExit(f"missing macOS icon: {icns}")
    shutil.copy2(icns, resources / "AppIcon.icns")
    for item in payload.iterdir():
        target = macos / item.name
        if item.is_dir():
            copy_tree(item, target)
        else:
            shutil.copy2(item, target)
    # The launcher looks for recomplauncher.json beside the app, at the zip root.
    zip_root = out_dir / "macos-zip"
    if zip_root.exists():
        shutil.rmtree(zip_root)
    zip_root.mkdir()
    shutil.copytree(app, zip_root / app.name)
    shutil.copy2(ROOT / "recomplauncher.json", zip_root / "recomplauncher.json")
    shutil.copy2(ROOT / "README.md", zip_root / "README.md")
    preview = ROOT / "assets" / "icon.png"
    if preview.is_file():
        (zip_root / "assets").mkdir(exist_ok=True)
        shutil.copy2(preview, zip_root / "assets" / "icon.png")
    shutil.copy2(ROOT / "CHANGELOG.md", zip_root / "CHANGELOG.md")
    if (ROOT / "docs").is_dir():
        copy_tree(ROOT / "docs", zip_root / "docs")
    if (ROOT / "android" / "README.md").is_file():
        (zip_root / "android").mkdir(exist_ok=True)
        shutil.copy2(ROOT / "android" / "README.md", zip_root / "android" / "README.md")
    archive = out_dir / f"{EXE}-v{ver}-{host_tag()}.zip"
    write_zip(zip_root, archive, None)
    write_sha256(archive)
    return archive


def package_windows(payload: Path, out_dir: Path, ver: str) -> Path:
    archive = out_dir / f"{EXE}-v{ver}-windows-x64.zip"
    write_zip(payload, archive, f"{EXE}-v{ver}")
    write_sha256(archive)
    return archive


def package_linux(payload: Path, out_dir: Path, ver: str) -> list[Path]:
    folder = out_dir / f"{EXE}-v{ver}-linux"
    if folder.exists():
        shutil.rmtree(folder)
    copy_tree(payload, folder)
    tarball = out_dir / f"{EXE}-v{ver}-{host_tag()}.tar.xz"
    write_tar(folder, tarball)
    write_sha256(tarball)
    made = [tarball]
    appimagetool = shutil.which("appimagetool")
    if not appimagetool:
        print("appimagetool not found; wrote the Linux tarball only")
        return made
    appdir = out_dir / f"{EXE}.AppDir"
    if appdir.exists():
        shutil.rmtree(appdir)
    (appdir / "usr" / "bin").mkdir(parents=True)
    for item in payload.iterdir():
        dest = appdir / "usr" / "bin" / item.name
        if item.is_dir():
            copy_tree(item, dest)
        else:
            shutil.copy2(item, dest)
    shutil.copy2(ROOT / "recomplauncher.json", appdir / "recomplauncher.json")
    shutil.copy2(ROOT / "packaging" / "linux" / "AppRun", appdir / "AppRun")
    os.chmod(appdir / "AppRun", os.stat(appdir / "AppRun").st_mode | stat.S_IEXEC)
    shutil.copy2(ROOT / "packaging" / "linux" / "WinningEleven2001Recomp.desktop",
                 appdir / "WinningEleven2001Recomp.desktop")
    icon = ROOT / "assets" / "psxrecomp.png"
    if not icon.is_file():
        icon = payload / "assets" / "psxrecomp.png"
    if icon.is_file():
        shutil.copy2(icon, appdir / "WinningEleven2001Recomp.png")
        shutil.copy2(icon, folder / "WinningEleven2001Recomp.png")
    image = out_dir / f"{EXE}-v{ver}-linux-x86_64.AppImage"
    env = os.environ.copy()
    env["ARCH"] = "x86_64"
    subprocess.check_call([appimagetool, str(appdir), str(image)], env=env)
    write_sha256(image)
    made.append(image)
    return made


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-dir", default="build/release")
    parser.add_argument("--out-dir", default="dist")
    args = parser.parse_args()
    build_dir = (ROOT / args.build_dir).resolve()
    out_dir = (ROOT / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = out_dir / "payload"
    stage_payload(build_dir, payload)
    ver = version()
    system = platform.system()
    archives: list[Path]
    if system == "Darwin":
        archives = [package_macos(payload, out_dir, ver)]
    elif system == "Windows":
        archives = [package_windows(payload, out_dir, ver)]
    else:
        archives = package_linux(payload, out_dir, ver)
    for path in archives:
        print(path)
        print(path.with_name(path.name + ".sha256"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
