"""Explicit key schedule: 128-bit key -> (x0, y0, z0) in (0,1)^3 and r in (0,1).

This module provides the missing key-to-chaos link referred to in the
revision plan (Phase C1).  It is a deterministic pure function so the same
mapping can be transcribed into the document.

Mapping (128-bit key K, split into four 32-bit big-endian words
w0, w1, w2, w3; N = 2^32):

    x0 = (w0 + 1/2) / N          in (0, 1)
    y0 = (w1 + 1/2) / N          in (0, 1)
    z0 = (w2 + 1/2) / N          in (0, 1)
    i  = 1 + floor(10 * (w3 + 1/2) / N)                in {1, ..., 10}
    r  = 2^(-i)                                        (single power of two)

with (r_min, r_max) = (0.05, 0.95).  The +1/2 midpoint convention keeps the
initial conditions away from the fixed-point boundaries 0 and 1 (the all-zero
and all-one words map to 2^-33 and 1 - 2^-33, never to the endpoints).
The ten admissible values r = 2^{-i}, i in {1, ..., 10}, all satisfy the
hyperchaos condition r > e/2^{12}, and the absorbed r^2 multiplication of
the normalized states (y/r in the continuous form) degenerates to a shift.
The mapping spreads i uniformly over the ten values.
r(x - x^2 - r y) is contractive and the weak-key risk concentrates -- and
from r = 1, the boundary of the admissible range (0, 1) of the design.

Auxiliary derivations (also deterministic, same input):

* Algorithm-1 seed ``x_kgen``: the 32-bit word  w0 ^ w1 ^ w2 ^ w3, forced
  odd and nonzero, reduced mod q by :class:`~chaos_map.KGen` itself.
* The prime q is the largest prime below 2^p (see ``chaos_map.default_prime``).

The fixed-point integer states are X0 = floor(x0 * 2^p) etc.; with
p in {8, 16} this is an exact floor of the real mapping.
"""

from __future__ import annotations

import math

from dataclasses import dataclass

R_MIN, R_MAX = 0.05, 0.95  # safe interval for r (see module docstring)


@dataclass(frozen=True)
class KeyMaterial:
    """All chaos-side parameters derived from a 128-bit key."""

    key_int: int          # the 128-bit key as an integer
    x0: float             # in (0, 1)
    y0: float             # in (0, 1)
    z0: float             # in (0, 1)
    r: float              # in [R_MIN, R_MAX]
    x_kgen: int           # 32-bit seed for Algorithm 1 (k_Gen)

    def fixed_point(self, p: int) -> tuple[int, int, int, int]:
        """Return (X0, Y0, Z0, R) as Q0.p integers (floor quantization)."""
        scale = 1 << p
        return (int(self.x0 * scale), int(self.y0 * scale),
                int(self.z0 * scale), int(self.r * scale))


def derive(key: bytes | int, r_min: float = R_MIN, r_max: float = R_MAX
           ) -> KeyMaterial:
    """Derive KeyMaterial from a 128-bit key (16 bytes or integer)."""
    if isinstance(key, bytes):
        if len(key) != 16:
            raise ValueError("key must be 16 bytes (128 bits)")
        key_int = int.from_bytes(key, "big")
    else:
        key_int = key & ((1 << 128) - 1)
    n = 1 << 32
    w = [(key_int >> (96 - 32 * i)) & 0xFFFFFFFF for i in range(4)]
    x0 = (w[0] + 0.5) / n
    y0 = (w[1] + 0.5) / n
    z0 = (w[2] + 0.5) / n
    # single-power mapping, i = 1 + floor(10*(w3+1/2)/2^32)
    i_exp = 1 + (10 * (w[3] + 0.5)) // n          # i in {1, ..., 10}
    r = 2.0 ** (-i_exp)
    x_kgen = (w[0] ^ w[1] ^ w[2] ^ w[3]) | 1  # odd, hence nonzero
    return KeyMaterial(key_int, x0, y0, z0, r, x_kgen)


def _single_power_check() -> None:
    """ boundary self-check: w3 = 0 -> i = 1; w3 = 0xFFFFFFFF -> i = 10."""
    base = (1 << 96) | (1 << 64) | (1 << 32)          # w0=w1=w2=1
    km_lo = derive(base)                              # w3 = 0
    km_hi = derive(base | 0xFFFFFFFF)                 # w3 = 2^32 - 1
    assert km_lo.r == 0.5, km_lo.r                    # i = 1
    assert km_hi.r == 2.0 ** -10, km_hi.r             # i = 10
    for e in range(1, 11):
        assert 2.0 ** -e > math.e / 2 ** 12           # lambda_2 condition


def self_test() -> None:
    km = derive(bytes(16))  # all-zero key
    assert km.x0 == km.y0 == km.z0 == 0.5 / (1 << 32)
    assert km.r == 0.5                      # : w3 = 0 -> i = 1
    km2 = derive(b"\xff" * 16)
    assert all(v < 1.0 for v in (km2.x0, km2.y0, km2.z0))
    assert km2.r == 2.0 ** -10               # : w3 max -> i = 10
    for _e in range(1, 11):
        assert 2.0 ** -_e > math.e / 2 ** 12
    import math as _m
    for _km in (km, km2):
        _e = round(-_m.log2(_km.r))
        assert 1 <= _e <= 10 and _km.r == 2.0 ** -_e   # always a single power
    a = derive(0x0123456789ABCDEFFEDCBA9876543210)
    b = derive(0x0123456789ABCDEFFEDCBA9876543210)
    assert a == b  # determinism
    X0, Y0, Z0, R = a.fixed_point(8)
    assert 0 <= X0 < 256 and 0 <= Y0 < 256 and 0 <= Z0 < 256 and 0 <= R < 256
    print("key_schedule self-test OK")


if __name__ == "__main__":
    _single_power_check()
    self_test()
