#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — entry program.

Writes the entry picture (entry.png, shipped in this repository) to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (falling back to ``$MAKEFUN_OUTPUT``,
then ``/output/entry.png``) byte-for-byte.

Deterministic: the output is an exact copy of the shipped file, so two
runs produce identical bytes. No network, no randomness, no clock —
only the Python standard library.

The program also asserts the competition gate itself before writing:
the picture must be a whole PNG, at most 1,048,576 bytes and at most
1024 x 1024 pixels (dimensions read from the PNG IHDR chunk with
``struct`` — no third-party image library needed).
"""

import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a PNG's IHDR chunk, or raise."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    # IHDR chunk: length (4 bytes) + type "IHDR" (4 bytes) + 13 bytes
    # of data, width and height first, each big-endian uint32.
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def output_path() -> Path:
    """Resolve the output directory the way the grader provides it."""
    out_dir = (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("MAKEFUN_OUTPUT")
        or "/output"
    )
    return Path(out_dir) / "entry.png"


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()

    width, height = png_dimensions(data)
    assert len(data) <= MAX_BYTES, (
        f"entry.png is {len(data)} bytes, over the 1,048,576-byte cap"
    )
    assert width <= MAX_WIDTH and height <= MAX_HEIGHT, (
        f"entry.png is {width}x{height}, over the 1024x1024 cap"
    )

    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)

    # Read-back check: the grader gates the file we actually wrote,
    # not the file we read, so confirm the copy is byte-for-byte
    # identical before reporting success.
    written = target.read_bytes()
    assert written == data, "output differs from shipped entry.png"
    assert len(written) <= MAX_BYTES, "written file over the byte cap"

    print(f"wrote {target} ({len(data)} bytes, {width}x{height} PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
