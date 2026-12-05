"""The excuse you blurt out after wiping production.

Writes one single-line excuse to /output/entry.txt: the line a developer
blurts out in the first second after deleting the production database.

The entry is plain UTF-8 text of 1 to 140 characters, one line only.
The program takes no input, needs no network and always writes the
same line, so the result is fully deterministic. After writing, it
reads the file back and checks the content matches the excuse exactly,
so a silent write failure can never pass as a good entry.
"""

import argparse
import os
import sys

# The entry: one excuse, blurted the instant prod is gone.
EXCUSE = (
    "Good news: the slow queries are fixed \u2014 there are no queries "
    "anymore. No users either, but the queries are fast."
)

DEFAULT_OUTPUT = "/output/entry.txt"

MIN_LENGTH = 1
MAX_LENGTH = 140


def check_line(line):
    """Make sure the entry is a single line within the length limit."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            "entry is %d characters, but a one-line entry must be "
            "%d-%d characters" % (len(line), MIN_LENGTH, MAX_LENGTH)
        )


def write_entry(path):
    """Write the excuse to path, then read it back to verify it."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(EXCUSE + "\n")
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != EXCUSE + "\n":
        raise ValueError("output file does not match the excuse")
    return len(EXCUSE)


def main(argv=None):
    """Validate the excuse, write it out, and report its length."""
    parser = argparse.ArgumentParser(
        description="Write the production-wipe excuse to a text file."
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="where to write the entry (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    check_line(EXCUSE)
    count = write_entry(args.output)
    print("wrote %d characters to %s" % (count, args.output))


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
