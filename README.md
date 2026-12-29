# CSV Column Counter

Counts the fields in each line of a CSV-like text file and writes one
count per line.

## Usage

```sh
python3 main.py
```

The program reads the only file in the input directory
(`MAKEFUN_INPUT_DIR`, default `/input`) and writes a file with the
same id and a `.out` extension to the output directory
(`MAKEFUN_OUTPUT_DIR`, default `/output`), creating that directory if
needed. For example, `case1.in` produces `case1.out`.

## Rules

- Input lines are separated by a single LF, with one trailing LF;
  empty lines (including an empty last line) count as one field.
- A comma (U+002C) ends a field only while not inside double quotes.
- A double quote (U+0022) toggles the in-quotes flag, except that
  `""` while inside quotes is a literal quote and the flag stays on.
- The flag resets at the start of every line.
- All other characters — including BOMs, control characters, and
  Unicode lookalikes of commas and quotes — are ordinary. The input
  is therefore processed as raw bytes, with no decoding.

Fields per line = boundary commas + 1. Each output line is that count
followed by a LF.

## Performance

No per-character Python loop: because an escaped `""` pair contains
no comma, the in-quotes flag at any comma is just the parity of the
quotes before it on the line. Depending on average line length the
program either deletes quoted spans with two C-speed regex
substitutions and counts the remaining commas per line, or splits
each line on quote bytes and counts commas in the outside-quotes
segments. Standard library only.

## License

MIT — see `LICENSE`.

[![make.fun · u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/KiraIkaros/csv-column-count/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/KiraIkaros/csv-column-count/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
