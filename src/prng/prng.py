"""The two precision-adapted PRNGs.

* :func:`prng16` reproduces ``alg:prng_16bit`` -- single-pass truncation for
  16-bit (and higher) precision: drop the 4 high bits and the 2 low bits of
  the chaotic state word.

* :class:`PRNG8` reproduces ``alg:prng_8bit`` -- the overflow-aliasing
  generator for 8-bit precision.  Following the design specification: document, it "assumes a 32-bit
  arithmetic unit": the three accumulators are updated with 32-bit
  wrap-around, ``out_temp`` intentionally overflows 32 bits, and bits 12-19
  of the sum are extracted ("bits 12--19 are extracted to decorrelate the
  output from low-bit periodicities").  The design returns
  ``out_temp >> 12``; masking with 0xFF realizes the stated bit-12..19
  window.
"""

from __future__ import annotations

MASK32 = 0xFFFFFFFF

TRUNC_HEAD_BITS = 4  # Algorithm 3: number of truncated high bits
TRUNC_TAIL_BITS = 2  # Algorithm 3: number of truncated low bits


def prng16(x_n: int, bits_length: int = 16) -> int:
    """Algorithm 3 (``alg:prng_16bit``): truncation PRNG.

    temp_out = bitand(x_n, 2^(bits_length - 4) - 1); return temp_out >> 2.
    """
    temp_out = x_n & ((1 << (bits_length - TRUNC_HEAD_BITS)) - 1)
    return temp_out >> TRUNC_TAIL_BITS


class PRNG8:
    """Algorithm 4 (``alg:prng_8bit``): overflow-aliasing 8-bit PRNG.

    Static accumulators initialized to 1, per specification::

        x_temp <- x_n * x_temp^3      (mod 2^32)
        y_temp <- y_n * y_temp^2      (mod 2^32)
        z_temp <- z_n * z_temp        (mod 2^32)
        out_temp <- x_temp + y_temp + z_temp   (intentional 32-bit overflow)
        x_temp <- x_temp mod 256  (and same for y_temp, z_temp)
        return bits 12..19 of out_temp, i.e. (out_temp >> 12) & 0xFF

    Fixed-point absorbing-state pathology (documented deviation).
    Under *exact integer* arithmetic the 2-adic valuation of each
    accumulator is non-decreasing (v2(x_n * x_temp^3) = v2(x_n) +
    3*v2(x_temp) >= v2(x_temp)), so once an accumulator reaches
    0 mod 256 it stays 0 forever and the generator degenerates to a
    constant (verified: after ~10 steps at p = 8 the output of the
    unguarded generator is constant).  In floating-point arithmetic exact
    zero products have probability zero, which is why the authors' NIST
    results are unaffected; under fixed point the pathology is certain.

    Minimal deterministic adaptation used in this demo: the p-bit input
    words are forced odd (``x_n | 1``) before the products are formed.
    Odd x odd is odd, so every accumulator remains odd and non-zero for
    all time, the absorbing state is unreachable, and the algorithm's
    update structure (cubic/quadratic/linear mixing, 32-bit overflow,
    bits-12..19 extraction) is preserved verbatim.  A guard re-seeding a
    zero accumulator with bits 12..19 of its own 32-bit product (fallback
    1) is kept as a safety net and counts its interventions; with odd
    inputs it never fires.  The unguarded, un-adapted behaviour remains
    available via ``adapted=False`` for demonstrating the pathology.
    """

    def __init__(self, adapted: bool = True, guard: bool = True):
        self.x_temp = 1
        self.y_temp = 1
        self.z_temp = 1
        self.adapted = adapted
        self.guard = guard
        self.guard_events = 0  # number of absorbing-state re-seeds

    def next(self, x_n: int, y_n: int, z_n: int) -> int:
        """Consume one chaotic state triple (p-bit integers); return a byte."""
        if self.adapted:
            x_n |= 1
            y_n |= 1
            z_n |= 1
        px = (x_n * self.x_temp ** 3) & MASK32
        py = (y_n * self.y_temp ** 2) & MASK32
        pz = (z_n * self.z_temp) & MASK32
        out_temp = (px + py + pz) & MASK32
        self.x_temp = px % 256
        self.y_temp = py % 256
        self.z_temp = pz % 256
        if self.guard:
            # safety net (never fires with odd-forced inputs)
            if self.x_temp == 0:
                self.x_temp = ((px >> 12) & 0xFF) or 1
                self.guard_events += 1
            if self.y_temp == 0:
                self.y_temp = ((py >> 12) & 0xFF) or 1
                self.guard_events += 1
            if self.z_temp == 0:
                self.z_temp = ((pz >> 12) & 0xFF) or 1
                self.guard_events += 1
        return (out_temp >> 12) & 0xFF  # bits 12-19


class MapDrivenByteStream:
    """Byte stream: improved map (p = 8) + :class:`PRNG8`.

    Each call advances the map once and extracts one pseudo-random byte from
    the resulting state triple.  Fully deterministic for a given map state.
    """

    def __init__(self, chaotic_map, prng: PRNG8 | None = None):
        self.map = chaotic_map
        self.prng = prng if prng is not None else PRNG8()

    def next_byte(self) -> int:
        x_n, y_n, z_n = self.map.step()
        return self.prng.next(x_n, y_n, z_n)

    def randbelow(self, n: int) -> int:
        """Uniform-ish draw in [0, n) via rejection sampling on whole bytes.

        Multi-byte draws are used when n > 256.  Rejection (rather than a
        plain modulo) avoids modulo bias, which matters for the
        Fisher-Yates permutation in the encryption demo.
        """
        if n <= 0:
            raise ValueError("n must be positive")
        nbytes = max(1, (n - 1).bit_length() + 7 >> 3)
        span = 1 << (8 * nbytes)
        limit = span - (span % n)
        while True:
            v = 0
            for _ in range(nbytes):
                v = (v << 8) | self.next_byte()
            if v < limit:
                return v % n


def self_test() -> None:
    from chaos_map import ImprovedDigitalQuantumMap, KGen, default_prime

    # Algorithm 3: 16-bit input 0xABCD -> & 0x0FFF -> 0xBCD -> >> 2 = 0x2F3
    assert prng16(0xABCD, 16) == 0x2F3

    m = ImprovedDigitalQuantumMap(8, 200, 100, 50, 30,
                                  KGen(987654321, default_prime(8), 8))
    stream = MapDrivenByteStream(m)
    seq = [stream.next_byte() for _ in range(100000)]
    assert all(0 <= b <= 255 for b in seq)
    # coarse frequency sanity: every byte value should appear
    assert len(set(seq)) > 250

    # Document the fixed-point absorbing state of the *unadapted* variant.
    # The 2-adic valuations of the accumulators are non-decreasing and grow
    # geometrically, so degeneration is certain; the only question is when.
    m_ng = ImprovedDigitalQuantumMap(8, 200, 100, 50, 30,
                                     KGen(987654321, default_prime(8), 8))
    ng = MapDrivenByteStream(m_ng, PRNG8(adapted=False, guard=False))
    tail = [ng.next_byte() for _ in range(2000)]
    assert len(set(tail[-1000:])) == 1, "unadapted PRNG8 must degenerate"
    print("prng self-test OK")


if __name__ == "__main__":
    self_test()
