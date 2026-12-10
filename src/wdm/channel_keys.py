"""Per-channel sub-key derivation for the WDM multi-channel scenario.

Each of the C WDM wavelength channels gets an independent 128-bit sub-key
derived from the 128-bit master key K by domain-separated hashing:

    K_c = SHA-256(K || bytes([c]))[0:16]      c = 0, ..., C-1

Only the Python standard library (``hashlib``) is used.  The derivation is a
pure function: same (K, c) always yields the same sub-key, and distinct
channel indices collide with negligible probability (verified pairwise for
C = 8 in the self-test).
"""

from __future__ import annotations

import hashlib


def derive_channel_key(master_key: bytes, channel: int) -> bytes:
    """Derive the 128-bit sub-key of ``channel`` from ``master_key``.

    Parameters
    ----------
    master_key : bytes
        16-byte (128-bit) master key K.
    channel : int
        Channel index c in [0, 256); encoded as a single byte, i.e. the
        derivation input is ``K || bytes([c])``.

    Returns
    -------
    bytes
        First 16 bytes of SHA-256(K || bytes([c])).
    """
    if len(master_key) != 16:
        raise ValueError("master key must be 16 bytes (128 bits)")
    if not 0 <= channel <= 255:
        raise ValueError("channel index must fit in one byte")
    return hashlib.sha256(master_key + bytes([channel])).digest()[:16]


def derive_all(master_key: bytes, count: int = 8) -> list[bytes]:
    """Derive sub-keys for channels 0 .. count-1 (in channel order)."""
    return [derive_channel_key(master_key, c) for c in range(count)]


def self_test() -> None:
    key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
    keys = derive_all(key, 8)
    # every sub-key is 128-bit
    assert all(len(k) == 16 for k in keys)
    # pairwise distinct across the 8 channels
    assert len(set(keys)) == 8, "channel sub-keys must be pairwise distinct"
    # fully deterministic: re-deriving yields identical keys
    assert derive_all(key, 8) == keys
    # reference vector for c = 0 (pins the exact construction)
    ref0 = hashlib.sha256(key + b"\x00").digest()[:16]
    assert keys[0] == ref0
    print("channel_keys self-test OK (8 pairwise-distinct deterministic keys)")
    for c, k in enumerate(keys):
        print(f"  K_{c} = {k.hex()}")


if __name__ == "__main__":
    self_test()
