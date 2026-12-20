# Fastest Run-Length Encoder

Reads the one file in `/input/<id>.in` (a line of lowercase letters) and
writes its run-length encoding to `/output/<id>.out`: each maximal run as
the letter followed by its decimal count, with no separators
(e.g. `aaabbc` -> `a3b2c1`).

The input is processed in fixed 8 KiB blocks, carrying the length of a
run that crosses a block boundary into the next block. Within each
block, big-integer lane arithmetic marks every run end in parallel, and
masked doubling computes each run length for all runs at once, capped
at 16 interiors with a fixup pass that recovers the true length of
runs of 17 or more; `bytes.translate` deletion then extracts the run
letters and counts. A single-run input takes a dedicated fast path.

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Kikuk00/makefun-u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Kikuk00/makefun-u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
