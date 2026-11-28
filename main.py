#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""news-image-20261128 entry (Python 3.13, standard library only).

The entry image is entry.png beside this file; the program copies it to
/output/entry.png and verifies it first: PNG signature, IHDR size
(1024x1024 max), every chunk CRC, and the 1 MiB cap. No network, no
third-party imports. Outside the grader, MAKEFUN_OUTPUT_DIR stands in
for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_W = 1024
MAX_H = 1024


def png_refusals(path):
    """Every gate limit entry.png is past, one line each; [] when within them."""
    found = []
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        return ["picture: cannot read entry.png (%s)" % exc]
    with open(path, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    if size > MAX_BYTES:
        found.append("picture cap: entry.png is %d bytes (max %d)" % (size, MAX_BYTES))
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        found.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
        return found
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_W or height > MAX_H:
        found.append("picture cap: entry.png is %dx%d pixels (max %dx%d)" % (width, height, MAX_W, MAX_H))
    # verify every PNG chunk CRC (whole-image check)
    pos = 8
    data = open(path, "rb").read()
    ok = True
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            ok = False
            break
        crc_stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        crc_calc = zlib.crc32(ctype + data[pos + 8:pos + 8 + length]) & 0xFFFFFFFF
        if crc_stored != crc_calc:
            ok = False
            break
        pos += 12 + length
        if ctype == b"IEND":
            break
    if not ok:
        found.append("picture: entry.png has a bad chunk (CRC or truncated data)")
    return found


def main():
    refusals = png_refusals(SRC)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(outdir, "entry.png"))
    if refusals:
        sys.stderr.write("main.py: copied entry.png, but the gate refuses it:\n")
        for line in refusals:
            sys.stderr.write("  %s\n" % line)
        return 0
    digest = hashlib.sha256(open(SRC, "rb").read()).hexdigest()
    sys.stderr.write("main.py: copied entry.png (sha256 %s)\n" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
