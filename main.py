"""The corgi astronaut, in one square picture.

A cheerful corgi in a tiny astronaut spacesuit floats in zero
gravity beside a round window overlooking Earth, slurping
instant ramen with chopsticks while broth droplets, a floating
egg half and narutomaki slices drift around it.

This program checks the picture is a complete 1024x1024 PNG
inside the contest limits, then copies it to the output
directory unchanged, so both grader runs write the same bytes.
"""

import os
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1_048_576


def png_dimensions(data):
    """Read width and height from a PNG's IHDR chunk."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry picture is not a PNG")
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    if struct.unpack(">I", data[8:12])[0] != 13:
        raise ValueError("IHDR chunk has the wrong length")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data):
    """Reject anything the gate would reject, before writing."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, cap is {MAX_BYTES}")
    size = png_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"picture is {size[0]}x{size[1]}, need 1024x1024")
    bit_depth, colour_type = data[24], data[25]
    if bit_depth not in (1, 2, 4, 8, 16) or colour_type not in (0, 2, 3, 4, 6):
        raise ValueError("picture IHDR names an impossible pixel format")
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise ValueError("picture does not end with a complete IEND chunk")
    return data


def output_path():
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main():
    source = Path(__file__).with_name("entry.png")
    data = validate(source.read_bytes())
    target = output_path()
    target.write_bytes(data)
    if target.read_bytes() != data:
        raise ValueError("written picture differs from the original")
    print(f"picture saved to {target} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
