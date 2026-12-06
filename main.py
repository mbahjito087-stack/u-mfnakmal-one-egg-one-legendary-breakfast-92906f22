"""One Egg, One Legendary Breakfast — make.fun entry program.

Writes the finished breakfast photograph to /output/entry.png.

The photograph (breakfast.png, shipped in this repository) shows one
legendary breakfast built from a single egg: a golden cloud egg — one
whipped egg-white cloud with its single glossy yolk in the middle —
on toasted sourdough, with black coffee on a wooden table in warm
morning light. The program is fully deterministic: it copies the exact
bytes of the bundled image, validates the PNG gate (whole PNG, at most
1 MiB, at most 1024x1024 px), and writes them out. No network access,
no randomness, no environment input.
"""

import hashlib
import os
import struct
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "breakfast.png")
OUTPUT = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(data):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    length, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("not a PNG file (missing IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    with open(ASSET, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        raise SystemExit(f"image too large: {len(data)} bytes > {MAX_BYTES}")
    width, height = read_png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"image too big: {width}x{height} > {MAX_DIM}x{MAX_DIM}")

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as f:
        f.write(data)

    # Verify the round-trip: what landed on disk must be byte-identical
    # to the bundled asset, so a second run always reproduces the same
    # entry image.
    with open(OUTPUT, "rb") as f:
        written = f.read()
    if written != data:
        raise SystemExit("verification failed: output differs from asset")
    out_width, out_height = read_png_dimensions(written)
    if (out_width, out_height) != (width, height):
        raise SystemExit("verification failed: output dimensions changed")

    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {OUTPUT}: {len(data)} bytes, {width}x{height}, sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
