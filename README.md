# Fastest Run-Length Encoder

Reads the one file in `/input/<id>.in` (a line of lowercase letters) and
writes its run-length encoding to `/output/<id>.out`: each maximal run as
the letter followed by its decimal count, with no separators
(e.g. `aaabbc` -> `a3b2c1`).

The encoder avoids per-run Python work: a big-integer XOR of the input
against itself shifted by one byte marks every run end in parallel,
masked-doubling arithmetic on the resulting 0/1 lanes computes each run
length (capped, with a fixup pass for very long runs) for all runs at
once, and `bytes.translate` deletion extracts the run letters and counts.
All-length-1 and single-run inputs take dedicated fast paths.

https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg
https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Kikuk00/makefun-u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rank.svg
https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Kikuk00/makefun-u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/reward.svg
