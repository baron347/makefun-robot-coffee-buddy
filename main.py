#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy - make.fun entry.

Writes one square PNG picture (1024 x 1024 pixels, under 1 MiB) of the
cutest tiny robot buddy holding a cup of coffee to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (default ``/output``).

The picture is an original artwork made for this entry and shipped in this
repository as ``assets/robot-coffee-buddy.png``: a little round teal robot
with big glowing amber eyes and a happy smile, holding a steaming cup of
coffee with both hands, on a warm cream background. Clean rounded shapes,
warm cozy palette, readable at a glance as a game icon.

This program does no network access, no randomness and no model calls: it
copies the shipped bytes verbatim, so every run writes byte-identical
output. It validates the picture before writing (PNG signature, square,
at most 1024 x 1024 pixels, at most 1 MiB) and refuses to write anything
that fails the competition's gate.
"""

import hashlib
import os
import struct
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "assets", "robot-coffee-buddy.png")
MAX_BYTES = 1_048_576
MAX_PIXELS = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_asset() -> bytes:
    """Read the shipped picture bytes."""
    with open(ASSET, "rb") as handle:
        return handle.read()


def check_gate(data: bytes) -> None:
    """Refuse any picture that fails the competition's gate."""
    if len(data) > MAX_BYTES:
        raise SystemExit(f"picture is {len(data)} bytes, over 1 MiB")
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit("picture is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    if width != height:
        raise SystemExit(f"picture is {width}x{height}, not square")
    if width > MAX_PIXELS or height > MAX_PIXELS:
        raise SystemExit(f"picture is {width}x{height}, over 1024x1024")


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = read_asset()
    check_gate(data)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(data)
    # Verify what landed on disk: re-read and compare byte for byte, so a
    # partial write or a stray file can never pass as a good entry.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise SystemExit(f"{out_path} does not match the shipped picture")
    width, height = struct.unpack(">II", data[16:24])
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out_path} ({width}x{height}, {len(data)} bytes, "
          f"sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
