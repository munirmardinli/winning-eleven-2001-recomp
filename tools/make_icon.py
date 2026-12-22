#!/usr/bin/env python3
"""Draw the title icon and write PNG, ICO, and macOS ICNS sources.

The artwork is original. It does not use Konami, J.League, or club marks.
"""
from __future__ import annotations

import math
import struct
import subprocess
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SIZE = 1024


def write_png(path: Path, width: int, height: int, rgba: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = b"".join(b"\x00" + rgba[y * width * 4:(y + 1) * width * 4] for y in range(height))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def put(pixels: bytearray, size: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if not (0 <= x < size and 0 <= y < size):
        return
    i = (y * size + x) * 4
    sr, sg, sb, sa = color
    if sa <= 0:
        return
    if sa >= 255 or pixels[i + 3] == 0:
        pixels[i:i + 4] = bytes((sr, sg, sb, sa if pixels[i + 3] == 0 else 255))
        if pixels[i + 3] == 0:
            pixels[i + 3] = sa
        return
    inv = 255 - sa
    pixels[i] = (sr * sa + pixels[i] * inv) // 255
    pixels[i + 1] = (sg * sa + pixels[i + 1] * inv) // 255
    pixels[i + 2] = (sb * sa + pixels[i + 2] * inv) // 255
    pixels[i + 3] = 255


def rounded_alpha(x: float, y: float, size: int, radius: float) -> float:
    dx = min(x, size - 1 - x)
    dy = min(y, size - 1 - y)
    if dx >= radius or dy >= radius:
        return 1.0
    cx = radius if x < radius else size - 1 - radius
    cy = radius if y < radius else size - 1 - radius
    dist = math.hypot(x - cx, y - cy)
    if dist <= radius - 1.2:
        return 1.0
    if dist >= radius + 0.4:
        return 0.0
    return max(0.0, min(1.0, (radius + 0.4 - dist) / 1.6))


def in_poly(x: float, y: float, pts: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(pts) - 1
    for i, (xi, yi) in enumerate(pts):
        xj, yj = pts[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def pentagon(cx: float, cy: float, radius: float, rot: float) -> list[tuple[float, float]]:
    return [
        (
            cx + radius * math.cos(rot + i * 2 * math.pi / 5),
            cy + radius * math.sin(rot + i * 2 * math.pi / 5),
        )
        for i in range(5)
    ]


DIGITS = {
    "2": ["111", "001", "111", "100", "111"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
}


def draw_year(pixels: bytearray, size: int) -> None:
    scale = max(2, size // 72)
    text = "2001"
    width = len(text) * 4 * scale
    left = (size - width) // 2
    top = int(size * 0.79)
    for n, ch in enumerate(text):
        for ry, row in enumerate(DIGITS[ch]):
            for rx, bit in enumerate(row):
                if bit != "1":
                    continue
                for yy in range(scale):
                    for xx in range(scale):
                        put(pixels, size, left + n * 4 * scale + rx * scale + xx,
                            top + ry * scale + yy, (232, 196, 92, 255))


def render(size: int) -> bytes:
    pixels = bytearray(size * size * 4)
    radius = size * 0.18
    cx = (size - 1) / 2
    ball_cy = size * 0.43
    ball_r = size * 0.29
    center = pentagon(cx, ball_cy, ball_r * 0.33, -math.pi / 2)
    outers = []
    for k in range(5):
        ang = -math.pi / 2 + k * 2 * math.pi / 5
        outers.append(pentagon(cx + math.cos(ang) * ball_r * 0.62,
                               ball_cy + math.sin(ang) * ball_r * 0.62,
                               ball_r * 0.19, ang))
    for y in range(size):
        for x in range(size):
            alpha = rounded_alpha(x + 0.5, y + 0.5, size, radius)
            if alpha <= 0:
                continue
            t = y / size
            glow = max(0.0, 1.0 - math.hypot(x - cx, y - size * 0.80) / (size * 0.46))
            base = (
                min(255, int(12 + 10 * (1 - t) + 16 * glow)),
                min(255, int(30 + 16 * (1 - t) + 78 * glow)),
                min(255, int(62 + 18 * (1 - t) + 24 * glow)),
                int(255 * alpha),
            )
            put(pixels, size, x, y, base)
            dx = x + 0.5 - cx
            dy = y + 0.5 - ball_cy
            dist = math.hypot(dx, dy)
            if dist <= ball_r:
                shade = 0.80 + 0.20 * max(0.0, 1.0 - math.hypot(dx + ball_r * 0.28, dy + ball_r * 0.32) / (ball_r * 1.5))
                color = (int(242 * shade), int(244 * shade), int(236 * shade), 255)
                if in_poly(x + 0.5, y + 0.5, center) or any(in_poly(x + 0.5, y + 0.5, p) for p in outers):
                    color = (22, 26, 32, 255)
                put(pixels, size, x, y, color)
            elif dist <= ball_r + size * 0.016:
                put(pixels, size, x, y, (214, 170, 68, 255))
    draw_year(pixels, size)
    return bytes(pixels)


def write_ico(path: Path, png_by_size: dict[int, bytes]) -> None:
    sizes = sorted(png_by_size)
    offset = 6 + 16 * len(sizes)
    entries = []
    payload = b""
    for size in sizes:
        data = png_by_size[size]
        dim = 0 if size >= 256 else size
        entries.append(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset))
        payload += data
        offset += len(data)
    path.write_bytes(struct.pack("<HHH", 0, 1, len(sizes)) + b"".join(entries) + payload)


def scale_png(src: Path, dest: Path, size: int) -> None:
    tmp = dest.with_name(dest.stem.replace("@", "_") + ".scale.png")
    subprocess.check_call(
        ["sips", "-z", str(size), str(size), str(src), "--out", str(tmp)],
        stdout=subprocess.DEVNULL,
    )
    tmp.replace(dest)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    master = ASSETS / "icon-1024.png"
    write_png(master, SIZE, SIZE, render(SIZE))
    scale_png(master, ASSETS / "psxrecomp.png", 512)
    scale_png(master, ASSETS / "icon.png", 512)
    scale_png(master, ASSETS / "WinningEleven2001Recomp.png", 512)

    iconset = ASSETS / "AppIcon.iconset"
    iconset.mkdir(exist_ok=True)
    mapping = {
        "icon_16x16.png": 16,
        "diana.k@example.org": 32,
        "icon_32x32.png": 32,
        "ivan.p@example.net": 64,
        "icon_128x128.png": 128,
        "wendy.h@example.net": 256,
        "icon_256x256.png": 256,
        "wendy.h@example.net": 512,
        "icon_512x512.png": 512,
        "walt.e@example.net": 1024,
    }
    for name, size in mapping.items():
        dest = iconset / name
        if size == 1024:
            dest.write_bytes(master.read_bytes())
        else:
            scale_png(master, dest, size)
    missing = [name for name in mapping if not (iconset / name).is_file()]
    if missing:
        raise SystemExit("iconset incomplete: " + ", ".join(missing))
    try:
        subprocess.check_call(["iconutil", "-c", "icns", str(iconset), "-o", str(ASSETS / "AppIcon.icns")])
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            "iconutil rejected the iconset. Re-run outside a sandbox that hides "
            "retina filenames, then check assets/AppIcon.icns."
        ) from exc
    for leftover in iconset.iterdir():
        leftover.unlink()
    iconset.rmdir()

    ico_pngs = {}
    for size in (16, 32, 48, 64, 128, 256):
        tmp = ASSETS / f".icon-{size}.png"
        scale_png(master, tmp, size)
        ico_pngs[size] = tmp.read_bytes()
        tmp.unlink()
    write_ico(ASSETS / "psxrecomp.ico", ico_pngs)
    print(ASSETS / "icon.png")


if __name__ == "__main__":
    main()
