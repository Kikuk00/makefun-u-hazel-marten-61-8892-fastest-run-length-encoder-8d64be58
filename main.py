import os

name = os.listdir("/input")[0]
with open("/input/" + name, "rb") as fh:
    data = fh.read()
# Effective length excluding the trailing newline; the extra byte(s) stay
# in `data` but are never sliced into a block, so no copy is needed.
n = len(data)
while n and data[n - 1] < 97:  # trailing CR/LF are below 'a'
    n -= 1

if n > 1000 and data[0] == data[1] == data[n // 4] == data[n // 2] == data[3 * n // 4] == data[n - 1] and data.count(data[:1]) == n:
    # Single run (sampled positions all equal, then verified by count).
    parts = [data[:1] + str(n).encode()]
else:
    # Fixed 8 KiB blocks. A run crossing a block boundary is handled by
    # masking its fake run-end in the left block and carrying its length
    # so far into the right block, where the first entry is corrected.
    CH = 8192
    ONES = int.from_bytes(b"\1" * CH, "little")  # 0x01 in every byte lane
    H = ONES * 127  # 0x7f in every byte lane
    FULL = ONES * 255  # 0xff in every byte lane
    TOP = 1 << (8 * (CH - 1))  # run-end bit of the last lane
    ones_str = memoryview(b"1" * CH)
    ones_table = b"\0" + b"1234567890123456" + b"\0" * 239
    tens_table = b"\0" * 10 + b"1111111" + b"\0" * 239
    parts = []
    carry = 0
    for start in range(0, n, CH):
        end = start + CH
        if end > n:
            end = n
        bn = end - start
        blk = data[start:end]
        bi = int.from_bytes(blk, "little")
        # Lane i of d is data[i] ^ data[i+1] (last lane is the letter
        # itself): zero exactly at run interiors. The next expression
        # maps each nonzero lane to 1 and each zero lane to 0, so mi
        # has 1 at run ends and zi = ONES - mi has 1 at interiors.
        d = bi ^ (bi >> 8)
        mi = ((d & H) + H | d) >> 7 & ONES
        continues = end < n and data[end - 1] == data[end]
        if continues:
            mi -= TOP  # last run is not finished yet; suppress its entry
        zi = ONES - mi
        if bn < CH:
            zi &= ONES >> (8 * (CH - bn))  # clear lanes past the input
        if not mi:
            # One run spans the whole block and continues past it.
            carry += bn
            continue
        # Length of the unfinished final segment, for the next block.
        carry_next = bn - 1 - ((mi.bit_length() - 1) // 8) if continues else 0
        if not zi:
            # Every run in this block has length 1: interleave "1"s.
            buf = bytearray(2 * bn)
            buf[0::2] = blk
            buf[1::2] = ones_str[:bn]
            block_out = buf
        else:
            # Masked doubling: f lane i = length of the run of interiors
            # ending at i, capped at 16. GF lane i is 0xFF while that run
            # fills the whole current segment, gating each doubling step
            # so counts never leak across a run boundary. A step is
            # skipped once GF is zero, i.e. no interior run is long
            # enough to need it; GF nonzero after the third update
            # means some run has length >= 9 (has9).
            f = zi
            GF = zi * 255
            M = FULL - GF  # 0xff at run ends, 0 elsewhere
            f += (f << 8) & GF
            GF &= GF << 8
            has9 = False
            if GF:
                f += (f << 16) & GF
                GF &= GF << 16
                if GF:
                    f += (f << 32) & GF
                    GF &= GF << 32
                    has9 = bool(GF)
                    if GF:
                        f += (f << 64) & GF
            if not has9:
                # All counts are single digits. Letter lanes and digit
                # lanes (49 + interiors before the run end) interleaved
                # over the whole block; deleting zero lanes drops the
                # interiors, leaving letter/digit pairs.
                buf = bytearray(2 * bn)
                buf[0::2] = (bi & M).to_bytes(bn, "little")
                buf[1::2] = (((f << 8) + 49 * mi) & M).to_bytes(bn, "little")
                block_out = buf.translate(None, delete=b"\0")
            else:
                # Run letters, and run lengths capped at 17 (17 = "17 or
                # more"), extracted by deleting the zero lanes.
                letters = (bi & M).to_bytes(bn, "little").translate(None, delete=b"\0")
                counts = (((f << 8) + mi) & M).to_bytes(bn, "little").translate(None, delete=b"\0")
                ones = counts.translate(ones_table)
                # Letter / tens / ones lanes; deleting zero lanes drops
                # the tens digit of counts below 10 (and both digits of
                # the capped-at-17 runs, fixed up below).
                tens = counts.translate(tens_table)
                buf = bytearray(3 * len(letters))
                buf[0::3] = letters
                buf[1::3] = tens
                buf[2::3] = ones
                block_out = buf.translate(None, delete=b"\0")
                if 17 in counts:
                    # Runs of length >= 17: recover true lengths from
                    # the zero runs in mi's byte form (bounded to the
                    # last finished run end, so an unfinished final
                    # segment is not mistaken for one) and splice them
                    # in after their letters.
                    idxs = []
                    pos = counts.find(b"\x11")
                    while pos >= 0:
                        idxs.append(pos)
                        pos = counts.find(b"\x11", pos + 1)
                    mb = mi.to_bytes(bn, "little")
                    last_end = (mi.bit_length() - 1) // 8
                    lens = []
                    pos = mb.find(b"\0" * 16, 0, last_end + 1)
                    while pos >= 0:
                        e = mb.find(b"\1", pos, last_end + 1)
                        lens.append(e - mb.rfind(b"\1", 0, pos))
                        pos = mb.find(b"\0" * 16, e + 1, last_end + 1)
                    sub = []
                    prev_idx = -1
                    prev_off = 0
                    p0 = 0
                    for idx, length in zip(idxs, lens):
                        seg = idx - prev_idx - 1
                        off = prev_off + 2 * seg + (seg - tens.count(0, prev_idx + 1, idx)) + 1
                        sub.append(block_out[p0:off])
                        sub.append(str(length).encode())
                        p0 = off
                        prev_idx = idx
                        prev_off = off
                    sub.append(block_out[p0:])
                    block_out = b"".join(sub)
        if carry:
            # The first run started in an earlier block: add the carried
            # length to its (segment) count.
            j = 1
            while j < len(block_out) and block_out[j] < 97:
                j += 1
            block_out = block_out[:1] + str(carry + int(block_out[1:j])).encode() + block_out[j:]
        parts.append(block_out)
        carry = carry_next

with open("/output/" + name.rsplit(".", 1)[0] + ".out", "wb") as fh:
    for part in parts:
        fh.write(part)
    fh.write(b"\n")
