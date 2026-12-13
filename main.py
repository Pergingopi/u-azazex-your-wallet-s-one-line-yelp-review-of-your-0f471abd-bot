#!/usr/bin/env python3
"""Publish a tired wallet's verdict on its owner.

The whole program is this: one fixed review line, checked against the
gate (a single UTF-8 line of 1 to 199 characters) and written to
entry.txt in the output folder. The grader reads /output/entry.txt;
OUTPUT_DIR points the same write at a scratch folder for local runs.
Nothing here leaves the Python standard library.
"""

import os
import shutil
import sys
import tempfile

# The review itself, in the wallet's own put-upon voice: the 2:07 a.m.
# impulse buy, the forgotten subscription, the shaken-out last coins.
REVIEW_LINE = (
    "1 star: he drained me at 2:07 a.m. for a $19 'limited' skin, "
    "still feeds a $12-a-month gym app untouched since spring, then "
    "shakes me for 'emergency snack' coins. I am the emergency."
)
LINE_LIMIT = 199
OUTPUT_NAME = "entry.txt"


def empty_folder(folder):
    """Delete the folder's contents one by one; keep the folder.

    The output folder may be a mount point, so it must survive even
    when everything a previous run left inside it has to go.
    """
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def publish_review(folder, line):
    """Put the review in folder as entry.txt, atomically.

    The line is staged in a temporary file inside the same folder,
    given mode 0644 (mkstemp alone would leave it 0600), and renamed
    over the final name, so a reader never sees a half-written file.
    """
    os.makedirs(folder, exist_ok=True)
    empty_folder(folder)
    fd, staging = tempfile.mkstemp(dir=folder, prefix=".review-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line)
        os.chmod(staging, 0o644)
        os.replace(staging, os.path.join(folder, OUTPUT_NAME))
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise


def check_review(line):
    """Refuse anything the gate would refuse, before writing a byte."""
    if not line.strip():
        raise ValueError("the review is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("the review must fit on one line")
    if len(line) > LINE_LIMIT:
        raise ValueError("the review runs past 199 characters")
    line.encode("utf-8")  # prove it can be stored as UTF-8
    return line


def main():
    destination = os.environ.get("OUTPUT_DIR", "/output")
    publish_review(destination, check_review(REVIEW_LINE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
