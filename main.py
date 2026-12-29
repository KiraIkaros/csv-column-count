#!/usr/bin/env python3
"""CSV column counter.

Reads the only file in the input directory and writes, for each input
line, the number of fields in that line to a file with the same id and
a ``.out`` extension in the output directory.

Field boundaries are commas (U+002C) that occur while not inside
double quotes (U+0022).  A double quote toggles the in-quotes flag,
except that a double quote immediately followed by another double
quote while inside quotes consumes both as a literal and leaves the
flag on.  The flag resets at the start of every line.  Every other
byte is ordinary, so the input is processed as raw bytes and no
decoding (or BOM / lookalike handling) is ever needed.

Directories come from the MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
environment variables, defaulting to /input and /output.

Why the fast paths are equivalent to the literal scanner
---------------------------------------------------------
The flag only matters at commas.  An escaped pair ``""`` contains no
comma, and consuming it while staying inside quotes leaves the flag
exactly as toggling twice would.  Hence at every comma the flag is
simply the parity of the number of quote bytes before it on the line:
a comma is a boundary iff an even number of quotes precede it.

Two byte-level implementations of that rule are used, chosen by the
average line length (benchmarked crossover is around 96 bytes/line;
each path wins clearly in its own regime and both run in well under
a second on the largest specified inputs):

* Many short lines: two C-speed regex substitutions delete every
  quoted span -- first ``"..."`` pairs (quotes pair up in order
  within a line, since the pattern cannot cross a LF), then, if a
  line had an odd number of quotes, the final unmatched quote and
  the rest of that line.  The commas that remain are exactly the
  boundary commas, counted per line with ``bytes.count`` via ``map``.
* Few long lines: split each line on quote bytes; the segments
  alternate outside/inside quotes, so boundary commas are the commas
  in the even-indexed segments.  Lines without a comma (answer 1)
  or without a quote (all commas count) skip the split.
"""

import os
import re
import sys
from itertools import repeat

_QUOTED_PAIR = re.compile(rb'"[^"\n]*"')
_QUOTED_TAIL = re.compile(rb'"[^\n]*')

# Pre-rendered field counts for boundary-comma counts 0..4095; larger
# counts (a line may hold tens of thousands of commas) are formatted
# on demand.
_FIELD_BYTES = [str(n + 1).encode("ascii") for n in range(4096)]
_CACHE_SIZE = len(_FIELD_BYTES)


def _format(boundary_commas):
    """Render a list of per-line boundary-comma counts as output bytes."""
    cache = _FIELD_BYTES
    size = _CACHE_SIZE
    parts = [
        cache[c] if c < size else str(c + 1).encode("ascii")
        for c in boundary_commas
    ]
    return b"\n".join(parts) + b"\n"


def _counts_whole_file(data: bytes):
    """Boundary-comma counts via regex deletion of quoted spans.

    ``data`` must end with a LF.
    """
    if b'"' in data:
        data = _QUOTED_TAIL.sub(b"", _QUOTED_PAIR.sub(b"", data))
    lines = data.split(b"\n")
    lines.pop()  # artifact after the terminating LF
    return list(map(bytes.count, lines, repeat(b",")))


def _counts_per_line(data: bytes):
    """Boundary-comma counts by splitting each line on quote bytes.

    ``data`` must end with a LF.
    """
    lines = data.split(b"\n")
    lines.pop()  # artifact after the terminating LF
    counts = []
    append = counts.append
    count = bytes.count
    for line in lines:
        if b"," not in line:
            append(0)
        elif b'"' not in line:
            append(line.count(b","))
        else:
            append(sum(map(count, line.split(b'"')[::2], repeat(b","))))
    return counts


def process(data: bytes) -> bytes:
    """Map raw input bytes to raw output bytes (one count per line)."""
    if not data:
        return b""
    if not data.endswith(b"\n"):
        # The format guarantees one trailing LF; tolerate its absence
        # by treating the tail as a final unterminated line.
        data += b"\n"
    if b"," not in data:
        # No comma anywhere: every line has exactly one field.  The
        # LF count is the line count (a file ending in two LFs has an
        # empty last line, which this counts correctly).
        return b"1\n" * data.count(b"\n")
    n_lines = data.count(b"\n")
    if len(data) < 96 * n_lines:
        counts = _counts_whole_file(data)
    else:
        counts = _counts_per_line(data)
    return _format(counts)


def main() -> int:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = [
        name
        for name in sorted(os.listdir(input_dir))
        if os.path.isfile(os.path.join(input_dir, name))
    ]
    if len(names) != 1:
        print(f"expected exactly one input file, found {len(names)}",
              file=sys.stderr)
        return 1
    name = names[0]

    with open(os.path.join(input_dir, name), "rb") as fh:
        data = fh.read()

    os.makedirs(output_dir, exist_ok=True)
    out_name = os.path.splitext(name)[0] + ".out"
    with open(os.path.join(output_dir, out_name), "wb") as fh:
        fh.write(process(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
