"""ItWasntMeow: a cat who clearly did not knock over that mug.

The finished square picture ships with the repository as ``artwork.png``:
a ginger house cat sitting calmly on a sunlit kitchen counter beside a
knocked-over coffee mug, a glossy coffee spill, and a short trail of
coffee paw prints, wearing a wide-eyed expression of total innocence.

This entry program is standard-library only. It verifies the picture
against the competition gate (a whole PNG, at most 1024 by 1024 pixels
and at most 1 MiB) and copies it to ``entry.png`` inside the output
directory, so it runs unchanged in the grader sandbox
(``python3 -P -s main.py``) with no third-party packages and no network.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024  # 1 MiB gate limit
MAX_SIDE = 1024  # gate limit for width and height
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ARTWORK_NAME = "artwork.png"
ENTRY_NAME = "entry.png"


def check_png(path):
    """Return (width, height) if ``path`` is a gate-compliant PNG."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, outside the gate")
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if not (0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE):
        raise ValueError(f"{path} is {width}x{height}, outside the gate")
    return width, height


def clean_contents(directory):
    """Remove everything inside ``directory`` without removing it itself.

    The grader mounts the output directory as a volume, so the directory
    itself must never be deleted; only its contents are cleared.
    """
    os.makedirs(directory, exist_ok=True)
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def main():
    """Verify the artwork and write it as the entry picture."""
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ARTWORK_NAME)
    width, height = check_png(source)

    output_dir = os.environ.get("OUTPUT_DIR") or "/output"
    clean_contents(output_dir)
    destination = os.path.join(output_dir, ENTRY_NAME)
    if os.path.abspath(destination) != os.path.abspath(source):
        shutil.copyfile(source, destination)
    check_png(destination)
    print(
        f"wrote {destination} ({width}x{height}, "
        f"{os.path.getsize(destination)} bytes)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
