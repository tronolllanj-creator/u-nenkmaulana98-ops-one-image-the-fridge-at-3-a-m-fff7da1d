"""Entrypoint script to validate and output the fridge JPEG asset."""

import os
import struct
from pathlib import Path

MAX_BYTES = 1048576
MAX_DIM = 1024


def jpeg_dimensions(data):
    pos = 2
    length = len(data)
    while pos < length:
        if data[pos] != 0xFF:
            raise ValueError("Invalid JPEG marker")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9, 0x01):
            pos += 2
            continue
        if pos + 4 > length:
            raise ValueError("Truncated JPEG segment")
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC2):
            if pos + 9 > length:
                raise ValueError("Truncated SOF marker")
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + seg_len
    raise ValueError("No SOF marker found in JPEG")


def main():
    asset_path = Path(__file__).resolve().parent / "fridge.jpg"
    data = asset_path.read_bytes()

    if not (data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"):
        raise ValueError("Invalid JPEG SOI or EOI markers")
    if len(data) > MAX_BYTES:
        raise ValueError("JPEG exceeds maximum allowed size")

    width, height = jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError("JPEG dimensions exceed maximum allowed size")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)

    if out_dir != Path("/output"):
        try:
            Path("/output").mkdir(parents=True, exist_ok=True)
            Path("/output/entry.png").write_bytes(data)
        except OSError:
            pass

    print(f"Wrote {out_path}: {len(data)} bytes ({len(data) / 1024:.1f} KiB), {width}x{height} (from fridge.jpg)")


if __name__ == "__main__":
    main()
