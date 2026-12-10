"""Fixed-point simulation of the improved digital quantum chaotic map.

Fixed-point chaotic map and key schedule:

* Backbone map, eq:fix_x / eq:fix_y / eq:fix_z (backbone):

      x_{n+1} = r (x_n - x_n^2 - r y_n)
      y_{n+1} = 2^{-8} r [-x_n (y_n + z_n) + y_n] - 2^{-18} y_n
      z_{n+1} = 2^{-8} r [-x_n (y_n + z_n) + z_n] - 2^{-18} z_n

* Dual-phase perturbed map, eq:quantum_modi (dual-phase)::

      x_{n+1} = r (x_n - x_n^2 - r y_n) + 2^6 z_{n-1}                mod 1
      y_{n+1} = 2^{-8} r [-x_n(y_n+z_n) + y_n] - 2^{-18}y_n + 2^6 x_{n+1} mod 1
      z_{n+1} = 2^{-8} r [-x_n(y_n+z_n) + z_n] - 2^{-18}z_n + 2^6 y_{n+1} mod 1

  Note the data dependencies taken from the document: the y-equation consumes the
  *new* x_{n+1} and the z-equation the *new* y_{n+1}; the x-equation consumes
  the delayed term z_{n-1}.

* Bit-level cyclic shift CS_k (cyclic shift):
  the three p-bit fractional words are concatenated as
  ``a_1..a_p b_1..b_p c_1..c_p`` (x in the high bits), the 3p-bit word is
  rotated right by k, and split back into (x*, y*, z*).

* Shift-step generation k_Gen (Algorithm 1, ``alg:key_generation``): dual
  Chebyshev recurrences T_n = 2x T_{n-1} - T_{n-2}, U_n = 2x U_{n-1} - U_{n-2}
  in 32-bit unsigned wrap-around arithmetic ("Assumes 32-bit arithmetic" in
  the document), reduced mod q (prime) and then mod 3p.

* Weak-key detection (Algorithm 2, ``alg:perturbation_mechanism``): the state
  history at lags {1, 2, 4, 8} is monitored; if the L_inf distance to the
  current state is < epsilon = 2^{-p} (i.e. exact equality in fixed point),
  the state is re-initialized with an offset k_Gen()/(3p) mod 1.

Fixed-point format
------------------
All real quantities x in [0, 1) are stored as unsigned p-bit integers
X = round(x * 2^p), i.e. Q0.p fractional format ("Qm.n" with m = 0, n = p).
The control parameter r in (0, 1) uses the same format.

Arithmetic rules (documented here as required by the reproducibility plan):

* **State-quantization model with a wide accumulator.**  Each right-hand
  side of eq:quantum_modi is evaluated *exactly* in Python integer
  arithmetic (common-denominator scaled integers, no intermediate
  rounding); the result is quantized once to Q0.p by floor division.  This
  mirrors a digital device whose states are p-bit words but whose
  arithmetic unit is wider -- cf. the document's note that Algorithm 4 "assumes
  a 32-bit arithmetic unit".  A bit-true variant that truncates after
  *every* multiplication was tested and found to degenerate at p = 8
  (compounded floor bias collapses the x-state to 0 in ~16% of steps);
  the wide-accumulator model reproduces the reference statistics of a
  double-precision simulation with state quantization (x-state mean
  0.50, zero fraction ~1/256).
* Negative intermediate values use Python's floor division (``//``) and
  floor shifts (``>>``), i.e. truncation is **round toward -inf**,
  consistent with two's-complement hardware.
* ``mod 1`` is realized by keeping the low p bits (``& (2^p - 1)``), the
  exact integer analogue of taking the fractional part under wrap-around.
* The perturbation terms ``2^6 z_{n-1}`` etc. appear as ``(Z << 6) * q^2``
  in the scaled numerator (denominator ``q^3``).

Both p = 8 and p = 16 are supported via the same code path.
"""

from __future__ import annotations

MASK32 = 0xFFFFFFFF


def _largest_prime_below(n: int) -> int:
    """Return the largest prime strictly below ``n`` (n >= 3)."""
    def is_prime(v: int) -> bool:
        if v < 2:
            return False
        if v % 2 == 0:
            return v == 2
        d = 3
        while d * d <= v:
            if v % d == 0:
                return False
            d += 2
        return True

    cand = n - 1
    while cand >= 3 and not is_prime(cand):
        cand -= 1
    return cand


class KGen:
    """Shift-step generator k_Gen() -- Algorithm 1 of the work.

    Parameters
    ----------
    x_seed : int
        Initial value ``x``; per the document this "must be derived from hardware
        entropy".  For the reproducible demo it is derived from the 128-bit
        key (see ``key_schedule.py``).
    q : int
        Prime modulus, constrained by the document to
        ``q in [3p * T_max, 2^p - 1]``.  The work intentionally leaves q
        device-specific; this demo uses the largest prime below 2^p.
    p : int
        Fixed-point precision in bits (8 or 16).  k is reduced mod 3p.
    """

    def __init__(self, x_seed: int, q: int, p: int):
        self.p = p
        self.q = q
        self.x = x_seed % q or 1
        # Chebyshev T state: T_0 = 1, T_1 = x (i, j counters start at 2).
        self.t_im2 = 1
        self.t_im1 = self.x
        # Chebyshev U state: U_0 = 1, U_1 = 2x.
        self.u_jm2 = 1
        self.u_jm1 = (2 * self.x) & MASK32
        # Reference ("initial") values used by the cycle tests of Algorithm 1.
        self.t0_ref = 1
        self.t1_ref = self.x
        self.u0_ref = 1
        self.u1_ref = (2 * self.x) & MASK32
        self.i = 2
        self.j = 2

    def next(self) -> int:
        """Produce the next shift step k in {1, ..., 3p-1}."""
        # T_i(x) <- 2x T_{i-1}(x) - T_{i-2}(x), 32-bit wrap-around.
        t_i = (2 * self.x * self.t_im1 - self.t_im2) & MASK32
        t_prev = self.t_im1  # T_{i-1} before shifting the window
        self.t_im2, self.t_im1 = t_prev, t_i
        self.i += 1

        # k <- (T_i mod q) mod 3p, with k = 0 remapped to 1.
        k = (t_i % self.q) % (3 * self.p)
        if k == 0:
            k = 1

        # Cycle recovery branch of Algorithm 1.
        if t_i == self.t1_ref and t_prev == self.t0_ref:
            u_j = (2 * self.x * self.u_jm1 - self.u_jm2) & MASK32
            u_prev = self.u_jm1
            self.u_jm2, self.u_jm1 = u_prev, u_j
            self.j += 1
            # x <- (x + 1 + k + U_j(x)) mod q
            self.x = (self.x + 1 + k + u_j) % self.q
            if self.x == 0:
                self.x = 1
            # T_1(x) <- 2x mod q
            self.t1_ref = (2 * self.x) % self.q
            if u_j == self.u1_ref and u_prev == self.u0_ref:
                # x <- (x + 1 + k + T_i(x)) mod q
                self.x = (self.x + 1 + k + t_i) % self.q
                if self.x == 0:
                    self.x = 1
        return k


class ImprovedDigitalQuantumMap:
    """Improved digital quantum chaotic map with p-bit fixed-point states.

    The iteration of one step is:

    1. evaluate eq:quantum_modi (fixed-point, see module docstring);
    2. apply the cyclic shift CS_k with k from :class:`KGen`;
    3. run the weak-key detection of Algorithm 2 on the post-CS state and
       re-initialize with a k_Gen()-driven offset if a period-1/2/4/8 cycle
       is detected.

    States are integers in ``[0, 2^p)`` representing Q0.p fractions.
    """

    def __init__(self, p: int, r_int: int, x0_int: int, y0_int: int,
                 z0_int: int, kgen: KGen):
        if p not in (8, 16):
            raise ValueError("this implementation supports p = 8 or p = 16")
        self.p = p
        self.mask = (1 << p) - 1
        self.r = r_int & self.mask
        self.x = x0_int & self.mask
        self.y = y0_int & self.mask
        self.z = z0_int & self.mask
        self.z_prev = self.z  # delayed term z_{n-1}
        self.kgen = kgen
        # Weak-key detection (Algorithm 2): static initial state and history.
        self.x_init = self.x
        self.y_init = self.y
        self.z_init = self.z
        self._history: list[tuple[int, int, int]] = []  # newest last
        self.weak_key_events = 0

    # -- eq:quantum_modi -------------------------------------------------
    def _raw_step(self) -> tuple[int, int, int]:
        """One backbone+perturbation step, exact-integer wide accumulator.

        With q = 2^p and Q0.p states, the real-valued right-hand sides are
        evaluated exactly over the common denominator q^3 (x) resp.
        q^3 * 2^18 (y, z), then quantized once by floor division and reduced
        mod 1 by masking the low p bits.  See the module docstring for the
        arithmetic model.
        """
        p, mask, r = self.p, self.mask, self.r
        q = 1 << p
        x, y, z, z_prev = self.x, self.y, self.z, self.z_prev

        # x_{n+1} = r(x - x^2 - r y) + 2^6 z_{n-1} mod 1
        #         = [R X q - R X^2 - R^2 Y + (Z_prev << 6) q^2] / q^3
        nx = r * x * q - r * x * x - r * r * y + (z_prev << 6) * q * q
        x_new = (nx // (q * q)) & mask

        # shared sub-expression -x(y+z) of the y/z equations
        base = -x * (y + z)

        # y_{n+1} = 2^{-8} r[-x(y+z) + y] - 2^{-18} y + 2^6 x_{n+1} mod 1
        #         = [R(base + Y q) 2^10 - Y q^2 + (X_new << 6) q^2 2^18]
        #           / (q^3 2^18)
        ny = (r * (base + y * q) << 10) - y * q * q \
            + (x_new << 6) * q * q * (1 << 18)
        y_new = (ny // (q * q * (1 << 18))) & mask

        # z_{n+1} = 2^{-8} r[-x(y+z) + z] - 2^{-18} z + 2^6 y_{n+1} mod 1
        nz = (r * (base + z * q) << 10) - z * q * q \
            + (y_new << 6) * q * q * (1 << 18)
        z_new = (nz // (q * q * (1 << 18))) & mask

        return x_new, y_new, z_new

    # -- CS_k --------------------------------------------------
    def _cyclic_shift(self, x: int, y: int, z: int, k: int):
        p = self.p
        word = (x << (2 * p)) | (y << p) | z
        width = 3 * p
        k %= width
        rotated = ((word >> k) | (word << (width - k))) & ((1 << width) - 1)
        xs = (rotated >> (2 * p)) & self.mask
        ys = (rotated >> p) & self.mask
        zs = rotated & self.mask
        return xs, ys, zs

    # -- Algorithm 2: weak-key detection ---------------------------------
    def _weak_key_check(self) -> None:
        """Detect period-1/2/4/8 cycles (epsilon = 2^{-p}, i.e. exact match)."""
        n = len(self._history)
        cur = (self.x, self.y, self.z)
        for lag in (1, 2, 4, 8):
            if n >= lag and self._history[n - lag] == cur:
                # Re-initialize with a k_Gen()-driven offset, mod 1.
                off_scale = 3 * self.p
                self.x = ((self.kgen.next() << self.p) // off_scale
                          + self.x_init) & self.mask
                self.y = ((self.kgen.next() << self.p) // off_scale
                          + self.y_init) & self.mask
                self.z = ((self.kgen.next() << self.p) // off_scale
                          + self.z_init) & self.mask
                self.x_init, self.y_init, self.z_init = self.x, self.y, self.z
                self.weak_key_events += 1
                break

    def step(self) -> tuple[int, int, int]:
        """Advance the map by one iteration; return the new state."""
        x_new, y_new, z_new = self._raw_step()
        self.z_prev = self.z  # update the delayed term z_{n-1}
        k = self.kgen.next()
        self.x, self.y, self.z = self._cyclic_shift(x_new, y_new, z_new, k)
        self._weak_key_check()
        self._history.append((self.x, self.y, self.z))
        if len(self._history) > 8:
            self._history.pop(0)
        return self.x, self.y, self.z

    def iterate(self, n: int):
        """Iterate ``n`` steps; return arrays of integer states."""
        xs = [0] * n
        ys = [0] * n
        zs = [0] * n
        for i in range(n):
            xs[i], ys[i], zs[i] = self.step()
        return xs, ys, zs


def default_prime(p: int) -> int:
    """Demo choice for Algorithm 1's prime q: the largest prime below 2^p.

    The document constrains q to [3p * T_max, 2^p - 1] and leaves it
    device-specific; a fixed, documented value is required for
    reproducibility.  (p=8 -> 251, p=16 -> 65521.)
    """
    return _largest_prime_below(1 << p)


def self_test() -> None:
    """Minimal sanity checks: determinism, state range, CS invertibility."""
    for p in (8, 16):
        mask = (1 << p) - 1
        m1 = ImprovedDigitalQuantumMap(p, 200, 100, 50, 30,
                                       KGen(123456789, default_prime(p), p))
        m2 = ImprovedDigitalQuantumMap(p, 200, 100, 50, 30,
                                       KGen(123456789, default_prime(p), p))
        s1 = m1.iterate(1000)
        s2 = m2.iterate(1000)
        assert s1 == s2, "map must be deterministic"
        assert all(0 <= v <= mask for seq in s1 for v in seq)
        # CS_k with the same k must be its own inverse after 3p/k rotations.
        x, y, z = 0b10110011 & mask, 0b01010101 & mask, 0b11100001 & mask
        m = ImprovedDigitalQuantumMap(p, 200, 100, 50, 30,
                                      KGen(1, default_prime(p), p))
        a, b, c = m._cyclic_shift(x, y, z, 3)
        # rotating right by 3p-3 undoes a right rotation by 3
        xx, yy, zz = m._cyclic_shift(a, b, c, 3 * p - 3)
        assert (xx, yy, zz) == (x, y, z)
    print("chaos_map self-test OK")


if __name__ == "__main__":
    self_test()
