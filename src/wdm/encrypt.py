"""8-bit grayscale image encryption demo (revision plan Phase C1).

Pipeline (all randomness from the map-driven PRNG stream, deterministic for
a given 128-bit key).  The three primitives --

    (a) dynamic S-Box substitution -- one fresh S-Box per image row
        (per-row rotation triggered by the PRNG stream), v -> S_row[v];
    (b) PRNG-driven permutation -- Fisher-Yates shuffle of all pixel
        positions, indices drawn from the PRNG stream;
    (c) XOR chain diffusion -- c_i = s_i XOR c_{i-1} XOR k_i, with c_{-1}
        an IV byte from the stream and k_i the stream itself --

are applied for TWO rounds (round 1 chain forward, round 2 chain backward,
fresh keystream per round).  Two rounds are the minimal change that reaches
the literature NPCR/UACI range: with a single round the XOR chain is
linear over GF(2), so a one-pixel plaintext difference propagates as a
*constant* XOR mask from its permuted position onward, giving NPCR ~ 50%
(and alternating cancellations if a second linear pass is chained without
an intervening nonlinear step).  The second substitution stage converts
the constant mask into position-dependent differences, after which the
second chain yields the expected full avalanche (NPCR ~ 99.6%).

Decryption is the exact inverse; invertibility is guaranteed by the
bijectivity of the generated S-Boxes (checked in sbox_gen) plus the
reversibility of the permutation and the XOR chains.

The artifact set (per-row S-Boxes, permutation, keystream) depends only on
the key and the image shape, never on the plaintext, so NPCR/UACI
plaintext-difference experiments reuse identical artifacts for P and P'.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import key_schedule
import sbox_gen
from chaos_map import ImprovedDigitalQuantumMap, KGen, default_prime
from prng import MapDrivenByteStream


@dataclass
class CipherArtifacts:
    """Everything encryption consumes, regenerated identically for decrypt."""

    sboxes: list[list[int]]        # one per row
    inv_sboxes: list[list[int]]    # inverse lookup tables
    perm: np.ndarray               # stageB[t] = stageA[perm[t]]
    ks_fwd: np.ndarray             # k_i bytes, forward XOR chain
    ks_bwd: np.ndarray             # k_i bytes, backward XOR chain
    iv_fwd: int                    # c_{-1}
    iv_bwd: int                    # d_N
    sbox_tries: list[int]          # rejection-sampling tries per row
    guard_events: int              # PRNG8 absorbing-state re-seeds
    weak_key_events: int           # Algorithm 2 interventions


def new_stream(key: bytes | int, p: int, r_min: float = key_schedule.R_MIN,
               r_max: float = key_schedule.R_MAX, dx0: int = 0):
    """Fresh deterministic map+PRNG stream for ``key`` at precision ``p``.

    ``dx0`` adds a fixed-point offset to the quantized X0 (used by the
    key-sensitivity experiments to apply an effective 1-LSB perturbation at
    the working precision: at p = 8, flipping any single bit of the raw
    128-bit key leaves the quantized (X0, Y0, Z0, R) unchanged, so the
    perturbation must be applied after quantization).
    """
    km = key_schedule.derive(key, r_min, r_max)
    x0, y0, z0, r = km.fixed_point(p)
    x0 = (x0 + dx0) & ((1 << p) - 1)
    q = default_prime(p)
    kgen = KGen(km.x_kgen, q, p)
    chaotic_map = ImprovedDigitalQuantumMap(p, r, x0, y0, z0, kgen)
    return MapDrivenByteStream(chaotic_map), km


def generate_artifacts(key: bytes | int, shape: tuple[int, int], p: int = 8,
                       delta_max: int = sbox_gen.DELTA_MAX, dx0: int = 0
                       ) -> CipherArtifacts:
    """Build per-row S-Boxes, Fisher-Yates permutation and the keystream."""
    h, w = shape
    n = h * w
    stream, _ = new_stream(key, p, dx0=dx0)

    sboxes, inv_sboxes, tries = [], [], []
    for _ in range(h):
        s, info = sbox_gen.generate_sbox(stream.next_byte,
                                         delta_max=delta_max)
        inv = [0] * 256
        for i, v in enumerate(s):
            inv[v] = i
        sboxes.append(s)
        inv_sboxes.append(inv)
        tries.append(info["tries"])

    perm = np.arange(n, dtype=np.int64)
    for i in range(n - 1, 0, -1):  # Fisher-Yates, PRNG-seeded
        j = stream.randbelow(i + 1)
        perm[i], perm[j] = perm[j], perm[i]

    iv_fwd = stream.next_byte()
    ks_fwd = np.array([stream.next_byte() for _ in range(n)], dtype=np.uint8)
    iv_bwd = stream.next_byte()
    ks_bwd = np.array([stream.next_byte() for _ in range(n)], dtype=np.uint8)
    return CipherArtifacts(sboxes, inv_sboxes, perm, ks_fwd, ks_bwd,
                           iv_fwd, iv_bwd, tries,
                           stream.prng.guard_events,
                           stream.map.weak_key_events)


def encrypt(plain: np.ndarray, art: CipherArtifacts) -> np.ndarray:
    """Two rounds of (a) S-Box substitution -> (b) permutation ->
    (c) XOR chain (round 1 forward, round 2 backward)."""
    h, w = plain.shape
    n = h * w
    v = plain.reshape(-1).astype(np.uint8)
    # ---- round 1: substitute, permute, forward chain
    sub = np.empty_like(v)
    for r_ in range(h):
        lut = np.asarray(art.sboxes[r_], dtype=np.uint8)
        sub[r_ * w:(r_ + 1) * w] = lut[v[r_ * w:(r_ + 1) * w]]
    shuffled = sub[art.perm]
    fwd = np.empty_like(shuffled)
    prev = art.iv_fwd
    for i in range(n):
        prev = int(shuffled[i]) ^ prev ^ int(art.ks_fwd[i])
        fwd[i] = prev
    # ---- round 2: substitute, permute, backward chain
    v2 = fwd.reshape(h, w)
    sub2 = np.empty_like(v2)
    for r_ in range(h):
        lut = np.asarray(art.sboxes[r_], dtype=np.uint8)
        sub2[r_] = lut[v2[r_]]
    shuffled2 = sub2.reshape(-1)[art.perm]
    cipher = np.empty_like(shuffled2)
    nxt = art.iv_bwd
    for i in range(n - 1, -1, -1):
        nxt = int(shuffled2[i]) ^ nxt ^ int(art.ks_bwd[i])
        cipher[i] = nxt
    return cipher.reshape(h, w)


def decrypt(cipher: np.ndarray, art: CipherArtifacts) -> np.ndarray:
    """Exact inverse of :func:`encrypt` (round 2 undone, then round 1)."""
    h, w = cipher.shape
    n = h * w
    flat = cipher.reshape(-1).astype(np.uint8)
    # round 2 inverses: backward chain^{-1}, perm^{-1}, S-Box^{-1}
    shuffled2 = np.empty_like(flat)
    nxt = art.iv_bwd
    for i in range(n - 1, -1, -1):
        shuffled2[i] = int(flat[i]) ^ nxt ^ int(art.ks_bwd[i])
        nxt = int(flat[i])
    sub2 = np.empty_like(shuffled2)
    sub2[art.perm] = shuffled2
    v2 = sub2.reshape(h, w)
    fwd = np.empty_like(v2)
    for r_ in range(h):
        inv = np.asarray(art.inv_sboxes[r_], dtype=np.uint8)
        fwd[r_] = inv[v2[r_]]
    # round 1 inverses: forward chain^{-1}, perm^{-1}, S-Box^{-1}
    fwd = fwd.reshape(-1)
    shuffled = np.empty_like(fwd)
    prev = art.iv_fwd
    for i in range(n):
        shuffled[i] = int(fwd[i]) ^ prev ^ int(art.ks_fwd[i])
        prev = int(fwd[i])
    sub = np.empty_like(shuffled)
    sub[art.perm] = shuffled
    plain = np.empty_like(sub)
    for r_ in range(h):
        inv = np.asarray(art.inv_sboxes[r_], dtype=np.uint8)
        plain[r_ * w:(r_ + 1) * w] = inv[sub[r_ * w:(r_ + 1) * w]]
    return plain.reshape(h, w)


def self_test() -> None:
    rng = np.random.default_rng(1234)
    key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
    for shape in ((16, 16), (64, 64)):
        img = rng.integers(0, 256, size=shape, dtype=np.uint8)
        art = generate_artifacts(key, shape, p=8)
        c = encrypt(img, art)
        art2 = generate_artifacts(key, shape, p=8)  # fresh identical stream
        d = decrypt(c, art2)
        assert np.array_equal(d, img), f"decryption mismatch at {shape}"
    print("encrypt self-test OK (encrypt->decrypt identity holds)")


if __name__ == "__main__":
    self_test()
