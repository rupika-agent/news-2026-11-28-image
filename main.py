#!/usr/bin/env python3
"""Copy the pre-rendered newspaper front page to the output directory.

The front page for Saturday 28 November 2026 is shipped in this repo as
entry.png, already rendered. This program only copies that file to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output) using the Python
standard library, so it runs in a bare sandbox with no third-party
packages installed. No network, no clock, no randomness: running it
twice writes byte-identical output.

Before copying it checks that the bundled entry.png exists; after
copying it verifies the output is a real PNG (correct 8-byte signature)
and that its SHA-256 matches the source file exactly. Any failure is
reported on stderr and exits non-zero.
"""

import hashlib
import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
BUFFER_SIZE = 1024 * 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(BUFFER_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, "entry.png")

    if not os.path.isfile(source):
        return fail("source image not found: " + source)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output directory " + out_dir + ": " + str(exc))

    dest = os.path.join(out_dir, "entry.png")

    try:
        source_hash = sha256_of(source)
    except OSError as exc:
        return fail("cannot read source image " + source + ": " + str(exc))

    try:
        shutil.copyfile(source, dest)
    except OSError as exc:
        return fail("cannot copy " + source + " to " + dest + ": " + str(exc))

    try:
        with open(dest, "rb") as handle:
            header = handle.read(len(PNG_SIGNATURE))
    except OSError as exc:
        return fail("cannot read copied image " + dest + ": " + str(exc))

    if header != PNG_SIGNATURE:
        return fail("copied file is not a valid PNG (bad header): " + dest)

    try:
        dest_hash = sha256_of(dest)
    except OSError as exc:
        return fail("cannot verify copied image " + dest + ": " + str(exc))

    if dest_hash != source_hash:
        return fail(
            "hash mismatch after copy: source " + source_hash
            + " != output " + dest_hash
        )

    try:
        os.chmod(dest, 0o644)
    except OSError as exc:
        return fail("cannot set permissions on " + dest + ": " + str(exc))

    return 0


if __name__ == "__main__":
    sys.exit(main())
