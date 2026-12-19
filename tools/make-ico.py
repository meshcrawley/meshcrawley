#!/usr/bin/env python3
"""Pack PNG files into a .ico with PNG-compressed entries.

Usage: python3 tools/make-ico.py site/favicon.ico icon-16.png icon-32.png icon-48.png
"""
import struct
import sys


def png_size(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    return struct.unpack(">II", data[16:24])


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out, *paths = sys.argv[1:]
    images = []
    for path in paths:
        with open(path, "rb") as f:
            images.append(f.read())

    header = struct.pack("<HHH", 0, 1, len(images))
    offset = len(header) + 16 * len(images)
    entries, body = b"", b""
    for data in images:
        width, height = png_size(data)
        entries += struct.pack(
            "<BBBBHHII",
            width % 256,  # 0 means 256
            height % 256,
            0,  # palette colours
            0,  # reserved
            1,  # colour planes
            32,  # bits per pixel
            len(data),
            offset + len(body),
        )
        body += data

    with open(out, "wb") as f:
        f.write(header + entries + body)


if __name__ == "__main__":
    main()
