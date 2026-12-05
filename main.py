#!/usr/bin/env python3
"""Deliver this entry's one-star cat review as ``entry.txt``.

The review text lives in this program as the constant REVIEW below.
Running the program writes it, byte for byte, into the output
directory named by the MAKEFUN_OUTPUT_DIR environment variable
(``/output`` when the variable is unset).

The text is the whole entry: a house cat's one-star verdict on its
owner's work-from-home setup, 127 characters long, inside the gate's
1-to-130-character limit. The write lands through a scratch file in
the same directory followed by an atomic ``os.replace``, and the
delivered bytes are checked against the source text before the
program exits. The delivered file is left readable by everyone
(mode 0644): the collector that picks the outputs up runs as a
different user.
"""

import os
import sys
import tempfile
from pathlib import Path

NAME = "entry.txt"
REVIEW = (
    "One star. He types on my keyboard bed, hogs my chair for calls, "
    "feeds me after his meetings. I sat on the laptop. Meeting over."
)


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / NAME
    data = REVIEW.encode("utf-8")

    fd, tmp_name = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as dst:
            dst.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    os.chmod(target, 0o644)

    if target.read_bytes() != data:
        target.unlink(missing_ok=True)
        print("error: delivered file does not match source text", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
