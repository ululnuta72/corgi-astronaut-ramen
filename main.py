"""Zero-gravity ramen, delivered as one square PNG.

The picture shows a round corgi astronaut drifting inside a
space station, chopsticks lifting instant noodles from a cup
while droplets of broth, a halved egg and pink-swirled fish
cake slices float around its helmet. Earth fills the round
window behind it.

Running this file verifies the bundled picture really is a
complete 1024 by 1024 PNG within the size cap, then places a
byte-identical copy in the output folder. Nothing is resized,
re-encoded or otherwise altered, so every run produces exactly
the same file.
"""

import os
import struct
import zlib
from pathlib import Path

SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])
SIDE = 1024
BYTE_CAP = 1024 * 1024


def walk_chunks(blob):
    """Yield (kind, payload) for each PNG chunk, checking CRCs."""
    if blob[:8] != SIGNATURE:
        raise ValueError("the bundled picture lacks a PNG signature")
    cursor = 8
    while cursor + 8 <= len(blob):
        length = struct.unpack(">I", blob[cursor:cursor + 4])[0]
        kind = blob[cursor + 4:cursor + 8]
        payload = blob[cursor + 8:cursor + 8 + length]
        stored_crc = struct.unpack(
            ">I", blob[cursor + 8 + length:cursor + 12 + length])[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != stored_crc:
            raise ValueError(f"chunk {kind!r} fails its CRC check")
        yield kind, payload
        cursor += 12 + length
        if kind == b"IEND":
            if cursor != len(blob):
                raise ValueError("extra bytes trail after the IEND chunk")
            break
    else:
        raise ValueError("the picture ends before its IEND chunk")


def check_picture(blob):
    """Confirm size, dimensions and completeness of the PNG."""
    if len(blob) > BYTE_CAP:
        raise ValueError(f"{len(blob)} bytes exceeds the {BYTE_CAP} cap")
    kinds = []
    for kind, payload in walk_chunks(blob):
        kinds.append(kind)
        if kind == b"IHDR":
            width, height = struct.unpack(">II", payload[:8])
            if (width, height) != (SIDE, SIDE):
                raise ValueError(f"expected {SIDE}x{SIDE}, got {width}x{height}")
    if kinds[0] != b"IHDR" or kinds[-1] != b"IEND" or b"IDAT" not in kinds:
        raise ValueError(f"unexpected chunk layout: {kinds}")
    return blob


def destination():
    """Where the graded copy belongs, creating the folder first."""
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main():
    beside_me = Path(__file__).resolve().parent / "entry.png"
    picture = check_picture(beside_me.read_bytes())
    target = destination()
    target.write_bytes(picture)
    if target.read_bytes() != picture:
        raise ValueError("the copy on disk differs from the source")
    print(f"saved {target} - {len(picture)} bytes, {SIDE}x{SIDE} PNG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
