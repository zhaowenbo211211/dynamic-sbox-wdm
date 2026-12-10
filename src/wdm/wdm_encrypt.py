"""Multi-channel orchestrator for the WDM scenario (Phase 1).

Wraps the existing single-channel pipeline of the parent demo
(``encrypt.py``, imported read-only via ``sys.path`` -- its internals are
NOT modified): for each WDM channel c the orchestrator

1. derives the channel sub-key K_c (``channel_keys.derive_channel_key``);
2. builds fresh cipher artifacts with ``encrypt.generate_artifacts`` at the
   requested fixed-point precision p (per-channel dynamic S-Box pool,
   permutation and keystream);
3. encrypts the channel payload with ``encrypt.encrypt``.

Decryption regenerates identical artifacts from the same sub-key and calls
``encrypt.decrypt``; a round-trip over all channels must reproduce the
plaintexts exactly (zero bit errors) -- this is the Phase 1 gate.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

WDM_DIR = Path(__file__).resolve().parent
DEMO_DIR = WDM_DIR.parent
for _d in (str(WDM_DIR), str(DEMO_DIR)):
    if _d not in sys.path:
        sys.path.insert(0, _d)

import encrypt as enc  # noqa: E402
import channel_keys  # noqa: E402
import wdm_config  # noqa: E402


@dataclass
class ChannelResult:
    """Per-channel outcome of one encrypt (or decrypt) pass."""

    channel: int                  # c
    frequency_thz: float          # nominal ITU-grid frequency
    sub_key: bytes                # K_c
    cipher: np.ndarray            # ciphertext (encrypt pass)
    artifacts: enc.CipherArtifacts


def encrypt_channel(plain: np.ndarray, channel: int, p: int,
                    master_key: bytes | None = None,
                    delta_max: int | None = None) -> ChannelResult:
    """Encrypt one channel payload with that channel's derived sub-key."""
    if master_key is None:
        master_key = bytes.fromhex(wdm_config.PARAMS["key_hex"])
    if delta_max is None:
        delta_max = wdm_config.PARAMS["delta_max"]
    sub_key = channel_keys.derive_channel_key(master_key, channel)
    art = enc.generate_artifacts(sub_key, plain.shape, p=p,
                                 delta_max=delta_max)
    cipher = enc.encrypt(plain, art)
    return ChannelResult(channel=channel,
                         frequency_thz=wdm_config.itu_frequency_thz(channel),
                         sub_key=sub_key, cipher=cipher, artifacts=art)


def encrypt_frame(plain_images: list[np.ndarray], p: int,
                  master_key: bytes | None = None,
                  delta_max: int | None = None) -> list[ChannelResult]:
    """Encrypt one WDM frame: channel c gets plain_images[c] and sub-key K_c.

    Channels are processed strictly in order 0..C-1; each channel uses an
    independent stream (fresh artifacts from its own sub-key), so the whole
    frame is deterministic given (master_key, p, payloads).
    """
    n = len(plain_images)
    if n != wdm_config.PARAMS["channels"]:
        raise ValueError(f"expected {wdm_config.PARAMS['channels']} channel "
                         f"payloads, got {n}")
    return [encrypt_channel(plain, c, p, master_key=master_key,
                            delta_max=delta_max)
            for c, plain in enumerate(plain_images)]


def decrypt_frame(results: list[ChannelResult], p: int,
                  delta_max: int | None = None) -> list[np.ndarray]:
    """Decrypt a frame: regenerate identical artifacts per channel and invert."""
    if delta_max is None:
        delta_max = wdm_config.PARAMS["delta_max"]
    plains = []
    for res in results:
        art = enc.generate_artifacts(res.sub_key, res.cipher.shape, p=p,
                                     delta_max=delta_max)
        plains.append(enc.decrypt(res.cipher, art))
    return plains


def roundtrip_bit_errors(plain_images: list[np.ndarray], p: int,
                         master_key: bytes | None = None) -> tuple[int, list]:
    """Encrypt then decrypt the whole frame; return (total bit errors, results)."""
    results = encrypt_frame(plain_images, p, master_key=master_key)
    recovered = decrypt_frame(results, p)
    errors = sum(int(np.count_nonzero(r != o))
                 for r, o in zip(recovered, plain_images))
    return errors, results


def roundtrip_channel(plain: np.ndarray, channel: int, p: int,
                      master_key: bytes | None = None
                      ) -> tuple[int, ChannelResult]:
    """Round-trip a single channel payload; return (bit errors, result)."""
    res = encrypt_channel(plain, channel, p, master_key=master_key)
    recovered = decrypt_frame([res], p)[0]
    return int(np.count_nonzero(recovered != plain)), res


def self_test() -> None:
    rng = np.random.default_rng(wdm_config.PARAMS["global_seed"])
    plains = [rng.integers(0, 256, size=(32, 32), dtype=np.uint8)
              for _ in range(wdm_config.PARAMS["channels"])]
    for p in (wdm_config.PARAMS["p_main"], wdm_config.PARAMS["p_control"]):
        errors, results = roundtrip_bit_errors(plains, p)
        assert errors == 0, f"p={p}: {errors} bit errors"
        # channel independence: identical plaintext encrypted on all channels
        # must yield pairwise-distinct ciphertexts (distinct sub-keys).
        same = [plains[0].copy() for _ in range(wdm_config.PARAMS["channels"])]
        res_same = encrypt_frame(same, p)
        ciphers = {res.cipher.tobytes() for res in res_same}
        assert len(ciphers) == wdm_config.PARAMS["channels"], \
            f"p={p}: channel ciphertexts not pairwise distinct"
    print("wdm_encrypt self-test OK (p=16/8 round-trips error-free; "
          "per-channel ciphertexts pairwise distinct)")


if __name__ == "__main__":
    self_test()
