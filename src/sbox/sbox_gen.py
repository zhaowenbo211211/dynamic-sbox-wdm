"""Dynamic 8x8 S-Box generation scheme (dynamic S-Box generation), self-contained.

Pipeline (four steps of the document):

1. Special sequence -- ``alg:sbox_special_sequence``: start from
   ``First in {1..255}``, adjust ``Gen`` until ``gcd(Gen, 256) = 1`` (then the
   arithmetic progression mod 256 is a permutation of 0..255), emit
   ``First, First+Gen, ..., First+255*Gen (mod 256)``.

2. Initial S-Box -- ``alg:sbox_initial_generation``: repeatedly draw a PRNG
   number ``np``, take ``point = np mod S_length``, move
   ``Special_Sequence[point]`` into the S-Box (the element is removed from
   the pool, since ``S_length`` decrements -- this reading is the only one
   consistent with a bijective 8x8 S-Box).

3. Subblock exchanges: arrange the 256 entries as a 16x16 matrix and, twice,
   select two row indices and two column indices in {0..7} via the PRNG and
   exchange them within the top-left 8x8 subblock.

4. Filter (self-contained): check
   bijectivity and, by default (FILTER_MODE = "conjunctive"), the conjunctive
   criterion differential uniformity ``delta_S <= 10`` AND minimum cyclic
   adjacent gap ``Delta_S > 2`` (same predicate as the enumeration path);
   if the check fails, jump back to step 2 (rejection resampling on the same
   special sequence). Set FILTER_MODE = "legacy" to restore the
   delta_S-only criterion.

Also provided: bijectivity check, differential uniformity (DDT), and
nonlinearity via the Walsh spectrum.
"""

from __future__ import annotations

from math import gcd

import numpy as np

DELTA_MAX = 10  # document footnote: "We set the upper limit of delta_S at 10"
FILTER_MODE = "conjunctive"   # "conjunctive" (delta_S<=10 AND
                              # Delta_S>2) or "legacy" (delta_S<=10 only)


def min_cyclic_adjacent_gap(sbox):
    """Delta_S = min over the 256 cyclic adjacent pairs of
    |S_i - S_{i+1}| (linear 1x256 list, wrap-around pair included) -- the same
    predicate as the enumeration path's checkSbox."""
    s = list(sbox)
    return min(abs(a - b) for a, b in zip(s, s[1:] + s[:1]))


# ---------------------------------------------------------------- pipeline
def special_sequence(first: int, gen: int) -> tuple[list[int], int]:
    """Algorithm ``alg:sbox_special_sequence``; returns (sequence, gen_used).

    ``gen`` is incremented (mod 256, skipping 0) until coprime with 256.
    """
    if not 1 <= first <= 255:
        raise ValueError("First must be in {1, ..., 255}")
    gen %= 256
    while gcd(gen, 256) != 1:
        gen = (gen + 1) % 256
        if gen == 0:
            gen = 1
    seq = [first]
    temp = (first + gen) % 256
    for _ in range(255):
        seq.append(temp)
        temp = (temp + gen) % 256
    return seq, gen


def initial_sbox(seq: list[int], next_byte) -> list[int]:
    """Algorithm ``alg:sbox_initial_generation``.

    ``next_byte`` is a zero-argument callable returning PRNG integers.
    ``point = np mod S_length``; the drawn element is removed from the pool
    (bijectivity-preserving reading of the decrementing ``S_length``).
    """
    pool = list(seq)
    s = []
    for _ in range(256):
        np_ = next_byte()
        point = np_ % len(pool)
        s.append(pool.pop(point))
    return s


def column_exchanges(sbox: list[int], next_byte, times: int = 2) -> list[int]:
    """Step 3: 16x16 row-major arrangement + ``times`` exchange rounds inside
    the top-left 8x8 subblock (identical semantics to swapColumnRow.m).
    Each round consumes 4 PRNG bytes: row pair (columns 0..7) then column
    pair (rows 0..7); coincident indices are a no-op (no redraw)."""
    m = np.array(sbox, dtype=np.uint8).reshape(16, 16).copy()
    for _ in range(times):
        r1 = next_byte() % 8
        r2 = next_byte() % 8
        tmp = m[r1, 0:8].copy()
        m[r1, 0:8] = m[r2, 0:8]
        m[r2, 0:8] = tmp
        c1 = next_byte() % 8
        c2 = next_byte() % 8
        tmp = m[0:8, c1].copy()
        m[0:8, c1] = m[0:8, c2]
        m[0:8, c2] = tmp
    return m.reshape(-1).tolist()


# ---------------------------------------------------------------- criteria
def is_bijective(sbox) -> bool:
    """An 8x8 S-Box must be a permutation of {0, ..., 255}."""
    return sorted(int(v) for v in sbox) == list(range(256))


def differential_uniformity(sbox) -> int:
    """delta_S = max_{a != 0, b} #{x : S(x ^ a) ^ S(x) = b}  (document footnote)."""
    s = np.asarray(sbox, dtype=np.uint8)
    x = np.arange(256, dtype=np.uint8)
    delta = 0
    for a in range(1, 256):
        diff = s ^ s[x ^ a]
        counts = np.bincount(diff, minlength=256)
        delta = max(delta, int(counts.max()))
    return delta


def _fwht(v: np.ndarray) -> np.ndarray:
    """In-place iterative fast Walsh-Hadamard transform (length power of 2)."""
    h = 1
    n = v.shape[0]
    while h < n:
        v = v.reshape(-1, 2 * h)
        a = v[:, :h].copy()
        b = v[:, h:].copy()
        v[:, :h] = a + b
        v[:, h:] = a - b
        v = v.reshape(n)
        h *= 2
    return v


def nonlinearity(sbox) -> int:
    """Nonlinearity via the Walsh spectrum.

    NL(S) = 2^{n-1} - (1/2) * max_{a, b != 0} |sum_x (-1)^{a.x + b.S(x)}|
    for n = 8.
    """
    s = np.asarray(sbox, dtype=np.uint8)
    parity_table = np.array(
        [bin(i).count("1") & 1 for i in range(256)], dtype=np.int8)
    max_w = 0
    for b in range(1, 256):
        signs = 1 - 2 * parity_table[np.bitwise_and(s, b)]
        w = _fwht(signs.astype(np.int64))
        max_w = max(max_w, int(np.abs(w).max()))
    return 128 - max_w // 2


# ---------------------------------------------------------------- generator
def generate_sbox(next_byte, first=None, gen=None, delta_max: int = DELTA_MAX,
                  max_tries: int = 200):
    """Full four-step pipeline with rejection resampling.

    If ``first``/``gen`` are None they are drawn from the PRNG stream
    (First = 1 + byte mod 255, Gen = byte, adjusted by ``special_sequence``).

     adjudication (b): if a candidate fails ``max_tries`` attempts, it
    is discarded and a fresh (First, Gen) pair is drawn from the stream --
    the enumeration-path equivalent of "skip the candidate". ``max_tries``
    itself is unchanged (200).

    Returns (sbox, info) where info records first, gen_used, tries (total
    constructions across all consumed candidates), candidates (number of
    (First, Gen) pairs consumed), delta_S, Delta_S.
    """
    candidates = 0
    total_tries = 0
    while True:                       # candidate loop: redraw on exhaustion
        candidates += 1
        if first is None:
            first = 1 + next_byte() % 255
        if gen is None:
            gen = next_byte()
        seq, gen_used = special_sequence(first, gen)
        tries = 0
        exhausted = True
        while tries < max_tries:
            tries += 1
            total_tries += 1
            s = initial_sbox(seq, next_byte)
            s = column_exchanges(s, next_byte, times=2)
            if not is_bijective(s):
                continue  # cannot happen by construction, kept for safety
            #  optimization: evaluate the cheap Delta_S first (0.02 ms)
            # and short-circuit before the 1.75 ms DDT. The conjunctive
            # predicate is unchanged; only evaluation order differs, and no
            # stream bytes are consumed by either check, so the delivered
            # S-Box stream is bit-identical to the delta-first order.
            if FILTER_MODE == "conjunctive":
                gap = min_cyclic_adjacent_gap(s)
                if gap <= 2:
                    continue
            else:
                gap = None
            d = differential_uniformity(s)
            if d <= delta_max:
                return s, {"first": first, "gen": gen_used, "tries": total_tries,
                           "candidates": candidates, "delta_S": d,
                           "Delta_S": gap if gap is not None
                           else min_cyclic_adjacent_gap(s)}
        # candidate exhausted within max_tries: discard and redraw
        first = None
        gen = None


def self_test() -> None:
    seq, gen_used = special_sequence(7, 4)
    assert gen_used % 2 == 1 and gcd(gen_used, 256) == 1
    assert len(seq) == 256 and len(set(seq)) == 256

    rng = np.random.default_rng(42)

    def next_byte() -> int:
        return int(rng.integers(0, 256))

    s, info = generate_sbox(next_byte)
    assert is_bijective(s)
    assert info["delta_S"] <= DELTA_MAX
    nl = nonlinearity(s)
    assert 80 <= nl <= 120  # sanity band for random 8-bit permutations
    # AES S-Box as a known reference: delta = 4, NL = 112
    print(f"sbox_gen self-test OK (delta={info['delta_S']}, NL={nl}, "
          f"tries={info['tries']})")


if __name__ == "__main__":
    self_test()
